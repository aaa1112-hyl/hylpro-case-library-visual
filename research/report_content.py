"""Validate and render full document reports without shortening their content."""
import html
import re


def validate_report(copy):
    if copy.get("presentation") != "report":
        raise ValueError("Expected report presentation")
    if copy.get("paragraphs") != [] or copy.get("tag_details") != []:
        raise ValueError("Report content belongs in sections, not duplicate summary paragraphs")
    sections = copy.get("sections")
    if not isinstance(sections, list) or len(sections) != 8:
        raise ValueError("Expected eight complete report sections")
    ids = [section.get("id") for section in sections]
    if any(not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9-]*", value) for value in ids) or len(set(ids)) != len(ids):
        raise ValueError("Report section IDs must be distinct URL-safe text")
    headings = [section.get("heading") for section in sections]
    if any(not isinstance(value, str) or not value.strip() for value in headings):
        raise ValueError("Report section headings must contain text")
    tags, targets = copy.get("tags", []), copy.get("tag_targets", [])
    if not tags or any(not isinstance(t, str) or not t.strip() for t in tags) or len(set(tags)) != len(tags):
        raise ValueError("Report tags must be distinct descriptive text")
    if len(targets) != len(tags) or any(target not in ids for target in targets):
        raise ValueError("Every report tag must target an existing section")
    for section in sections:
        blocks = section.get("blocks")
        if not isinstance(blocks, list) or not blocks:
            raise ValueError(f"Empty report section: {section['id']}")
        for block in blocks:
            kind = block.get("type")
            if kind in {"paragraph", "subheading"}:
                if not isinstance(block.get("text"), str) or not block["text"].strip():
                    raise ValueError(f"Empty report text: {section['id']}")
            elif kind == "table":
                rows = block.get("rows")
                if not isinstance(rows, list) or not rows or any(not isinstance(row, list) or not row for row in rows):
                    raise ValueError(f"Missing report table cells: {section['id']}")
                if len({len(row) for row in rows}) != 1 or any(not isinstance(cell, str) for row in rows for cell in row):
                    raise ValueError(f"Invalid report table grid: {section['id']}")
                if not isinstance(block.get("header"), bool):
                    raise ValueError(f"Explicit report table header required: {section['id']}")
            else:
                raise ValueError(f"Unsupported report block: {kind!r}")
    refs = copy.get("source_refs")
    if not isinstance(refs, list) or not refs:
        raise ValueError("Report source references are required")
    for ref in refs:
        url = ref.get("url", "")
        if not ref.get("title") or not ((ref.get("type") == "user-document" and not url) or str(url).startswith(("https://", "http://"))):
            raise ValueError("Invalid report source reference")
    if not isinstance(copy.get("source_note"), str) or not copy["source_note"].strip():
        raise ValueError("The document's source note must be retained")
    metadata = copy.get("report_metadata", {})
    if not isinstance(metadata, dict) or any(not isinstance(value, str) for value in metadata.values()):
        raise ValueError("Report metadata must contain text")
    return sections


def report_stats(copy):
    blocks = [block for section in copy["sections"] for block in section["blocks"]]
    return {
        "sections": len(copy["sections"]),
        "paragraphs": sum(block["type"] == "paragraph" for block in blocks),
        "subheadings": sum(block["type"] == "subheading" for block in blocks),
        "tables": sum(block["type"] == "table" for block in blocks),
        "table_cells": sum(sum(len(row) for row in block["rows"]) for block in blocks if block["type"] == "table"),
    }


def render_report_html(copy):
    sections = validate_report(copy)
    e = html.escape
    metadata = copy.get("report_metadata", {})
    parts = ['<header class="report-intro"><h2 id="notes-title">案例分析</h2>']
    for key, label in (("subtitle", ""), ("location_scale", ""), ("data_as_of", "资料时点：")):
        if metadata.get(key, "").strip():
            parts.append(f'<p class="report-meta report-meta-{key}">{e(label + metadata[key].strip())}</p>')
    parts.append('</header>')
    parts.append('<nav class="report-contents" aria-label="阅读目录"><span>阅读目录</span>' + ''.join(
        f'<a href="#section-{e(section["id"])}">{e(section["heading"])}</a>' for section in sections
    ) + '</nav>')
    for position, section in enumerate(sections, 1):
        parts.append(f'<section class="report-section" id="section-{e(section["id"])}" tabindex="-1"><div class="report-heading"><span aria-hidden="true">{position:02d}</span><h3>{e(section["heading"])}</h3></div><div class="report-blocks">')
        for index, block in enumerate(section["blocks"]):
            kind = block["type"]
            attrs = f'data-block-index="{index}" data-block-type="{kind}"'
            if "source_body_index" in block:
                attrs += f' data-source-body-index="{e(str(block["source_body_index"]), quote=True)}"'
            if kind == "paragraph":
                parts.append(f'<p class="report-block report-paragraph" {attrs}>{e(block["text"])}</p>')
            elif kind == "subheading":
                parts.append(f'<h4 class="report-block report-subheading" {attrs}>{e(block["text"])}</h4>')
            else:
                parts.append(f'<div class="report-block report-table-wrap" {attrs} role="region" aria-label="{e(section["heading"])} 表格 {index + 1}" tabindex="0"><table>')
                rows = block["rows"]
                if block["header"]:
                    parts.append('<thead><tr>' + ''.join(f'<th scope="col">{e(cell)}</th>' for cell in rows[0]) + '</tr></thead>')
                parts.append('<tbody>')
                for row in rows[1:] if block["header"] else rows:
                    parts.append('<tr>' + ''.join(f'<td>{e(cell)}</td>' for cell in row) + '</tr>')
                parts.append('</tbody></table></div>')
        parts.append('</div></section>')
    parts.append('<div class="report-document-sources"><h3>原文资料说明</h3><p class="report-source-note">' + e(copy["source_note"]) + '</p></div>')
    return '\n'.join(parts)


def render_report_sources(copy):
    items = []
    for ref in copy["source_refs"]:
        label = html.escape(ref["title"])
        if ref.get("url"):
            label = f'<a href="{html.escape(ref["url"], quote=True)}" target="_blank" rel="noopener noreferrer">{label}</a>'
        items.append('<li>' + label + '</li>')
    return '<h2>正文来源</h2><ul class="report-source-refs source-list">' + ''.join(items) + '</ul>'


def render_report_markdown(copy):
    sections = validate_report(copy)
    lines = []
    for key, label in (("subtitle", ""), ("location_scale", ""), ("data_as_of", "资料时点：")):
        value = copy.get("report_metadata", {}).get(key, "").strip()
        if value:
            lines += [label + value, '']
    for section in sections:
        lines += ['### ' + section["heading"], '']
        for block in section["blocks"]:
            if block["type"] == "paragraph":
                lines += [block["text"], '']
            elif block["type"] == "subheading":
                lines += ['#### ' + block["text"], '']
            else:
                # HTML tables retain a header-free indicator row and newlines
                # without inventing the mandatory header of a Markdown table.
                lines.append('<table>')
                for index, row in enumerate(block["rows"]):
                    tag = 'th' if index == 0 and block["header"] else 'td'
                    lines.append('<tr>' + ''.join(f'<{tag}>' + html.escape(cell).replace('\n', '<br>') + f'</{tag}>' for cell in row) + '</tr>')
                lines += ['</table>', '']
    lines += ['### 原文资料说明', '', copy["source_note"], '']
    return lines
