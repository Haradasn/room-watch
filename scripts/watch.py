#!/usr/bin/env python3
"""
room-watch / watch.py
Wait for motion in front of a camera, then save ONE frame to a private temp file
and print a JSON line that tells the agent where it is.

This script never uses the network. It only reads the camera and writes one JPEG.

Modes:
  --snapshot            Save one frame right away (to check where the camera points).
  (default)             Wait until motion is seen or --timeout passes.
  --delete PATH         Delete a frame this script saved earlier.

Output (always one JSON object on stdout):
  {"event": "motion", "frame": "/tmp/roomwatch-....jpg", "ratio": 0.031,
   "where": "center-left", "dark": false, "waited_s": 42.1}
  {"event": "timeout", "waited_s": 540.0}
  {"event": "snapshot", "frame": "...", "dark": false}
  {"event": "deleted", "frame": "..."}
  {"event": "error", "error": "..."}

Requires: Python 3.9+, opencv-python (pip install opencv-python).
"""

import argparse
import json
import os
import sys
import tempfile
import time

PREFIX = "roomwatch-"
MAX_TIMEOUT = 3600  # one call never waits longer than an hour
DARK_LEVEL = 18  # mean brightness (0-255) below which the picture is "too dark"


def out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def load_cv2():
    try:
        import cv2  # noqa: PLC0415

        return cv2
    except ImportError:
        out(
            {
                "event": "error",
                "error": "OpenCV is not installed. Install it with: python3 -m pip install opencv-python",
            },
            1,
        )


def open_camera(cv2, index):
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        out(
            {
                "event": "error",
                "error": f"Camera {index} could not be opened. Check the camera number and "
                "that the terminal app has camera permission.",
            },
            1,
        )
    return cap


def rotate(cv2, frame, degrees):
    codes = {
        90: cv2.ROTATE_90_CLOCKWISE,
        180: cv2.ROTATE_180,
        270: cv2.ROTATE_90_COUNTERCLOCKWISE,
    }
    return cv2.rotate(frame, codes[degrees]) if degrees in codes else frame


def read(cv2, cap, degrees):
    ok, frame = cap.read()
    if not ok or frame is None:
        return None
    return rotate(cv2, frame, degrees)


def to_gray(cv2, frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # Work on a small copy: faster and less sensitive to sensor noise.
    h, w = gray.shape[:2]
    if w > 320:
        gray = cv2.resize(gray, (320, int(h * 320 / w)))
    return cv2.GaussianBlur(gray, (21, 21), 0)


def motion(cv2, prev, gray, pixel_delta):
    """Return (share of the picture that changed, (cx, cy) of the change in 0..1)."""
    diff = cv2.absdiff(prev, gray)
    _, mask = cv2.threshold(diff, pixel_delta, 255, cv2.THRESH_BINARY)
    ratio = cv2.countNonZero(mask) / mask.size
    ys, xs = mask.nonzero()
    if len(xs) == 0:
        return ratio, (0.5, 0.5)
    h, w = mask.shape
    return ratio, (float(xs.mean()) / w, float(ys.mean()) / h)


def where(cx, cy):
    col = "left" if cx < 0.33 else "right" if cx > 0.67 else "center"
    row = "top" if cy < 0.33 else "bottom" if cy > 0.67 else "middle"
    return f"{row}-{col}"


def save_frame(cv2, frame, width):
    h, w = frame.shape[:2]
    if w > width:
        frame = cv2.resize(frame, (width, int(h * width / w)))
    ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
    if not ok:
        out({"event": "error", "error": "Could not encode the frame."}, 1)
    fd, path = tempfile.mkstemp(prefix=PREFIX, suffix=".jpg")  # created with owner-only access
    with os.fdopen(fd, "wb") as f:
        f.write(buf.tobytes())
    return path


def is_dark(cv2, frame):
    return float(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).mean()) < DARK_LEVEL


def delete(path):
    real = os.path.realpath(path)
    name = os.path.basename(real)
    tmp = os.path.realpath(tempfile.gettempdir())
    if not (name.startswith(PREFIX) and name.endswith(".jpg") and os.path.dirname(real) == tmp):
        out({"event": "error", "error": "Only frames saved by watch.py can be deleted."}, 1)
    try:
        os.remove(real)
    except FileNotFoundError:
        pass
    out({"event": "deleted", "frame": real})


def main():
    p = argparse.ArgumentParser(description="Wait for motion and save one frame.")
    p.add_argument("--camera", type=int, default=0, help="camera number (default 0)")
    p.add_argument("--rotate", type=int, default=0, choices=[0, 90, 180, 270])
    p.add_argument("--threshold", type=float, default=0.005,
                   help="share of the picture that must change to count as motion (default 0.005)")
    p.add_argument("--pixel-delta", type=int, default=25,
                   help="brightness change (0-255) for one pixel to count as changed")
    p.add_argument("--confirm", type=int, default=2,
                   help="motion must show in this many frames in a row (default 2)")
    p.add_argument("--timeout", type=float, default=540,
                   help=f"seconds to wait before giving up (default 540, max {MAX_TIMEOUT})")
    p.add_argument("--cooldown", type=float, default=0,
                   help="ignore motion for this many seconds at the start")
    p.add_argument("--warmup", type=float, default=2.0,
                   help="seconds to let the camera adjust its exposure first")
    p.add_argument("--settle", type=float, default=0.4,
                   help="seconds to wait after motion before taking the frame")
    p.add_argument("--width", type=int, default=640, help="width of the saved frame in pixels")
    p.add_argument("--snapshot", action="store_true", help="save one frame now and exit")
    p.add_argument("--delete", metavar="PATH", help="delete a frame saved earlier and exit")
    a = p.parse_args()

    if a.delete:
        delete(a.delete)

    cv2 = load_cv2()
    timeout = max(1.0, min(a.timeout, MAX_TIMEOUT))
    cap = open_camera(cv2, a.camera)
    try:
        start = time.time()
        while time.time() - start < a.warmup:
            read(cv2, cap, a.rotate)
            time.sleep(0.05)

        if a.snapshot:
            frame = read(cv2, cap, a.rotate)
            if frame is None:
                out({"event": "error", "error": "The camera returned no picture."}, 1)
            out({"event": "snapshot", "frame": save_frame(cv2, frame, a.width),
                 "dark": is_dark(cv2, frame)})

        begin = time.time()
        prev = None
        streak = 0
        misses = 0
        while time.time() - begin < timeout:
            frame = read(cv2, cap, a.rotate)
            if frame is None:
                misses += 1
                if misses > 50:
                    out({"event": "error", "error": "The camera stopped returning pictures."}, 1)
                time.sleep(0.2)
                continue
            misses = 0
            gray = to_gray(cv2, frame)
            if prev is None:
                prev = gray
                continue
            ratio, (cx, cy) = motion(cv2, prev, gray, a.pixel_delta)
            prev = gray  # rolling baseline: follows slow light changes
            cooling = time.time() - begin < a.cooldown
            streak = streak + 1 if (ratio >= a.threshold and not cooling) else 0
            if streak >= a.confirm:
                time.sleep(a.settle)
                shot = read(cv2, cap, a.rotate)
                shot = frame if shot is None else shot
                out({
                    "event": "motion",
                    "frame": save_frame(cv2, shot, a.width),
                    "ratio": round(ratio, 4),
                    "where": where(cx, cy),
                    "dark": is_dark(cv2, shot),
                    "waited_s": round(time.time() - begin, 1),
                })
            time.sleep(0.15)
        out({"event": "timeout", "waited_s": round(time.time() - begin, 1)})
    finally:
        cap.release()


if __name__ == "__main__":
    main()
