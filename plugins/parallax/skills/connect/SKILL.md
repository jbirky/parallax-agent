---
name: connect
description: Check that Claude Code is connected to the person's Parallax account, and fix the connection if not. Run it after installing the plugin or when Parallax tools fail.
disable-model-invocation: true
---

# Connect to Parallax

Check the connection, then tell the person in two or three lines what you found.

1. Call `list_decks` with `limit` 5.
   - If it lists presentations, or says there are none yet, the connection works. Say how many presentations it sees, and that they can now ask for a talk, for example `/parallax:new-talk an introduction to RC filters, 15 minutes`.
2. If the Parallax tools are missing, or the call fails, work out why:
   - **No token, or "isn't an AI access token that works"**: the token is missing, expired, revoked or mistyped. The person makes one in Parallax: their avatar on the dashboard › **AI access** › **Make token**. Then they paste it with `/plugin configure parallax@parallax-agent` and run `/mcp` to reconnect.
   - **The site can't be reached**: check the plugin's `server` option in `/plugin configure parallax@parallax-agent`. It is `https://parallax-presentations.com` unless they use another Parallax site.
   - **"can read presentations but not change them"**: the token was made without "Can make and change presentations". They make a new token with it on.
   - **"Too many requests"**: wait a minute.
3. Never ask the person to paste the token into the chat, and never print it.
