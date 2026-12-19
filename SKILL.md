---
name: room-watch
description: Watch a room through a webcam while the user is away from it. Only when something moves, look at one frame, decide whether it matters, say a short line out loud, and send a phone notification through ntfy. Presets for pets, an empty home, and a sleeping baby (as an aid only). Use when the user asks to keep an eye on a pet, a room, or a baby with their camera for a while.
summary: Motion-triggered room watching with a webcam. Your agent looks at one frame only when something moves, then speaks a gentle line and/or pings your phone. No API key, no cloud video.
version: 0.1.0
tags: [camera, monitoring, pets, notifications, home]
keywords: [webcam, motion detection, pet camera, ntfy, text to speech, home watch]
use_cases:
  - Check on a dog or cat while you work in another room
  - Get a phone ping when someone moves in an empty room
  - Hear a gentle voice line near a napping baby (aid only, not a baby monitor)
---

# room-watch

Watch a room with the user's webcam for a set time. The scripts detect motion on
the computer itself. **You (the agent) look at a frame only when something moves**,
decide whether it is worth telling the user, and then speak a short line and/or
send a phone notification.

This is an aid, not a safety system. Read "Safety rules" before starting and
keep to them for the whole session.

## What you need

- Python 3.9+ and OpenCV: `python3 -m pip install opencv-python`
- A webcam the terminal is allowed to use
- An agent that can view a local image file (for example Claude Code's file reader)
- Optional: the free **ntfy** phone app for notifications (see `references/setup-ntfy.md`)
- Optional: a speech engine for voice (built in on macOS and Windows; `espeak-ng` on Linux)

## Scripts

All scripts print one JSON object and never need an API key. Put `--` before free text you pass to `speak.py` or `notify.py`, so text that starts with `-` is not read as an option.

| Script | What it does | Network |
| --- | --- | --- |
| `scripts/check_setup.py` | Checks Python, OpenCV, the camera and the speech engine | none |
| `scripts/watch.py` | Waits for motion, saves one frame to a private temp file, prints its path | none |
| `scripts/speak.py` | Says one short sentence with the computer's voice | none |
| `scripts/notify.py` | Sends one text line to the user's ntfy topic | sends text only |

Pictures never leave the computer through these scripts. `notify.py` sends text only.

## Start of a session

1. Run `scripts/check_setup.py`. If `ok` is false, show the `problems` in plain words
   and help fix them (`--scan 4` lists working cameras).
2. Ask the user, in one short message, for anything they have not already said:
   - **Preset:** `pet`, `away` (empty home), `baby`, or `custom` (they describe what matters).
     Read `references/presets.md` and follow the chosen one.
   - **How long:** default 60 minutes, at most 8 hours.
   - **Notifications:** their ntfy topic, or none. Never invent or reuse a topic for them.
   - **Voice:** on or off (preset default), and the language to speak.
   - **Names** of pets or people to use in lines (optional).
   Defaults for everything else are in `templates/config.example.md`.
3. Ask the user to confirm that anyone who may appear on camera knows it is on.
   Do not start until they confirm.
4. Run `scripts/watch.py --snapshot` (add `--camera N --rotate D` if set), view the frame,
   tell the user in one line what the camera covers, then delete it with
   `scripts/watch.py --delete <frame>`. If `dark` is true, say the room is too dark to read well.
5. If notifications are on, send one test: `scripts/notify.py --topic <topic> -- "room-watch started"`
   and ask the user to confirm it arrived.

## The watch loop

Repeat until the session time is up or the user says stop:

1. Run `scripts/watch.py --timeout <seconds>` with the camera settings. Keep each call
   under your shell tool's time limit (default 540 s; lower it if your limit is shorter).
   After a look, pass `--cooldown <min_interval>` (default 60 s) so motion right after
   is ignored.
2. If the result is `timeout`, start the next call. Say nothing to the user.
3. If the result is `motion`:
   - View the image at `frame`, then delete it at once with `scripts/watch.py --delete <frame>`.
   - Decide with the preset's rules: **notify** (yes/no), a **line** to say (or none),
     and a short **notification text**.
   - Check the local time with your shell (for example `date`) when quiet hours matter.
   - If voice is on and it is not quiet hours, run `scripts/speak.py --lang <lang> --volume <v> -- "<line>"`.
   - If notify is yes and at least `min_notify_interval` (default 120 s) has passed since the
     last notification, run `scripts/notify.py --topic <topic> --priority <p> -- "<text>"` (3 normally, 5 for "check now").
   - Keep a one-line note for yourself of what you saw, so you do not repeat the same
     notification for the same scene.
4. If a script returns `error`, stop the loop and tell the user what went wrong in plain words.

At the end, tell the user in two or three lines what happened (for example
"3 movements, 1 notification: the dog was on the sofa at 14:20"). Delete any frame
you have not deleted yet.

## How to word lines and notifications

- Short and natural: one sentence, under about 30 characters in Japanese or 12 words in English.
- Talk like a calm person in the room, not like an image report. Do not list colors, lights
  or objects. Say who came, what they are doing, how the room feels.
- Vary the wording; do not repeat a stock phrase.
- Notification text says what happened and, if it matters, what the user may want to do:
  "Mochi is up on the kitchen counter." Not "Motion detected (ratio 0.03)."
- When unsure, do not notify. When it might matter for safety, notify plainly and ask the
  user to check in person (see below).

## Safety rules

- **Not a safety device.** Never tell the user that a baby, person, or pet is safe, fine,
  breathing, or healthy. You cannot know that from one frame.
- If a frame might show danger (a person or animal in distress, smoke or fire, someone
  falling, a baby's face covered), send a plain notification at priority 5 asking the user to
  check in person now. Do not diagnose, and do not try to call anyone yourself.
- **People.** Do not identify, name, or describe strangers' faces or bodies. Say "a person".
  Only use a name the user gave you, and only when it is clearly that person.
- **Privacy.** Delete every frame right after viewing it. Never send, upload, or keep
  pictures, and never put descriptions of people in files or memory.
- **Consent.** Only watch a space the user is entitled to watch, after they confirm that
  people who may appear know about the camera. Do not use this to watch anyone secretly.
- **Placement.** Advise that the camera stays out of a crib or bed and out of reach of
  children and pets, with cables secured.
- **Limits.** Stop when the session time is up. Do not extend it without the user asking.

## Settings at a glance

See `templates/config.example.md` for every setting and its default.
See `references/troubleshooting.md` if the camera does not open, the picture is dark,
or motion triggers too often.
