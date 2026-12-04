"""Build and verify the minimal Cloudflare Pages upload (standard library only)."""

from __future__ import annotations

import base64
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import re
import shutil
from urllib.parse import unquote, urlsplit
import zipfile


ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "release"
SITE = RELEASE / "site"
MAX_FILE_BYTES = 25 * 1024 * 1024


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def within_root(path: Path, parent: Path) -> Path:
    resolved = path.resolve()
    if not resolved.is_relative_to(parent.resolve()) or resolved == parent.resolve():
        raise ValueError(f"Path escapes expected directory: {path}")
    return resolved


class Page(HTMLParser):
    def __init__(self, content: str):
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.links: list[tuple[str, str]] = []
        self.scripts: list[str] = []
        self.styles: list[str] = []
        self.active: str | None = None
        self.inline: list[str] = []
        self.feed(content)
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]):
        attributes = dict(attrs)
        if attributes.get("id"):
            if attributes["id"] in self.ids:
                raise ValueError(f"Duplicate id: {attributes['id']}")
            self.ids.add(attributes["id"])
        for key, value in attrs:
            if key.lower().startswith("on"):
                raise ValueError("Inline event handlers are not allowed by the CSP")
            if key == "style":
                raise ValueError("Inline style attributes are not allowed by the CSP")
            if key in {"src", "href", "poster"} and value:
                self.links.append((f"{tag}.{key}", value))
            if key == "srcset" and value:
                raise ValueError("Add an explicit srcset validator before using srcset")
        if tag in {"script", "style"}:
            self.active = tag
            self.inline = []

    def handle_data(self, data: str):
        if self.active:
            self.inline.append(data)

    def handle_endtag(self, tag: str):
        if tag == self.active:
            (self.scripts if tag == "script" else self.styles).append("".join(self.inline))
            self.active = None
            self.inline = []


def csp_hashes(pages: dict[str, Page], attribute: str) -> list[str]:
    values = {
        "'sha256-" + base64.b64encode(hashlib.sha256(content.encode("utf-8")).digest()).decode("ascii") + "'"
        for page in pages.values()
        for content in getattr(page, attribute)
    }
    return sorted(values)


def validate_links(pages: dict[str, Page], included: set[str]) -> dict[str, int]:
    local_links = external_links = data_images = 0
    image_paths: set[str] = set()
    for name, page in pages.items():
        links = list(page.links)
        for style in page.styles:
            links.extend(("style.url", match[1]) for match in re.findall(r"url\(\s*(['\"]?)(.*?)\1\s*\)", style))
        for kind, value in links:
            parsed = urlsplit(value)
            if parsed.scheme == "data":
                if kind not in {"img.src", "link.href"} or not value.startswith("data:image/"):
                    raise ValueError(f"Unsupported data resource: {name}: {kind}")
                data_images += 1
                continue
            if parsed.scheme or parsed.netloc:
                if kind != "a.href" or parsed.scheme not in {"https", "http", "mailto"}:
                    raise ValueError(f"External subresource / unsupported link: {name}: {kind}: {value}")
                external_links += 1
                continue
            path = unquote(parsed.path)
            target_path = (ROOT / path.lstrip("/")) if path.startswith("/") else (ROOT / name).parent / path
            if not path:
                target_path = ROOT / name
            if path.endswith("/"):
                target_path /= "index.html"
            target = within_root(target_path, ROOT).relative_to(ROOT).as_posix()
            if target not in included:
                raise ValueError(f"Link is outside upload or missing: {name}: {value} -> {target}")
            if parsed.fragment and target in pages and unquote(parsed.fragment) not in pages[target].ids:
                raise ValueError(f"Missing fragment: {name}: {value}")
            if kind == "img.src":
                image_paths.add(target)
            local_links += 1
    return {
        "local_links_checked": local_links,
        "external_reference_links_preserved": external_links,
        "data_image_links": data_images,
        "referenced_image_files": len(image_paths),
    }


def main():
    selection_path = ROOT / "research/selected-assets.json"
    copy_path = ROOT / "research/case-copy-draft.json"
    original_copy_hash = sha256(copy_path.read_bytes())
    selected = json.loads(selection_path.read_text(encoding="utf-8"))
    assets = selected["files"]
    cases = sorted((ROOT / "cases").glob("*.html"))
    if len(cases) != len(selected["selection"]) or {path.stem for path in cases} != set(selected["selection"]):
        raise ValueError("Case HTML files do not match selected case IDs")
    names = ["index.html", "lessons.html", "downloads/lessons.html", *(path.relative_to(ROOT).as_posix() for path in cases)]
    names.extend(item["asset"] for item in assets)
    downloads = json.loads((ROOT / 'downloads/manifest.json').read_text(encoding='utf-8'))
    if {case['id'] for case in downloads['cases']} != set(selected['selection']):
        raise ValueError('Download manifest does not match current cases')
    names.append('downloads/manifest.json')
    for case in downloads['cases']:
        for fmt in ('html', 'pptx'):
            item = case['files'][fmt]
            if item['path'] != f"downloads/{case['id']}.{fmt}":
                raise ValueError('Unexpected download path')
            content = within_root(ROOT / item['path'], ROOT).read_bytes()
            if len(content) != item['size'] or sha256(content) != item['sha256']:
                raise ValueError(f"Stale download manifest: {item['path']}")
            names.append(item['path'])
    if len(names) != len(set(names)):
        raise ValueError("Duplicate files in release allowlist")
    payloads: dict[str, bytes] = {}
    for name in names:
        if "\\" in name or PurePosixPath(name).is_absolute():
            raise ValueError(f"Non-relative release path: {name}")
        source = within_root(ROOT / name, ROOT)
        if source.relative_to(ROOT).as_posix() != name:
            raise ValueError(f"Non-canonical release path: {name}")
        payloads[name] = source.read_bytes()
    for item in assets:
        if not item["asset"].startswith("assets/") or sha256(payloads[item["asset"]]) != item["sha256"]:
            raise ValueError(f"Selected image failed source checksum: {item['asset']}")
    # HTML preprocessing normalizes CRLF/CR to LF before CSP hashes are checked.
    pages = {
        name: Page(data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n"))
        for name, data in payloads.items() if name.endswith(".html")
    }
    checks = validate_links(pages, set(payloads))
    if checks["referenced_image_files"] != len(assets):
        raise ValueError("The selected image list and referenced images differ")
    script_hashes = csp_hashes(pages, "scripts")
    style_hashes = csp_hashes(pages, "styles")
    policy = "; ".join([
        "default-src 'none'",
        "script-src " + " ".join(script_hashes),
        "script-src-attr 'none'",
        "style-src " + " ".join(style_hashes),
        "style-src-attr 'none'",
        "img-src 'self' data:",
        "font-src 'self'",
        "connect-src 'self'",
        "object-src 'none'",
        "base-uri 'none'",
        "form-action 'none'",
        "frame-ancestors 'none'",
        "worker-src 'none'",
    ])
    headers = "\n".join([
        "/*",
        "  Cache-Control: private, no-store, max-age=0, no-transform",
        "  X-Robots-Tag: noindex, nofollow, noarchive, nosnippet",
        "  X-Content-Type-Options: nosniff",
        "  Referrer-Policy: same-origin",
        "  X-Frame-Options: DENY",
        "  Content-Security-Policy: " + policy,
        "",
    ])
    if any(len(line.encode("utf-8")) > 2000 for line in headers.splitlines()):
        raise ValueError("A Cloudflare Pages _headers line exceeds 2000 bytes")
    payloads["_headers"] = headers.encode("utf-8")
    oversized = [name for name, data in payloads.items() if len(data) > MAX_FILE_BYTES]
    if oversized:
        raise ValueError(f"Files exceed the Pages 25 MiB limit: {oversized}")
    # Only replace this script's generated release/site after checking its boundary.
    if RELEASE.is_symlink() or SITE.is_symlink():
        raise ValueError("The generated output directory must not be a symlink")
    within_root(RELEASE, ROOT)
    within_root(SITE, RELEASE)
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)
    files = []
    for name, data in sorted(payloads.items()):
        destination = within_root(SITE / name, SITE)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        if destination.read_bytes() != data:
            raise ValueError(f"Copied content mismatch: {name}")
        files.append({"path": name, "size": len(data), "sha256": sha256(data)})
    archive_path = RELEASE / "hylpro-case-library-visual.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(payloads.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    with zipfile.ZipFile(archive_path) as archive:
        if archive.testzip() is not None or set(archive.namelist()) != set(payloads):
            raise ValueError("ZIP integrity / root structure validation failed")
        for name, data in payloads.items():
            if archive.read(name) != data:
                raise ValueError(f"ZIP content mismatch: {name}")
    if sha256(copy_path.read_bytes()) != original_copy_hash:
        raise ValueError("Case copy changed during packaging")
    summary = {
        "file_count": len(files),
        "html_count": len(pages),
        "image_count": len(assets),
        "total_bytes": sum(item["size"] for item in files),
        "largest_file_bytes": max(item["size"] for item in files),
        "zip_bytes": archive_path.stat().st_size,
        "zip_sha256": sha256(archive_path.read_bytes()),
        "csp_script_hash_count": len(script_hashes),
        "csp_style_hash_count": len(style_hashes),
        "case_copy_sha256": original_copy_hash,
        "selected_assets_sha256": sha256(selection_path.read_bytes()),
        "checks": checks,
    }
    manifest = {"format": 1, "summary": summary, "csp": policy, "files": files}
    (RELEASE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"upload_directory": str(SITE), "zip": str(archive_path), **summary}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
