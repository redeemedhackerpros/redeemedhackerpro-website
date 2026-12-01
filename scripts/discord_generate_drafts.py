#!/usr/bin/env python3
"""Generate a daily batch of reviewed-before-publication Discord content drafts."""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def endpoint(base: str) -> str:
    base = base.rstrip("/")
    return base if base.endswith("/chat/completions") else base + "/chat/completions"


def main() -> int:
    api_key = os.environ.get("AI_API_KEY", "").strip()
    if not api_key:
        print("AI_API_KEY is missing. Add it under repository Settings > Secrets and variables > Actions.")
        return 2

    base_url = (os.environ.get("AI_BASE_URL") or "https://api.openai.com/v1").strip()
    model = (os.environ.get("AI_MODEL") or "gpt-4o-mini").strip()
    prompt = (
        "Create exactly 100 distinct, useful short-form Discord educational posts for "
        "Redeemed Hacker Pro, an online cybersecurity and digital-safety education agency. "
        "Focus on phishing, account security, cryptocurrency scam prevention, evidence "
        "preservation, safe browsing, small-business security, privacy and responsible "
        "incident reporting. Each post must stand alone, be practical, factual, calm, "
        "non-alarmist, and 450-1200 characters including a brief useful call to action "
        "or https://redeemedhackerpro.com/ when appropriate. Vary topics and structure; "
        "do not create near-duplicates, generic filler, fabricated statistics, invented "
        "case studies, guarantees, or claims that funds can be recovered. Never request "
        "passwords, one-time codes, private keys, seed phrases, remote access, or payment. "
        "No mass mentions, @everyone, @here, unsolicited DMs, or calls to spam other servers. "
        "Do not imply endorsement by Discord. Return ONLY valid JSON with this exact shape: "
        '{"posts":[{"title":"short title","category":"category","content":"Discord-ready post"}]}. '
        "There must be exactly 100 posts. Use 8-12 varied category labels."
    )
    body = {
        "model": model,
        "temperature": 0.75,
        "max_tokens": 16000,
        "messages": [
            {"role": "system", "content": "You are a careful cybersecurity awareness editor. Output valid JSON only."},
            {"role": "user", "content": prompt},
        ],
        "response_format": {"type": "json_object"},
    }
    request = urllib.request.Request(
        endpoint(base_url),
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read(1200).decode("utf-8", "replace")
        print(f"AI provider returned HTTP {exc.code}: {detail}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Could not complete AI request: {exc}", file=sys.stderr)
        return 1

    try:
        content = payload["choices"][0]["message"]["content"]
        data = json.loads(content)
        posts = data["posts"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        print(f"AI response did not match the required JSON schema: {exc}", file=sys.stderr)
        return 1

    if not isinstance(posts, list) or len(posts) != 100:
        print(f"Expected exactly 100 posts; received {len(posts) if isinstance(posts, list) else 'invalid data'}.", file=sys.stderr)
        return 1

    seen: set[str] = set()
    clean: list[dict[str, str]] = []
    for index, post in enumerate(posts, 1):
        if not isinstance(post, dict):
            print(f"Post {index} is not an object.", file=sys.stderr)
            return 1
        title = str(post.get("title", "")).strip()
        category = str(post.get("category", "")).strip()
        text = str(post.get("content", "")).strip()
        if not title or not category or not text or len(text) > 1800:
            print(f"Post {index} has missing fields or exceeds the 1800-character safety limit.", file=sys.stderr)
            return 1
        normalized = re.sub(r"[^a-z0-9]+", " ", (title + " " + text).lower()).strip()
        if normalized in seen:
            print(f"Duplicate post detected at item {index}.", file=sys.stderr)
            return 1
        seen.add(normalized)
        clean.append({"title": title, "category": category, "content": text})

    today = datetime.now(timezone.utc).date().isoformat()
    output_dir = Path("content/discord-drafts")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{today}.json"
    document = {
        "brand": "Redeemed Hacker Pro",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "date_utc": today,
        "count": len(clean),
        "status": "DRAFTS_REQUIRE_HUMAN_REVIEW",
        "posts": clean,
        "notice": "Drafts only. Nothing is automatically sent to Discord.",
    }
    output_path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Validated {len(clean)} unique drafts and wrote {output_path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
