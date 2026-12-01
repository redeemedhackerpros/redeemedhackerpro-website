#!/usr/bin/env python3
"""Publish one human-approved message to a Discord channel the bot may access."""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request


def main() -> int:
    token = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    channel_id = os.environ.get("DISCORD_CHANNEL_ID", "").strip()
    message = os.environ.get("DISCORD_MESSAGE", "").strip()
    if not token:
        print("DISCORD_BOT_TOKEN secret is not configured.", file=sys.stderr)
        return 2
    if not re.fullmatch(r"[0-9]{5,25}", channel_id):
        print("Channel ID must be a numeric Discord channel ID.", file=sys.stderr)
        return 2
    if not message or len(message) > 2000:
        print("Message must contain 1-2000 characters.", file=sys.stderr)
        return 2

    body = json.dumps({
        "content": message,
        "allowed_mentions": {"parse": []},
    }).encode("utf-8")
    request = urllib.request.Request(
        f"https://discord.com/api/v10/channels/{channel_id}/messages",
        data=body,
        headers={
            "Authorization": f"Bot {token}",
            "Content-Type": "application/json",
            "User-Agent": "RedeemedHackerPro-CommandCenter/1.0",
        },
        method="POST",
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.loads(response.read().decode("utf-8"))
                print(f"Discord accepted message {result.get('id', '(ID unavailable)')} in the selected channel.")
                return 0
        except urllib.error.HTTPError as exc:
            detail = exc.read(1200).decode("utf-8", "replace")
            if exc.code == 429 and attempt < 3:
                try:
                    wait = min(float(json.loads(detail).get("retry_after", 2)), 30)
                except (ValueError, TypeError, json.JSONDecodeError):
                    wait = 2
                print(f"Discord rate limit received; waiting {wait:.1f}s before retry.")
                time.sleep(wait)
                continue
            print(f"Discord API returned HTTP {exc.code}: {detail}", file=sys.stderr)
            return 1
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            if attempt < 3:
                time.sleep(2 ** attempt)
                continue
            print(f"Discord request failed: {exc}", file=sys.stderr)
            return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
