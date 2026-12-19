# Troubleshooting

**"OpenCV is not installed"**
Run `python3 -m pip install opencv-python`. On a server without a screen,
`opencv-python-headless` also works.

**Camera could not be opened**
- macOS: System Settings > Privacy & Security > Camera, allow the terminal app
  (Terminal, iTerm, VS Code...). Restart that app after allowing.
- Another app (video call, browser) may be using the camera. Close it.
- Try other numbers: `scripts/check_setup.py --scan 4`, then use `--camera N`.

**The picture is sideways or upside down**
Pass `--rotate 90`, `180`, or `270` to `watch.py`.

**Too many movements (curtains, TV, light changes)**
- Raise `--threshold` (for example 0.01 or 0.02).
- Raise `--confirm` to 3 or 4 so brief flickers are ignored.
- Point the camera away from windows and screens.

**Movements are missed**
- Lower `--threshold` (for example 0.003).
- Make sure the room is lit; `dark: true` in the result means the picture is too dark.

**No voice**
- macOS and Windows have voices built in. For Japanese on macOS, add the "Kyoko" voice in
  System Settings > Accessibility > Spoken Content > System Voice > Manage Voices.
- Linux: `sudo apt install espeak-ng`.
- `scripts/speak.py --list` shows which engine is used.

**Notification did not arrive**
- Check the topic is exactly the same in the app and in the agent's settings.
- Check the phone allows notifications from ntfy.
- `notify.py` prints the error ntfy returned.

**Each watch call ends with a time limit error**
Your agent's shell tool has a shorter limit than 540 seconds. Lower `--timeout`
(for example 100).
