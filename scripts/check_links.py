#!/usr/bin/env python3
"""Link and reference checker for the observatory.

Two modes:

- Offline (default, no network): validates the shape of every source URL in
  ``data/*.json``, verifies that relative links in Markdown files resolve to
  files that exist, and verifies that same-page anchor links resolve to
  headings using GitHub-style anchor slugging. This is the mode CI runs,
  because a knowledge layer whose internal references rot is not a knowledge
  layer.
- Online (``--online``): additionally probes every unique external URL over
  the network. Responses are classified as ok / blocked / broken. Blocked
  (HTTP 401/403/429) means the server refuses automated clients; it is a
  warning, not a failure, because it says nothing about whether the source
  exists — some sites documented in this repository explicitly block
  non-browser clients. Broken (404/410/5xx, DNS failure, connection error)
  is an error. Network checking is inherently less reliable than the
  repository's own provenance discipline; use it as a maintenance aid, not
  as a gate for truth.

Exit code is 0 when no errors are found, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

URL_RE = re.compile(r"^https?://[^\s]+$")
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^```")

MARKDOWN_GLOBS = ["*.md", "docs/**/*.md", "data/*.md", "exports/*.md"]
DATA_GLOB = "data/*.json"


def strip_code(text: str) -> str:
    """Remove fenced code blocks and inline code spans before link scanning."""
    out_lines = []
    fenced = False
    for line in text.splitlines():
        if FENCE_RE.match(line.strip()) or line.strip().startswith("~~~"):
            fenced = not fenced
            continue
        if not fenced:
            out_lines.append(line)
    text = "\n".join(out_lines)
    return re.sub(r"`[^`]*`", "", text)


def github_slug(title: str) -> str:
    """Approximate GitHub's heading-anchor slugging."""
    title = re.sub(r"<[^>]+>", "", title)  # strip html tags
    title = title.strip().lower()
    out = []
    for ch in title:
        if ch == " ":
            out.append("-")
        elif ch in "-_":
            out.append(ch)
        elif unicodedata.category(ch).startswith(("L", "N")):
            out.append(ch)
    return "".join(out)


def anchors_for(text: str) -> set[str]:
    """Anchor slugs a GitHub-style renderer would assign, incl. dedup suffixes."""
    anchors: dict[str, int] = {}
    result = set()
    fenced = False
    for line in text.splitlines():
        stripped = line.strip()
        if FENCE_RE.match(stripped) or stripped.startswith("~~~"):
            fenced = not fenced
            continue
        if fenced:
            continue
        match = HEADING_RE.match(line)
        if match:
            base = github_slug(strip_code_inline(match.group(1)))
            count = anchors.get(base, 0)
            anchors[base] = count + 1
            result.add(base if count == 0 else f"{base}-{count}")
    return result


def strip_code_inline(text: str) -> str:
    return re.sub(r"[`*_~]", "", text)


def collect_markdown(root: Path) -> list[Path]:
    files: set[Path] = set()
    for pattern in MARKDOWN_GLOBS:
        files.update(root.glob(pattern))
    return sorted(files)


def check_offline(root: Path, errors: list[str], warnings: list[str]) -> tuple[int, int]:
    n_urls = 0
    n_md_links = 0

    # data-file URL shapes
    for data_path in sorted(root.glob(DATA_GLOB)):
        try:
            doc = json.loads(data_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue  # invalid JSON is validate_data.py's job to report

        def walk(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if k == "url" and isinstance(v, str):
                        yield v
                    else:
                        yield from walk(v)
            elif isinstance(obj, list):
                for item in obj:
                    yield from walk(item)

        for url in walk(doc):
            n_urls += 1
            if not URL_RE.match(url):
                errors.append(f"{data_path.relative_to(root)}: malformed url {url!r}")
            elif url.startswith("http://"):
                warnings.append(f"{data_path.relative_to(root)}: non-https url {url}")

    # markdown links
    for md_path in collect_markdown(root):
        rel = md_path.relative_to(root)
        text = md_path.read_text(encoding="utf-8")
        scannable = strip_code(text)
        local_anchors = anchors_for(text)
        for target in MD_LINK_RE.findall(scannable):
            n_md_links += 1
            if target.startswith(("http://", "https://")):
                if not URL_RE.match(target):
                    errors.append(f"{rel}: malformed external link {target!r}")
                continue
            if target.startswith("#"):
                anchor = target[1:]
                if anchor and anchor not in local_anchors:
                    errors.append(f"{rel}: anchor link {target!r} matches no heading in this file")
                continue
            file_part, _, _anchor = target.partition("#")
            if not file_part:
                continue
            resolved = (md_path.parent / file_part).resolve()
            try:
                resolved.relative_to(root)
            except ValueError:
                errors.append(f"{rel}: link {target!r} escapes the repository root")
                continue
            if not resolved.exists():
                errors.append(f"{rel}: link target does not exist: {target!r}")
    return n_urls, n_md_links


def probe(url: str, timeout: float) -> tuple[str, str]:
    """Return (classification, detail) for one URL."""
    import urllib.error
    import urllib.request

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, method=method, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                status = response.status
                return ("ok", f"HTTP {status}") if status < 400 else classify_status(status, url)
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in (405, 501):
                continue  # server does not implement HEAD; retry with GET
            return classify_status(exc.code, url)
        except Exception as exc:  # noqa: BLE001 - network failure modes are legion
            return ("broken", f"{type(exc).__name__}: {exc}")
    return ("broken", "unreachable")


def classify_status(status: int, url: str) -> tuple[str, str]:
    if status < 400:
        return ("ok", f"HTTP {status}")
    if status in (401, 403, 429):
        return ("blocked", f"HTTP {status}")
    return ("broken", f"HTTP {status}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="repository root (default: parent of this script)",
    )
    parser.add_argument("--online", action="store_true", help="probe external URLs over the network")
    parser.add_argument("--timeout", type=float, default=15.0, help="per-request timeout in seconds")
    parser.add_argument("--jobs", type=int, default=8, help="concurrent probes in --online mode")
    args = parser.parse_args()
    root = args.root.resolve()

    errors: list[str] = []
    warnings: list[str] = []

    n_urls, n_md_links = check_offline(root, errors, warnings)
    print(f"offline: checked {n_urls} data urls and {n_md_links} markdown links")

    if args.online:
        urls = set()
        for data_path in sorted(root.glob(DATA_GLOB)):
            try:
                doc = json.loads(data_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue

            def walk(obj):
                if isinstance(obj, dict):
                    for k, v in obj.items():
                        if k == "url" and isinstance(v, str) and v.startswith("http"):
                            yield v
                        else:
                            yield from walk(v)
                elif isinstance(obj, list):
                    for item in obj:
                        yield from walk(item)

            urls.update(walk(doc))
        for md_path in collect_markdown(root):
            scannable = strip_code(md_path.read_text(encoding="utf-8"))
            for target in MD_LINK_RE.findall(scannable):
                if target.startswith("http"):
                    urls.add(target)

        print(f"online: probing {len(urls)} unique urls with {args.jobs} workers...")
        results: dict[str, tuple[str, str]] = {}
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures = {pool.submit(probe, url, args.timeout): url for url in sorted(urls)}
            for future in as_completed(futures):
                url = futures[future]
                results[url] = future.result()
        counts = {"ok": 0, "blocked": 0, "broken": 0}
        for url in sorted(results):
            classification, detail = results[url]
            counts[classification] += 1
            if classification == "broken":
                errors.append(f"online: {url} -> {detail}")
            elif classification == "blocked":
                warnings.append(f"online: {url} -> {detail} (unverifiable, not necessarily broken)")
        print(
            f"online: {counts['ok']} ok, {counts['blocked']} blocked/unverifiable, "
            f"{counts['broken']} broken"
        )

    print()
    for msg in warnings:
        print(f"WARNING: {msg}")
    for msg in errors:
        print(f"ERROR:   {msg}")
    print()
    if errors:
        print(f"link check FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
    else:
        print(f"link check PASSED: 0 errors, {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
