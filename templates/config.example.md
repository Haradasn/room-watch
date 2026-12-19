# room-watch settings

Tell your agent any of these when you start. Anything you leave out uses the default.

| Setting | Default | Meaning |
| --- | --- | --- |
| preset | pet | pet / away / baby / custom (see references/presets.md) |
| duration | 60 min | how long to watch this time (max 8 hours) |
| camera | 0 | camera number (`check_setup.py --scan 4` lists them) |
| rotate | 0 | 0 / 90 / 180 / 270 if the camera is mounted turned |
| threshold | 0.005 | share of the picture that must change to count as motion |
| confirm | 2 | motion must show in this many frames in a row |
| min_interval | 60 s | shortest gap between two looks at a frame |
| notify | on if a topic is given | send phone notifications |
| ntfy_topic | none | your long random topic (see references/setup-ntfy.md) |
| min_notify_interval | 120 s | shortest gap between two notifications |
| voice | by preset | say a short line out loud |
| volume | by preset | 0.0-1.0 |
| quiet_hours | by preset | no voice in these hours; notifications still go |
| language | your language | language for spoken lines and notifications |
| names | none | names of pets or people the agent may use |
| custom_rule | none | for the custom preset: what should trigger a notification |

Example message to your agent:

> Use room-watch with the pet preset for 2 hours. My dog is Mochi and she shouldn't
> get on the sofa. ntfy topic: roomwatch-7f3k9q2xw8m4. Speak in Japanese, volume 0.2.
