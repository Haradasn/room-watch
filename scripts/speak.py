#!/usr/bin/env python3
"""
room-watch / speak.py
Say one short sentence out loud with the computer's own text-to-speech.

  macOS   : say            (built in)
  Windows : System.Speech  (built in, through PowerShell)
  Linux   : espeak-ng or spd-say (install one of them)

This script uses no network. The text goes to the speech engine through
standard input or as a plain argument; no shell is involved.

Usage:
  python3 speak.py --lang ja --volume 0.3 "いい子だね、ゆっくりしてね"
  python3 speak.py --list            # show which engine would be used

Output: {"spoken": true, "engine": "say"} or {"spoken": false, "error": "..."}
Requires: Python 3.9+ (standard library only).
"""

import argparse
import json
import platform
import shutil
import subprocess
import sys

MAX_TEXT = 120
MAC_VOICES = {"ja": ["Kyoko", "O-ren", "Otoya"], "en": ["Samantha", "Alex"]}


def out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def mac_voice(lang):
    try:
        listing = subprocess.run(["say", "-v", "?"], capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return None
    names = {line.split("  ")[0].strip() for line in listing.splitlines() if line.strip()}
    for name in MAC_VOICES.get(lang, []):
        if name in names:
            return name
    return None


def engine():
    system = platform.system()
    if system == "Darwin" and shutil.which("say"):
        return "say"
    if system == "Windows" and shutil.which("powershell"):
        return "powershell"
    for name in ("espeak-ng", "spd-say"):
        if shutil.which(name):
            return name
    return None


def speak(eng, text, lang, volume, rate):
    if eng == "say":
        cmd = ["say"]
        voice = mac_voice(lang)
        if voice:
            cmd += ["-v", voice]
        if rate:
            cmd += ["-r", str(rate)]
        # [[volm x]] is say's own volume command (0.0-1.0); text is read from stdin.
        run(cmd, f"[[volm {volume:.2f}]] {text}")
    elif eng == "powershell":
        script = (
            "Add-Type -AssemblyName System.Speech;"
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer;"
            f"$s.Volume = {int(volume * 100)};"
            "$t = [Console]::In.ReadToEnd();"
            "$s.Speak($t)"
        )
        run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], text)
    elif eng == "espeak-ng":
        cmd = ["espeak-ng", "--stdin", "-v", lang, "-a", str(int(volume * 200))]
        if rate:
            cmd += ["-s", str(rate)]
        run(cmd, text)
    elif eng == "spd-say":
        cmd = ["spd-say", "-w", "-l", lang, "-i", str(int(volume * 200) - 100), "--", text]
        run(cmd, None)


def run(cmd, stdin_text):
    res = subprocess.run(
        cmd,
        input=stdin_text.encode("utf-8") if stdin_text is not None else None,
        capture_output=True,
        timeout=60,
    )
    if res.returncode != 0:
        err = res.stderr.decode("utf-8", "replace").strip()[:200]
        out({"spoken": False, "engine": cmd[0], "error": err or f"exit code {res.returncode}"}, 1)


def main():
    p = argparse.ArgumentParser(description="Say a short sentence with the computer's voice.")
    p.add_argument("text", nargs="?", help=f"what to say (max {MAX_TEXT} characters)")
    p.add_argument("--lang", default="en", help="language code, e.g. en or ja (default en)")
    p.add_argument("--volume", type=float, default=0.3, help="0.0-1.0 (default 0.3)")
    p.add_argument("--rate", type=int, default=0, help="words per minute; 0 keeps the default")
    p.add_argument("--list", action="store_true", help="only report which engine would be used")
    a = p.parse_args()

    eng = engine()
    if a.list:
        out({"engine": eng, "system": platform.system()})
    if eng is None:
        out({"spoken": False, "error": "No speech engine found. On Linux install espeak-ng "
             "(sudo apt install espeak-ng)."}, 1)
    text = (a.text or "").strip()[:MAX_TEXT]
    if not text:
        out({"spoken": False, "error": "Nothing to say."}, 1)
    volume = min(max(a.volume, 0.0), 1.0)
    speak(eng, text, a.lang.split("-")[0].lower(), volume, a.rate)
    out({"spoken": True, "engine": eng})


if __name__ == "__main__":
    main()
