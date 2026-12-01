#!/usr/bin/env python3
"""Validate the static site artifacts before they reach the GitHub Pages branch."""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlparse
import xml.etree.ElementTree as ET
from content_dedup import normalize_subject

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "redeemedhackerpro.com"
SITEMAP = ROOT / "sitemap.xml"
MANIFEST = ROOT / "content" / "published_manifest.json"
ROBOTS = ROOT / "robots.txt"
CNAME = ROOT / "CNAME"
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def site_file_for_url_path(path: str) -> Path:
    decoded = unquote(path)
    path_parts = PurePosixPath(decoded).parts
    if any(part in (".", "..") for part in path_parts):
        fail(f"sitemap path contains traversal components: {path!r}")

    if decoded in ("", "/"):
        relative = "index.html"
    else:
        relative = decoded.lstrip("/")
        if relative.endswith("/"):
            relative += "index.html"

    candidate = (ROOT / relative).resolve()
    try:
        candidate.relative_to(ROOT.resolve())
    except ValueError:
        fail(f"sitemap path escapes repository root: {path!r}")
    return candidate


def main() -> None:
    for required in (SITEMAP, MANIFEST, ROBOTS, CNAME, ROOT / "index.html",
                     ROOT / "posts" / "index.html", ROOT / "small-business-cybersecurity-guide.html", ROOT / "privacy.html",
                     ROOT / "terms.html", ROOT / "services" / "business-security-awareness.html", ROOT / "docs" / "SMALL-TEAM-CYBERSECURITY-AWARENESS-WORKSHOP.md", ROOT / "docs" / "CLIENT-PROPOSAL-AND-DELIVERY-TEMPLATE.md", ROOT / "docs" / "CLIENT-ONBOARDING-AND-QUALITY-CHECKLIST.md"):
        if not required.is_file():
            fail(f"required site file is missing: {required.relative_to(ROOT)}")

    cname = CNAME.read_text(encoding="utf-8").strip().lower()
    if cname != DOMAIN:
        fail(f"CNAME must be {DOMAIN!r}, found {cname!r}")

    robots = ROBOTS.read_text(encoding="utf-8")
    expected_sitemap = f"Sitemap: https://{DOMAIN}/sitemap.xml"
    if expected_sitemap not in robots:
        fail("robots.txt does not point to the production sitemap")

    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"published manifest is not valid JSON: {exc}")

    items = manifest.get("items")
    if not isinstance(items, list):
        fail("published manifest must contain an items array")

    manifest_paths: set[str] = set()
    for number, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            fail(f"manifest item {number} is not an object")
        for key in ("date", "topic", "title", "category", "path", "content_hash"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                fail(f"manifest item {number} has a missing or empty {key!r}")
        try:
            date.fromisoformat(item["date"])
        except ValueError:
            fail(f"manifest item {number} has an invalid ISO date: {item['date']!r}")

        path = item["path"]
        parts = PurePosixPath(path).parts
        if (
            not path.startswith("posts/")
            or not path.endswith(".html")
            or any(part in ("", ".", "..") for part in parts)
        ):
            fail(f"manifest item {number} has an invalid post path: {path!r}")
        if path in manifest_paths:
            fail(f"manifest contains a duplicate post path: {path}")
        manifest_paths.add(path)

        content_hash = item["content_hash"]
        if not re.fullmatch(r"[0-9a-f]{64}", content_hash):
            fail(f"manifest item {number} has an invalid SHA-256 content hash")

        posts_root = (ROOT / "posts").resolve()
        article_path = (ROOT / path).resolve()
        try:
            article_path.relative_to(posts_root)
        except ValueError:
            fail(f"manifest article escapes the posts directory: {path!r}")
        if not article_path.is_file():
            fail(f"manifest references a missing article: {path}")

    try:
        xml_root = ET.parse(SITEMAP).getroot()
    except (OSError, ET.ParseError) as exc:
        fail(f"sitemap.xml is not well-formed XML: {exc}")

    if not xml_root.tag.endswith("urlset"):
        fail("sitemap root element must be urlset")

    locations = xml_root.findall(f"{SITEMAP_NS}url/{SITEMAP_NS}loc")
    if not locations:
        fail("sitemap contains no URL entries")
    if len(locations) > 50_000:
        fail("sitemap exceeds the standard 50,000 URL limit")

    latest_by_topic: dict[str, dict] = {}
    for item in items:
        topic_key = normalize_subject(item.get("topic") or item.get("title", ""))
        if not topic_key:
            continue
        previous = latest_by_topic.get(topic_key)
        if previous is None or item.get("date", "") >= previous.get("date", ""):
            latest_by_topic[topic_key] = item

    canonical_paths = {item["path"] for item in latest_by_topic.values()}
    for item in items:
        topic_key = normalize_subject(item.get("topic") or item.get("title", ""))
        expected_path = latest_by_topic[topic_key]["path"]
        expected_url = f"https://{DOMAIN}/{expected_path}"
        article_html = (ROOT / item["path"]).read_text(encoding="utf-8")
        if item["path"] in canonical_paths:
            article_match = re.search(
                r"<article\b[\s\S]*?</article>",
                article_html,
                flags=re.IGNORECASE,
            )
            if not article_match:
                fail(f"canonical article has no article content container: {item['path']}")
            article_text = re.sub(
                r"<(script|style)\b[\s\S]*?</\1>",
                " ",
                article_match.group(0),
                flags=re.IGNORECASE,
            )
            article_text = re.sub(r"<[^>]+>", " ", article_text)
            article_text = re.sub(r"&(?:[a-zA-Z]+|#\d+);", " ", article_text)
            article_word_count = len(article_text.split())
            if article_word_count < 150:
                fail(
                    f"canonical article is too short ({article_word_count} words): "
                    f"{item['path']}"
                )
        canonical_tags = re.findall(
            r'<link\b[^>]*\brel=["\']canonical["\'][^>]*>',
            article_html,
            flags=re.IGNORECASE,
        )
        # Legacy pages may not yet have a canonical tag. When present, it must
        # be unique and point to the preferred newest topic version. The sitemap
        # itself is required to list only preferred URLs.
        if len(canonical_tags) > 1:
            fail(f"article has more than one canonical link: {item['path']}")
        if canonical_tags:
            tag = canonical_tags[0]
            href_part = tag.split("href=", 1)[1].strip()
            quote_char = href_part[0]
            canonical_href = href_part.split(quote_char, 2)[1]
            if canonical_href != expected_url:
                fail(f"article canonical URL does not match newest topic version: {item['path']}")

    sitemap_paths: set[str] = set()
    for entry in locations:
        if entry.text is None:
            fail("sitemap contains an empty loc element")
        url = urlparse(entry.text.strip())
        if url.scheme != "https" or url.netloc.lower() != DOMAIN:
            fail(f"sitemap contains an unexpected URL: {entry.text!r}")
        if url.query or url.fragment:
            fail(f"sitemap URL must not contain a query or fragment: {entry.text!r}")

        path = url.path or "/"
        if path in sitemap_paths:
            fail(f"sitemap contains a duplicate URL path: {path}")
        sitemap_paths.add(path)

        target = site_file_for_url_path(path)
        if not target.is_file():
            fail(f"sitemap URL points to a missing site file: {entry.text!r}")

    # Every HTML page advertised in the sitemap must have its own canonical URL,
    # a useful description, and a title. This includes legal and utility pages,
    # not only the learning articles.
    for path in sorted(sitemap_paths):
        target = site_file_for_url_path(path)
        if target.suffix.lower() != ".html":
            continue

        page_html = target.read_text(encoding="utf-8")
        link_tags = re.findall(r"<link\\b[^>]*>", page_html, flags=re.IGNORECASE)
        canonical_tags = [
            tag for tag in link_tags
            if re.search(r"\\brel=[\"']canonical[\"']", tag, flags=re.IGNORECASE)
        ]
        if len(canonical_tags) != 1:
            fail(f"sitemap page must have exactly one canonical link: {path}")
        canonical_href_match = re.search(
            r"\\bhref=[\"']([^\"']+)[\"']",
            canonical_tags[0],
            flags=re.IGNORECASE,
        )
        expected_page_url = f"https://{DOMAIN}{path}"
        if not canonical_href_match or canonical_href_match.group(1) != expected_page_url:
            found = canonical_href_match.group(1) if canonical_href_match else "(missing href)"
            fail(f"sitemap page canonical must be {expected_page_url!r}, found {found!r}")

        meta_tags = re.findall(r"<meta\\b[^>]*>", page_html, flags=re.IGNORECASE)
        description_tags = [
            tag for tag in meta_tags
            if re.search(r"\\bname=[\"']description[\"']", tag, flags=re.IGNORECASE)
        ]
        if len(description_tags) != 1:
            fail(f"sitemap page must have exactly one meta description: {path}")
        description_match = re.search(
            r"\\bcontent=[\"']([^\"']*)[\"']",
            description_tags[0],
            flags=re.IGNORECASE,
        )
        if not description_match or not description_match.group(1).strip():
            fail(f"sitemap page has an empty meta description: {path}")

        title_tags = re.findall(
            r"<title\\b[^>]*>([\\s\\S]*?)</title>",
            page_html,
            flags=re.IGNORECASE,
        )
        if len(title_tags) != 1 or not re.sub(r"<[^>]+>", "", title_tags[0]).strip():
            fail(f"sitemap page must have exactly one non-empty title: {path}")

        # Do not let an unfinished legal template become an indexable sitemap page.
        if path in {"/privacy.html", "/terms.html"}:
            placeholder_patterns = (
                r"starter template",
                r"add the date",
                r"customize this section",
                r"describe accurately",
                r"list any analytics",
            )
            if any(re.search(pattern, page_html, flags=re.IGNORECASE) for pattern in placeholder_patterns):
                fail(f"legal page still contains unfinished template text: {path}")
            if re.search(r'href=["\\']index\\.html(?:[?#][^"\\']*)?["\\']', page_html, flags=re.IGNORECASE):
                fail(f"legal page must link to the canonical site root instead of index.html: {path}")

        # Internal links from preferred sitemap pages should not direct visitors
        # back to older article variants that canonicalize to a different URL.
        for href in re.findall(r'\\bhref=["\\']([^"\\']+)["\\']', page_html, flags=re.IGNORECASE):
            parsed_href = urlparse(href)
            if parsed_href.netloc.lower() not in ("", DOMAIN):
                continue
            linked_path = parsed_href.path.lstrip("/")
            if linked_path in manifest_paths and linked_path not in canonical_paths:
                fail(
                    f"sitemap page links to a non-canonical legacy article: "
                    f"{path} -> /{linked_path}"
                )

    expected_canonical_urls = {"/" + path for path in canonical_paths}
    listed_article_urls = {
        path for path in sitemap_paths
        if path.startswith("/posts/") and path != "/posts/"
    }
    missing_canonical = sorted(expected_canonical_urls - listed_article_urls)
    extra_noncanonical = sorted(listed_article_urls - expected_canonical_urls)
    if missing_canonical:
        fail("canonical articles are missing from sitemap.xml: "
             + ", ".join(missing_canonical[:10]))
    if extra_noncanonical:
        fail("non-canonical article versions remain in sitemap.xml: "
             + ", ".join(extra_noncanonical[:10]))

    hub_html = (ROOT / "posts" / "index.html").read_text(encoding="utf-8")
    hub_article_paths = set(re.findall(
        r'href="(/posts/[^"]+\.html)"',
        hub_html,
    ))
    expected_hub_paths = {"/" + path for path in canonical_paths}
    if hub_article_paths != expected_hub_paths:
        stale_hub_paths = sorted(hub_article_paths - expected_hub_paths)
        missing_hub_paths = sorted(expected_hub_paths - hub_article_paths)
        fail("learning hub article links must match the canonical topic set; "
             f"stale={stale_hub_paths[:5]}, missing={missing_hub_paths[:5]}")

    required_sitemap_paths = {
        "/",
        "/posts/",
        "/privacy.html",
        "/terms.html",
        "/services/business-security-awareness.html",
        "/services/crypto-transactions.html",
        "/services/wallet-security.html",
        "/services/scam-awareness.html",
        "/services/security-training.html",
        "/workshop-overview.html",
        "/small-business-cybersecurity-guide.html",
    }
    missing_required = sorted(required_sitemap_paths - sitemap_paths)
    if missing_required:
        fail("required public pages are missing from sitemap.xml: "
             + ", ".join(missing_required))

    print(
        "PASS: site integrity checks passed "
        f"({len(manifest_paths)} manifest articles, "
        f"{len(sitemap_paths)} sitemap URLs)."
    )


if __name__ == "__main__":
    main()
