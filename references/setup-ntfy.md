# Phone notifications with ntfy

ntfy is a free notification app. room-watch sends a short text to a "topic";
the phone app shows everything sent to topics it subscribes to.

1. Install **ntfy** on the phone (App Store or Google Play).
2. Pick a topic name that is long and random, 12-64 letters, digits, `-` or `_`.
   Example shape: `roomwatch-7f3k9q2xw8m4`.
   **Anyone who knows the topic can read its messages**, so do not use a name, a pet's
   name, or a word that is easy to guess.
3. In the app, tap **+** (Subscribe to topic) and enter the same topic name.
4. Tell the agent the topic. It sends a test line ("room-watch started"); check that it arrives.

Notes:
- Only short text is sent. Pictures are never sent.
- Messages pass through the public ntfy.sh server. If you run your own ntfy server,
  give the agent its https address and it will pass `--server`.
- To stop notifications, unsubscribe in the app or tell the agent to turn them off.
