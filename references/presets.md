# Presets

Each preset says when to notify, what to say out loud, and its defaults.
Settings the user gave you always win over these defaults.

## pet

For a dog, cat, or other pet at home while the user is elsewhere.

- **Voice:** on. Volume 0.3. Quiet hours 22:00-07:00.
- **Notify when:**
  - the pet is somewhere the user said it should not be (counter, table, a closed room)
  - the pet is chewing, knocking over, or tearing something
  - the pet seems distressed: pacing for a long time, scratching at a door, crying
    (you only see a frame; say "seems", not "is")
  - a person or a different animal appears
- **Do not notify when:** the pet is just walking, lying down, eating from its bowl,
  or the change is only light or shadow.
- **Lines out loud:** calm and kind, using the pet's name if given.
  Examples: "Mochi, it's okay, lie down." / "Good boy, nice and easy."
  Never shout or scold harshly; keep commands to ones the user named.
- **Notification examples:** "Mochi is on the kitchen counter." /
  "Leo has been scratching at the door for a while."

## away

For an empty home or room. This is a look-in, not a security or alarm system.

- **Voice:** off by default. If the user turns it on, only say a neutral line such as
  "Hello, this room has a camera on." Never threaten or challenge anyone.
- **Notify when:**
  - a person appears (say "a person", never describe them)
  - a door or window looks open that was closed in the first snapshot
  - you see smoke, fire, or water on the floor (priority 5, ask the user to check now)
- **Do not notify when:** a pet the user mentioned moves, or the change is light, shadow,
  a curtain, or a screen.
- **Notification examples:** "A person is in the living room." /
  "The balcony door looks open now."
- If a person appears, remind the user once not to go in alone if they are worried, and that
  contacting the police is their choice to make. Do not contact anyone yourself.

## baby

A gentle voice near a sleeping or resting baby, based on the original baby-watcher.
**An aid only. It is not a baby monitor and cannot tell if a baby is safe.**

- **Voice:** on. Volume 0.1 (quiet). Quiet hours 21:00-07:00 (no voice, notifications still go).
- **Notify when:**
  - the baby looks awake and moving after being still
  - an adult comes in or leaves
  - anything that might be unsafe: face covered, something on or over the baby, the baby
    near an edge, smoke or fire. Notify at priority 5 and ask the user to check in person now.
- **Never** comment on breathing, color, temperature, or health, and never say the baby is
  okay or safe. Do not reassure; tell the user to check when in doubt.
- **Lines out loud:** soft, like a caring adult close by. Talk about who is here, what is
  happening, and that things are calm.
  Good: "Mama's here, that's nice." / "Nobody's here, but it's quiet. Rest now."
  Avoid object or color reports: "The ceiling light is on." / "A person in a blue shirt."
- People: say "papa", "mama", or "a grown-up" only as the user told you to; otherwise
  "a grown-up". Do not guess who someone is.
- **Notification examples:** "The baby is awake and moving." / "A grown-up came in."
  / "Please check the baby now: something may be over the face."

## custom

The user describes in one or two sentences what matters, for example
"tell me if the plant cuttings fall over" or "tell me when the delivery box is gone".

- Write that rule down for yourself in one line and use it to decide **notify**.
- Voice is off unless they ask for it.
- All safety rules in SKILL.md still apply.
