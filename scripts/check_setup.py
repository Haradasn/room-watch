#!/usr/bin/env python3
"""
room-watch / check_setup.py
Check, before watching, that everything room-watch needs is in place:
Python version, OpenCV, a working camera, and a speech engine.

This script uses no network and saves nothing.

Usage:
  python3 check_setup.py                 # check camera 0
  python3 check_setup.py --camera 1
  python3 check_setup.py --scan 4        # try cameras 0-3 and list the ones that work

Output: one JSON object, e.g.
  {"ok": true, "python": "3.12.1", "opencv": "4.10.0",
   "camera": {"index": 0, "ok": true, "width": 1280, "height": 720, "brightness": 104},
   "speech": "say", "problems": []}
Requires: Python 3.9+. OpenCV is checked, not required to run this script.
"""

import argparse
import json
import platform
import shutil
import sys
import time


def speech_engine():
    system = platform.system()
    if system == "Darwin" and shutil.which("say"):
        return "say"
    if system == "Windows" and shutil.which("powershell"):
        return "powershell"
    for name in ("espeak-ng", "spd-say"):
        if shutil.which(name):
            return name
    return None


def try_camera(cv2, index):
    cap = cv2.VideoCapture(index)
    try:
        if not cap.isOpened():
            return {"index": index, "ok": False}
        frame = None
        end = time.time() + 2.0
        while time.time() < end:  # let exposure settle
            ok, f = cap.read()
            if ok and f is not None:
                frame = f
            time.sleep(0.05)
        if frame is None:
            return {"index": index, "ok": False}
        h, w = frame.shape[:2]
        level = int(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).mean())
        return {"index": index, "ok": True, "width": w, "height": h, "brightness": level}
    finally:
        cap.release()


def main():
    p = argparse.ArgumentParser(description="Check room-watch requirements.")
    p.add_argument("--camera", type=int, default=0)
    p.add_argument("--scan", type=int, default=0, help="try cameras 0..N-1 instead of one")
    a = p.parse_args()

    problems = []
    result = {"python": platform.python_version(), "system": platform.system()}
    if sys.version_info < (3, 9):
        problems.append("Python 3.9 or newer is needed.")

    try:
        import cv2  # noqa: PLC0415

        result["opencv"] = cv2.__version__
    except ImportError:
        cv2 = None
        result["opencv"] = None
        problems.append("OpenCV is missing. Install it with: python3 -m pip install opencv-python")

    if cv2 is not None:
        if a.scan > 0:
            cams = [try_camera(cv2, i) for i in range(min(a.scan, 10))]
            result["cameras"] = cams
            if not any(c["ok"] for c in cams):
                problems.append("No working camera was found.")
        else:
            cam = try_camera(cv2, a.camera)
            result["camera"] = cam
            if not cam["ok"]:
                hint = ""
                if platform.system() == "Darwin":
                    hint = (" On a Mac, allow camera access for your terminal app in "
                            "System Settings > Privacy & Security > Camera.")
                problems.append(f"Camera {a.camera} could not be opened.{hint}")
            elif cam["brightness"] < 18:
                problems.append("The picture is very dark. Motion and scene reading will be poor.")

    result["speech"] = speech_engine()
    if result["speech"] is None:
        result["speech_note"] = "No speech engine found; voice is optional (Linux: install espeak-ng)."

    result["problems"] = problems
    result["ok"] = not problems
    print(json.dumps(result, ensure_ascii=False))
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
