#!/usr/bin/env python3
"""
room-watch / notify.py
Send one short text notification to a phone through ntfy (https://ntfy.sh).

This script sends ONLY the text given on the command line. It reads no files,
no pictures and no environment variables.

Usage:
  python3 notify.py --topic my-long-random-topic "The cat is on the kitchen table"
  python3 notify.py --topic my-long-random-topic --title "room-watch" --priority 4 "..."

Output: {"sent": true, "status": 200} or {"sent": false, "error": "..."}
Requires: Python 3.9+ (standard library only).
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request

TOPIC_RE = re.compile(r"^[A-Za-z0-9_-]{12,64}$")
MAX_MESSAGE = 300
MAX_TITLE = 60


def out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def main():
    p = argparse.ArgumentParser(description="Send a text notification through ntfy.")
    p.add_argument("message", help="the text to send (max 300 characters)")
    p.add_argument("--topic", required=True,
                   help="ntfy topic: 12-64 letters, digits, - or _. Anyone who knows it can read it.")
    p.add_argument("--title", default="room-watch")
    p.add_argument("--priority", type=int, default=3, choices=[1, 2, 3, 4, 5],
                   help="1 = min, 3 = default, 5 = urgent")
    p.add_argument("--tag", action="append", default=[],
                   help="ntfy tag or emoji short code, e.g. --tag dog (can repeat)")
    p.add_argument("--server", default="https://ntfy.sh",
                   help="ntfy server (must be https). Default https://ntfy.sh")
    a = p.parse_args()

    if not TOPIC_RE.match(a.topic):
        out({"sent": False, "error": "The topic must be 12-64 letters, digits, - or _. "
             "Use a long random one, because anyone who knows it can read the messages."}, 1)
    if not a.server.startswith("https://"):
        out({"sent": False, "error": "The server address must start with https://"}, 1)
    message = a.message.strip()
    if not message:
        out({"sent": False, "error": "The message is empty."}, 1)

    body = {
        "topic": a.topic,
        "message": message[:MAX_MESSAGE],
        "title": a.title.strip()[:MAX_TITLE] or "room-watch",
        "priority": a.priority,
    }
    tags = [t for t in (x.strip() for x in a.tag) if re.match(r"^[A-Za-z0-9_+-]{1,32}$", t)]
    if tags:
        body["tags"] = tags[:5]

    req = urllib.request.Request(
        a.server.rstrip("/") + "/",
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            out({"sent": True, "status": res.status})
    except urllib.error.HTTPError as e:
        out({"sent": False, "error": f"ntfy answered {e.code}"}, 1)
    except (urllib.error.URLError, TimeoutError) as e:
        out({"sent": False, "error": f"Could not reach ntfy: {getattr(e, 'reason', e)}"}, 1)


if __name__ == "__main__":
    main()
