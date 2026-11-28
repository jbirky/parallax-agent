---
name: connect
description: Check that Claude is connected to the person's Parallax account, and say how to sign in or fix the connection if not. Run it after installing the plugin or when Parallax tools fail.
disable-model-invocation: true
---

# Connect to Parallax

Check the connection, then tell the person in two or three lines what you found.

1. Call `list_decks` with `limit` 5.
   - If it lists presentations, or says there are none yet, the connection works. Say how many presentations it sees, and that they can now ask for a talk, for example `/parallax:new-talk an introduction to RC filters, 15 minutes`.
2. If the Parallax tools are missing, or the call fails, work out why:
   - **Not signed in yet** (the tools are missing, or the call asks them to sign in): in Claude Code, the person runs `/mcp`, picks the Parallax server (`plugin:parallax:parallax`), chooses **Authenticate**, signs in to Parallax in the browser window that opens and allows access. In claude.ai or Cowork, they open Customize › Plugins › Parallax › **Connectors** and select **Connect**. They need a Parallax account, which they can make at https://parallax-presentations.com.
   - **"was turned off in Parallax"**: they turned this app off in Parallax, under their avatar on the dashboard › **AI access** › **Connected apps**. **Allow again** there turns it back on.
   - **The sign-in keeps failing**: they clear it and sign in again, from `/mcp` in Claude Code or from the plugin's Connectors tab.
   - **"Too many requests"**: wait a minute.
3. Never ask the person to paste a password or token into the chat.
