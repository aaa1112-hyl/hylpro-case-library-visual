"""Read-only integrity audit of the generated case site (stdlib only).

Run ``python research/check_site.py`` after build_demo.py and build_home.py.
Prints a machine-readable JSON report; exit code 1 means an integrity failure.
This verifies source fidelity and static dependencies, not visual appearance or
browser interactions. AI provenance is checked against the adopted local source
records; it cannot be inferred from pixels alone.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import runpy
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

REPORT = runpy.run_path(str(Path(__file__).resolve().parent / "report_content.py"))


VOID = set("area base br col embed hr img input link meta param source track wbr".split())
NETWORK_JS = re.compile(
    r"\b(?:fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon|importScripts)\s*\("
    r"|\bnew\s+(?:XMLHttpRequest|WebSocket|EventSource|Worker|SharedWorker)\b"
    r"|\bimport\s*\(", re.I
)
PLACEHOLDER = re.compile(r"\{\{[^{}]+\}\}|\b(?:TODO|TBD|lorem\s+ipsum)\b|待补充|占位图", re.I)


@dataclass
class Node:
    tag: str
    attrs: dict[str, str]
    children: list = field(default_factory=list)

    def text(self, visible=False):
        if visible and (self.attrs.get("aria-hidden") == "true" or self.tag in {"script", "style"}):
            return ""
        return "".join(c.text(visible) if isinstance(c, Node) else c for c in self.children)

    def walk(self):
        for child in self.children:
            if isinstance(child, Node):
                yield child
                yield from child.walk()

    def has_class(self, name):
        return name in self.attrs.get("class", "").split()

    def by_class(self, name):
        return [n for n in self.walk() if n.has_class(name)]


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.raw = path.read_text(encoding="utf-8")
        self.root = Node("document", {})
        self.stack = [self.root]
        self.feed(self.raw)
        self.nodes = list(self.root.walk())
        self.ids = [n.attrs["id"] for n in self.nodes if "id" in n.attrs]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict((k, v or "") for k, v in attrs))
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)

    def by_class(self, name):
        return self.root.by_class(name)


class Audit:
    def __init__(self, root):
        self.root = root.resolve()
        self.errors = []
        self.checks = Counter()
        self.docs = {}
        self.page_reports = []

    def check(self, condition, code, message):
        self.checks[code] += 1
        if not condition:
            self.errors.append({"check": code, "message": message})
        return condition

    def display(self, path):
        try:
            return path.relative_to(self.root).as_posix()
        except ValueError:
            return str(path)

    def read_doc(self, path):
        path = path.resolve()
        if path not in self.docs:
            if not self.check(path.is_file(), "page_exists", f"Missing HTML: {self.display(path)}"):
                return None
            self.docs[path] = Document(path)
        return self.docs[path]

    def resolve(self, page, value):
        path = unquote(urlsplit(value).path)
        if not path:
            return page
        return (self.root / path.lstrip("/") if path.startswith("/") else page.parent / path).resolve()

    def check_url(self, doc, node, attr, value):
        if not value:
            self.check(False, "local_references", f"{self.display(doc.path)}: empty {node.tag}[{attr}]")
            return
        parsed = urlsplit(value)
        external = bool(parsed.scheme or parsed.netloc)
        if external:
            # Links to source material are allowed; remote runtime resources are not.
            navigation = node.tag == "a" and attr == "href" and parsed.scheme in {"https", "http", "mailto", "tel"}
            embedded = parsed.scheme == "data" and (
                (node.tag in {"img", "source"} and attr in {"src", "srcset"})
                or (node.tag == "link" and "icon" in node.attrs.get("rel", "").split() and attr == "href")
            )
            self.check(navigation or embedded, "no_external_runtime", f"{self.display(doc.path)}: external {node.tag}[{attr}] {value[:150]}")
            return
        target = self.resolve(doc.path, value)
        self.check(target.is_file(), "local_references", f"{self.display(doc.path)}: missing {attr} target {value}")
        if parsed.fragment and target.is_file():
            if target.suffix.lower() in {".html", ".htm"}:
                target_doc = self.read_doc(target)
                fragment = unquote(parsed.fragment)
                self.check(fragment in target_doc.ids, "anchors", f"{self.display(doc.path)}: unresolved anchor {value}")
            else:
                self.check(False, "anchors", f"{self.display(doc.path)}: cannot verify non-HTML anchor {value}")

    def check_dependencies(self, doc):
        label = self.display(doc.path)
        duplicate_ids = [key for key, count in Counter(doc.ids).items() if count > 1]
        self.check(not duplicate_ids, "unique_ids", f"{label}: duplicate IDs {duplicate_ids}")
        self.check(not PLACEHOLDER.search(doc.raw), "no_placeholders", f"{label}: unresolved template or placeholder")
        for node in doc.nodes:
            for attr in ("href", "src", "poster", "data"):
                if attr in node.attrs and (attr != "data" or node.tag == "object"):
                    self.check_url(doc, node, attr, node.attrs[attr])
            if "srcset" in node.attrs:
                # A data URI contains commas and must be treated as one resource.
                srcset = node.attrs["srcset"]
                values = [srcset] if srcset.startswith("data:") else [x.strip().split()[0] for x in srcset.split(",") if x.strip()]
                for value in values:
                    self.check_url(doc, node, "srcset", value)
            if node.tag == "script":
                script = node.text()
                # Download code may read only the generated, same-origin files.
                download_js = (self.root / 'research/templates/download.js').read_text(encoding='utf-8')
                if download_js in script:
                    audited = download_js.replace("fetch(file.path, {signal: active.signal, credentials: 'same-origin', cache: 'no-store'})", '')
                    self.check(not NETWORK_JS.search(audited), 'download_network_scope', f'{label}: unexpected network call in download module')
                    script = script.replace(download_js, '')
                self.check(not NETWORK_JS.search(script), "no_network_code", f"{label}: unexpected network-capable call in inline script")
                self.check(not re.search(r"['\"`](?:https?:)?//[^'\"`\s]+", node.text()), "no_network_code", f"{label}: remote URL literal in inline script")
            css = node.text() if node.tag == "style" else node.attrs.get("style", "")
            if css:
                self.check(not re.search(r"@import\b", css, re.I), "no_external_runtime", f"{label}: CSS @import requires review")
                for match in re.finditer(r"url\(\s*['\"]?([^)'\"]+)", css, re.I):
                    value = match.group(1).strip()
                    if value.startswith("data:"):
                        continue
                    self.check_url(doc, Node("style", {}), "src", value)
            if node.tag == "form" and "action" in node.attrs:
                self.check_url(doc, node, "action", node.attrs["action"])

    def image_digest(self, doc, image):
        src = image.attrs.get("src", "")
        if src.startswith("data:"):
            try:
                header, encoded = src.split(",", 1)
                self.check(header.startswith("data:image/") and ";base64" in header, "image_format", f"{self.display(doc.path)}: unsupported embedded image format")
                return hashlib.sha256(base64.b64decode(encoded, validate=True)).hexdigest()
            except (ValueError, TypeError):
                self.check(False, "image_format", f"{self.display(doc.path)}: invalid embedded image")
                return None
        if not src or urlsplit(src).scheme or urlsplit(src).netloc:
            return None
        path = self.resolve(doc.path, src)
        return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None

    def check_report_content(self, doc, copy):
        label = self.display(doc.path)
        sections = copy["sections"]
        rendered_sections = doc.by_class("report-section")
        self.check(len(rendered_sections) == len(sections) == 8, "report_section_count", f"{label}: expected eight complete sections")
        tags = doc.by_class("tag")
        self.check([n.text(visible=True).strip() for n in tags] == copy["tags"], "exact_tags", f"{label}: report tags differ")
        self.check([n.attrs.get("href") for n in tags] == ["#section-" + target for target in copy["tag_targets"]], "tag_navigation", f"{label}: report tag targets differ")
        contents = doc.by_class("report-contents")[0]
        contents_links = [n for n in contents.walk() if n.tag == "a"]
        self.check([(n.text(), n.attrs.get("href")) for n in contents_links] == [(s["heading"], "#section-" + s["id"]) for s in sections], "chapter_navigation", f"{label}: reading contents differ")
        self.check(all(n.has_class(f"tone-{i % 6 + 1}") for i, n in enumerate(tags)), "report_tag_tones", f"{label}: report tag colors differ")
        self.check(not doc.by_class("feature") and not doc.by_class("analysis-panel") and not doc.by_class("case-paragraph"), "report_no_duplicate_summary", f"{label}: legacy summaries must not duplicate the complete report")
        self.check([n.text().strip() for n in doc.by_class("keyword-chip")] == copy.get("keywords", []), "exact_keywords", f"{label}: supplementary keywords differ")
        for key, prefix in (("subtitle", ""), ("location_scale", ""), ("data_as_of", "资料时点：")):
            value = copy.get("report_metadata", {}).get(key, "").strip()
            expected = [prefix + value] if value else []
            self.check([n.text() for n in doc.by_class("report-meta-" + key)] == expected, "report_metadata", f"{label}: report metadata differs: {key}")
        for section, expected in zip(rendered_sections, sections):
            section_label = f"{label}: {expected['id']}"
            self.check(section.attrs.get("id") == "section-" + expected["id"] and section.attrs.get("tabindex") == "-1", "report_section_targets", f"{section_label}: invalid section target")
            headings = [n.text() for group in section.by_class("report-heading") for n in group.walk() if n.tag == "h3"]
            self.check(headings == [expected["heading"]], "report_section_headings", f"{section_label}: heading differs")
            blocks = section.by_class("report-block")
            self.check(len(blocks) == len(expected["blocks"]), "report_block_count", f"{section_label}: block count differs")
            for index, (block, source) in enumerate(zip(blocks, expected["blocks"])):
                block_label = f"{section_label}: block {index}"
                kind = source["type"]
                self.check(block.attrs.get("data-block-type") == kind and block.attrs.get("data-block-index") == str(index), "report_block_order", f"{block_label}: block type/order differs")
                if "source_body_index" in source:
                    self.check(block.attrs.get("data-source-body-index") == str(source["source_body_index"]), "report_source_indices", f"{block_label}: source body index differs")
                if kind in {"paragraph", "subheading"}:
                    self.check(block.text() == source["text"], "report_exact_text", f"{block_label}: text differs from document")
                    self.check(block.tag == ("p" if kind == "paragraph" else "h4"), "report_text_structure", f"{block_label}: wrong semantic element")
                else:
                    tables = [n for n in block.walk() if n.tag == "table"]
                    self.check(len(tables) == 1, "report_table_structure", f"{block_label}: expected one table")
                    rows = [n for n in block.walk() if n.tag == "tr"]
                    cells = [[n for n in row.children if isinstance(n, Node) and n.tag in {"td", "th"}] for row in rows]
                    self.check([[n.text() for n in row] for row in cells] == source["rows"], "report_exact_table_cells", f"{block_label}: table cells/order differ from document")
                    self.check(all(all(cell.tag == ("th" if i == 0 and source["header"] else "td") for cell in row) for i, row in enumerate(cells)), "report_table_headers", f"{block_label}: header cells differ")
                    self.check(len([n for n in block.walk() if n.tag == "thead"]) == int(source["header"]), "report_table_headers", f"{block_label}: table header grouping differs")
                    self.check(all(cell.attrs.get("scope") == "col" for row in cells for cell in row if cell.tag == "th"), "report_table_headers", f"{block_label}: missing column header scope")
                    self.check(block.has_class("report-table-wrap") and block.attrs.get("tabindex") == "0" and block.attrs.get("role") == "region", "report_table_access", f"{block_label}: table scroll region is not keyboard-accessible")
        self.check([n.text() for n in doc.by_class("report-source-note")] == [copy["source_note"]], "report_source_note", f"{label}: original source note differs")
        source_groups = doc.by_class("report-source-refs")
        self.check(len(source_groups) == 1, "report_sources", f"{label}: expected report source references")
        if source_groups:
            group = source_groups[0]
            refs = copy["source_refs"]
            self.check(all(ref["title"] in group.text() for ref in refs), "report_sources", f"{label}: missing report source title")
            self.check({(n.text(), n.attrs.get("href")) for n in group.walk() if n.tag == "a"} == {(ref["title"], ref["url"]) for ref in refs if ref.get("url")}, "report_sources", f"{label}: report source links differ")

    def check_case(self, doc, case, copy, selected, manifest, standalone=False):
        label = self.display(doc.path)
        report_mode = copy.get("presentation") == "report"
        if report_mode:
            self.check_report_content(doc, copy)
            paragraphs = [n.text() for n in doc.by_class("report-paragraph")]
            tags = [n.text(visible=True).strip() for n in doc.by_class("tag")]
            self.check([n.text().strip() for n in doc.nodes if n.tag == "h1"] == [case["name"]], "case_title", f"{label}: case title differs from source")
        else:
            document_mode = copy.get("presentation") == "document"
            feature_count = 3 if document_mode else 6
            paragraphs = [n.text().strip() for n in doc.by_class("case-paragraph")]
            expected_paragraphs = [p["text"] for p in copy["paragraphs"]]
            self.check(paragraphs == expected_paragraphs, "exact_paragraphs", f"{label}: body paragraphs differ from accepted copy")
            tags = [n.text(visible=True).strip() for n in doc.by_class("tag")]
            self.check(tags == copy["tags"], "exact_tags", f"{label}: tags differ: {tags!r}")
            expected_details = copy.get("tag_details", [])
            features = doc.by_class("feature")
            self.check(len(features) == len(expected_details) == feature_count, "feature_count", f"{label}: expected {feature_count} feature cards")
            self.check([n.attrs.get("href") for n in doc.by_class("tag")] == [f"#feature-{i}" for i in range(1, feature_count + 1)], "tag_navigation", f"{label}: tags must target all feature cards in order")
            self.check(bool(doc.by_class("analysis-panel")) != document_mode, "reading_layout", f"{label}: unexpected deep-reading panel for presentation mode")
            self.check([n.text().strip() for n in doc.by_class("keyword-chip")] == copy.get("keywords", []), "exact_keywords", f"{label}: supplementary keywords differ")
            for position, (feature, expected) in enumerate(zip(features, expected_details), 1):
                self.check(feature.attrs.get("id") == f"feature-{position}", "feature_targets", f"{label}: feature {position} target differs")
                self.check(feature.has_class(f"tone-{position}"), "feature_tones", f"{label}: feature {position} has the wrong color token")
                self.check([n.text().strip() for n in feature.walk() if n.tag == "h3"] == [expected["label"]], "feature_labels", f"{label}: feature {position} label differs")
                self.check([n.text().strip() for n in feature.by_class("feature-text")] == [expected["text"]], "feature_text", f"{label}: feature {position} text differs")
                strong = [n.text() for n in feature.walk() if n.tag == "strong"]
                self.check((document_mode or bool(strong)) and set(strong) == set(expected.get("emphasis", [])), "feature_emphasis", f"{label}: feature {position} emphasis differs or is missing")
                self.check(all(phrase in expected["text"] for phrase in strong), "feature_emphasis", f"{label}: feature {position} emphasis is not verbatim")
            tag_source_groups = doc.by_class("tag-source-group")
            self.check(len(tag_source_groups) == feature_count, "tag_sources", f"{label}: expected {feature_count} tag source groups")
            for group, expected in zip(tag_source_groups, expected_details):
                self.check([n.text().strip() for n in group.walk() if n.tag == "h3"] == [expected["label"]], "tag_sources", f"{label}: source group label differs")
                rendered = {(n.text().strip(), n.attrs.get("href")) for n in group.walk() if n.tag == "a"}
                refs = expected.get("source_refs", [])
                expected_refs = {(r["title"], r["url"]) for r in refs if r.get("url")}
                self.check(rendered == expected_refs and bool(refs), "tag_sources", f"{label}: source references differ for {expected['label']}")
                self.check(all(r["title"] in group.text() for r in refs), "tag_sources", f"{label}: source title missing for {expected['label']}")
            titles = [n.text().strip() for n in doc.nodes if n.tag == "h1"]
            self.check(titles == [case["name"]], "case_title", f"{label}: case title differs from source")
            for paragraph in copy["paragraphs"]:
                self.check(paragraph["heading"] in doc.root.text(visible=True), "copy_headings", f"{label}: missing heading {paragraph['heading']}")
        gallery = doc.by_class("photo")
        gallery_images = [n for tile in gallery for n in tile.walk() if n.tag == "img"]
        self.check(len(gallery_images) == len(selected), "gallery_count", f"{label}: expected {len(selected)} gallery images, found {len(gallery_images)}")
        static_images = [n for n in doc.nodes if n.tag == "img" and n.attrs.get("src")]
        picker_images = [n for row in doc.by_class('download-case') for n in row.walk() if n.tag == 'img']
        self.check(static_images == gallery_images + picker_images, "only_selected_images", f"{label}: image exists outside gallery/download picker")
        if not standalone:
            downloads = json.loads((self.root / 'downloads/manifest.json').read_text(encoding='utf-8'))
            self.check([n.attrs.get('src') for n in picker_images] == ['../' + c['cover'] for c in downloads['cases']], 'download_covers', f'{label}: download cover differs from manifest')
            choices = [n for n in doc.nodes if n.tag == 'input' and n.attrs.get('name') == 'download-case']
            self.check(len(choices) == len(downloads['cases']), 'download_choices', f'{label}: missing download choices')
            for choice, item in zip(choices, downloads['cases']):
                for fmt, file in item['files'].items():
                    self.check(all(choice.attrs.get(f'data-{fmt}-{key}') == str(file[key]) for key in ('path', 'size', 'sha256')), 'download_files', f'{label}: stale download metadata')
        image_records = []
        for position, (image, expected) in enumerate(zip(gallery_images, selected), 1):
            tile = gallery[position - 1]
            expected_hash = manifest[expected["asset"]]["sha256"]
            actual_hash = self.image_digest(doc, image)
            self.check(actual_hash == expected_hash, "gallery_image_hashes", f"{label}: image {position} hash differs from {expected['asset']}")
            self.check(image.attrs.get("alt") == expected["caption"], "image_captions", f"{label}: image {position} caption differs from source")
            self.check(tile.attrs.get("data-nature") == expected["kind"], "image_nature", f"{label}: image {position} nature differs from source")
            source_number = case["gallery"].index(expected) + 1
            self.check(tile.attrs.get("data-source-number") == str(source_number), "image_source_number", f"{label}: image {position} source index differs")
            if standalone:
                self.check(image.attrs.get("src", "").startswith("data:image/"), "standalone_images", f"{label}: image {position} is not embedded")
            else:
                self.check(self.resolve(doc.path, image.attrs.get("src", "")) == (self.root / expected["asset"]).resolve(), "gallery_image_paths", f"{label}: image {position} path differs from selected asset")
            image_records.append({"asset": expected["asset"], "sha256": actual_hash, "matches_source": actual_hash == expected_hash})
            searchable = tile.text() + " " + " ".join(v for n in [tile, *tile.walk()] for v in n.attrs.values() if not v.startswith("data:"))
            for key in ("kind", "credit", "license", "originLabel"):
                if expected.get(key):
                    self.check(expected[key] in searchable, "image_attribution", f"{label}: image {position} missing {key}: {expected[key]}")
            hrefs = {n.attrs.get("href", "").rstrip("/") for n in tile.walk() if n.tag == "a"}
            for key in ("sourceUrl", "licenseUrl"):
                if expected.get(key):
                    self.check(expected[key].rstrip("/") in hrefs, "image_source_links", f"{label}: image {position} missing linked {key}")
        hrefs = {n.attrs.get("href", "").rstrip("/") for n in doc.nodes if n.tag == "a"}
        for source in case.get("sources", []):
            self.check(source["title"] in doc.root.text(), "case_sources", f"{label}: missing source title {source['title']}")
            if source.get("url"):
                self.check(source["url"].rstrip("/") in hrefs, "case_sources", f"{label}: missing source link {source['url']}")
        self.check(bool(re.search(r"非\s*AI\s*生成|不是\s*AI\s*生成|未使用\s*AI\s*生成|原文未标注\s*AI\s*生成", doc.root.text(visible=True), re.I)), "ai_disclosure", f"{label}: missing non-AI image disclosure")
        self.page_reports.append({"page": label, "case_id": case["id"], "paragraph_count": len(paragraphs), "tag_count": len(tags), "gallery_count": len(gallery_images), "standalone": standalone, "images": image_records, **({"report": REPORT["report_stats"](copy)} if report_mode else {})})

    def run(self):
        sources = json.loads((self.root / "research/source-cases.json").read_text(encoding="utf-8"))
        copies = json.loads((self.root / "research/case-copy-draft.json").read_text(encoding="utf-8"))
        assets = json.loads((self.root / "research/selected-assets.json").read_text(encoding="utf-8"))
        case_ids = [c["id"] for c in sources]
        copy_map = {c["id"]: c for c in copies}
        manifest = {item["asset"]: item for item in assets["files"]}
        case_count = len(case_ids)
        image_count = sum(len(chosen) for chosen in assets["selection"].values())
        report_copies = [c for c in copies if c.get("presentation") == "report"]
        legacy_copies = [c for c in copies if c.get("presentation") != "report"]
        report_stats = {c["id"]: REPORT["report_stats"](c) for c in report_copies}
        paragraph_count = len(legacy_copies) * 4 + sum(stats["paragraphs"] for stats in report_stats.values())
        tag_count = sum(len(c["tags"]) if c.get("presentation") == "report" else (3 if c.get("presentation") == "document" else 6) for c in copies)
        detail_count = sum(3 if c.get("presentation") == "document" else 6 for c in legacy_copies)
        self.check(case_count > 0 and len(set(case_ids)) == case_count, "source_contract", "Expected non-empty distinct source cases")
        self.check(len(copy_map) == len(copies), "source_contract", "Duplicate case copy IDs")
        self.check(set(case_ids) == set(copy_map) == set(assets["selection"]), "source_contract", "Case IDs disagree between source, copy and asset selection")
        self.check(sum(len(c["paragraphs"]) for c in legacy_copies) == len(legacy_copies) * 4, "source_contract", "Expected four accepted paragraphs per standard/document case")
        self.check(sum(len(c["tags"]) for c in copies) == tag_count, "source_contract", "Accepted tag count differs from presentation modes")
        for copy in copies:
            generic_tags = {"项目概览", "项目概况", "开发历程", "设计理念", "功能布局", "开放空间", "运营模式", "产业生态", "借鉴启示"}
            self.check(not generic_tags.intersection(copy["tags"]), "semantic_tags", f"{copy['id']}: chapter headings used as tags")
            if copy.get("presentation") == "report":
                try:
                    REPORT["validate_report"](copy)
                    self.check(True, "report_contract", "")
                except ValueError as exc:
                    self.check(False, "report_contract", f"{copy['id']}: {exc}")
                source_case = next(c for c in sources if c["id"] == copy["id"])
                indices = copy.get("source_indices", [])
                self.check(bool(indices) and all(isinstance(n, int) and 1 <= n <= len(source_case["sources"]) for n in indices), "report_source_indices", f"{copy['id']}: report source indices are invalid")
                continue
            document_mode = copy.get("presentation") == "document"
            feature_count = 3 if document_mode else 6
            self.check(len(copy["paragraphs"]) == 4, "source_contract", f"{copy['id']}: expected four paragraphs")
            self.check(all(isinstance(p.get("text"), str) and p["text"].strip() for p in copy["paragraphs"]), "source_contract", f"{copy['id']}: empty body paragraph")
            self.check(len(copy["tags"]) == len(set(copy["tags"])) == feature_count, "source_contract", f"{copy['id']}: expected {feature_count} distinct tags")
            details = copy.get("tag_details", [])
            self.check(len(details) == feature_count and [d["label"] for d in details] == copy["tags"], "source_contract", f"{copy['id']}: tag details must match all tags in order")
            self.check(len({d.get('text') for d in details}) == feature_count, "source_contract", f"{copy['id']}: tag explanations must be distinct")
            if document_mode:
                self.check([d.get("text") for d in details] == [p["text"] for p in copy["paragraphs"][1:]], "document_copy_fidelity", f"{copy['id']}: feature text must match body paragraphs")
            keywords = copy.get("keywords", [])
            valid_keywords = isinstance(keywords, list) and all(isinstance(word, str) and word.strip() for word in keywords)
            self.check(valid_keywords and len(set(keywords)) == len(keywords), "source_contract", f"{copy['id']}: keywords must be distinct non-empty text")
            for detail in details:
                phrases = detail.get("emphasis", [])
                self.check(isinstance(phrases, list) and (document_mode or bool(phrases)) and all(isinstance(p, str) and p and p in detail.get("text", "") for p in phrases), "source_contract", f"{copy['id']}: invalid verbatim emphasis in {detail['label']}")
                refs = detail.get("source_refs", [])
                self.check(bool(refs) and all(r.get("title") and (urlsplit(r.get("url", "")).scheme in {"http", "https"} or (r.get("type") == "user-document" and not r.get("url"))) for r in refs), "source_contract", f"{copy['id']}: invalid source in {detail['label']}")
        self.check(len(manifest) == len(assets["files"]) == image_count, "source_contract", "Expected one unique manifest record per selected image")
        for case in sources:
            chosen = assets["selection"][case["id"]]
            self.check(len(chosen) in {1, 2, 3, 5, 7, 8, 9, 10} and len(set(chosen)) == len(chosen), "source_contract", f"{case['id']}: expected 1, 2, 3, 5, 7, 8, 9 or 10 distinct selected images")
            self.check(all(isinstance(n, int) and 1 <= n <= len(case["gallery"]) for n in chosen), "source_contract", f"{case['id']}: selected image index is outside gallery")
        selected_by_case = {c["id"]: [c["gallery"][i - 1] for i in assets["selection"][c["id"]]] for c in sources}
        selected_paths = [g["asset"] for selected in selected_by_case.values() for g in selected]
        self.check(Counter(selected_paths) == Counter(manifest.keys()), "source_contract", "Selected gallery assets and asset manifest differ")
        asset_report = []
        for selected in selected_by_case.values():
            for image in selected:
                record = manifest.get(image["asset"], {})
                asset_path = self.root / image["asset"]
                actual = hashlib.sha256(asset_path.read_bytes()).hexdigest() if asset_path.is_file() else None
                self.check(actual == record.get("sha256") and actual is not None, "asset_hashes", f"Missing or modified image: {image['asset']}")
                self.check(record.get("generated") is False, "non_generated_assets", f"Asset provenance does not explicitly exclude generated imagery: {image['asset']}")
                self.check(record.get("kind") == image.get("kind") and bool(record.get("source")), "asset_source_records", f"Image kind or source provenance differs: {image['asset']}")
                self.check(bool(image.get("originLabel") or image.get("credit") or image.get("sourceUrl")), "asset_source_records", f"No source reference for {image['asset']}")
                self.check(not re.search(r"AI\s*生成|生成图|效果图", image.get("kind", ""), re.I), "non_generated_assets", f"Non-documentary image selected: {image['asset']}")
                asset_report.append({"asset": image["asset"], "sha256": actual, "matches_manifest": actual == record.get("sha256"), "kind": image.get("kind"), "generated": record.get("generated")})
        home = self.read_doc(self.root / "index.html")
        if home:
            links = home.by_class("case-link")
            expected_links = [f"cases/{slug}.html" for slug in case_ids]
            self.check([n.attrs.get("href") for n in links] == expected_links, "home_case_navigation", "Homepage case navigation differs from source order/IDs")
            for card, case in zip(home.by_class("case-card"), sources):
                self.check([n.text().strip() for n in card.walk() if n.tag == "h2"] == [case["name"]], "home_case_titles", f"Homepage title differs: {case['id']}")
                groups = card.by_class("card-tags")
                tags = [n.text().strip() for group in groups for n in group.children if isinstance(n, Node)]
                self.check(tags == copy_map[case["id"]]["tags"], "home_case_tags", f"Homepage tags differ: {case['id']}")
                chips = [n for group in groups for n in group.children if isinstance(n, Node)]
                report_mode = copy_map[case["id"]].get("presentation") == "report"
                self.check(all(chip.has_class(f"tone-{(i - 1) % 6 + 1 if report_mode else i}") for i, chip in enumerate(chips, 1)), "home_tag_tones", f"Homepage tag colors differ: {case['id']}")
                self.check(all(tag in card.attrs.get("data-search", "") for tag in tags), "home_tag_search", f"Homepage search omits tags: {case['id']}")
                expected_keywords = copy_map[case["id"]].get("keywords", [])
                keyword_groups = card.by_class("card-keywords")
                keywords = [n.text().strip() for group in keyword_groups for n in group.children if isinstance(n, Node)]
                self.check(keywords == expected_keywords, "home_keywords", f"Homepage supplementary keywords differ: {case['id']}")
                self.check(all(word in card.attrs.get("data-search", "") for word in expected_keywords), "home_keyword_search", f"Homepage search omits supplementary keywords: {case['id']}")
                images = [n for n in card.walk() if n.tag == "img"]
                selected = selected_by_case[case["id"]][0]
                self.check(len(images) == 1 and self.image_digest(home, images[0]) == manifest[selected["asset"]]["sha256"], "home_cover_hashes", f"Homepage cover differs from selected source: {case['id']}")
        for case in sources:
            doc = self.read_doc(self.root / f"cases/{case['id']}.html")
            if doc:
                self.check_case(doc, case, copy_map[case["id"]], selected_by_case[case["id"]], manifest)
        demo = self.read_doc(self.root / "deliverables/taoxichuan-case-demo.html")
        if demo:
            case = next(c for c in sources if c["id"] == "taoxichuan")
            self.check_case(demo, case, copy_map[case["id"]], selected_by_case[case["id"]], manifest, standalone=True)
        for doc in list(self.docs.values()):
            self.check_dependencies(doc)
        return {
            "status": "passed" if not self.errors else "failed",
            "checked_at_utc": datetime.now(timezone.utc).isoformat(),
            "dependencies": "Python standard library only",
            "scope": {"expected_cases": case_count, "expected_case_paragraphs": paragraph_count, "expected_case_tags": tag_count, "expected_tag_details": detail_count, "expected_report_sections": sum(s["sections"] for s in report_stats.values()), "expected_report_tables": sum(s["tables"] for s in report_stats.values()), "expected_report_table_cells": sum(s["table_cells"] for s in report_stats.values()), "expected_supplementary_keywords": sum(len(c.get("keywords", [])) for c in copies), "expected_selected_images": image_count, "html_pages_checked": len(self.docs)},
            "limitations": ["Static integrity audit; visual layout and browser behavior require separate acceptance.", "Non-generated provenance is validated against adopted local records, not inferred from image pixels.", "Remote source links are preserved but not fetched by this local-only audit."],
            "checks_executed": dict(sorted(self.checks.items())),
            "failure_count": len(self.errors),
            "failures": self.errors,
            "assets": asset_report,
            "pages": self.page_reports,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        report = Audit(args.root).run()
    except (OSError, ValueError, KeyError, IndexError) as exc:
        report = {"status": "failed", "failure_count": 1, "failures": [{"check": "audit_input", "message": str(exc)}]}
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
