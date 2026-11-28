---
name: new-plugin
description: Start a Parallax community plugin - a new kind of slide element - from the plugin template, build it, and submit it for review when the person is ready.
argument-hint: <name> [what the element should draw]
disable-model-invocation: true
---

# New plugin

The person asked for a plugin: $ARGUMENTS

Follow the parallax-plugins skill, in this order:

1. **Check it should be a plugin.** For one slide in one talk, an HTML embed is quicker (interactive-embeds skill): say so, and go on only if they want a plugin.
2. **Make the repo.** Its name: `parallax-<name>`. Ask before creating it, since it's public under their GitHub account: then `gh repo create <owner>/parallax-<name> --public --template jbirky/parallax-plugin-template --clone`. Without `gh`, ask them to choose **Use this template** on github.com/jbirky/parallax-plugin-template and give you the clone's folder. Wait a minute for the setup workflow's commit, then `git pull`.
3. **Build it.** Hand the folder and what the element should draw to the `plugin-developer` subagent. Where subagents aren't available, follow the parallax-plugins skill yourself.
4. **Show it.** Tell the person what it draws, its settings, and how to try it (`dist/sandbox.html` in a browser).
5. **Publish, when they say so.** `git push`, `git tag v<version>`, `git push --tags`, then `submit_plugin` with the repo and the tag. Tell them it waits for an admin's review, and where to follow it: Plugins › Browse plugins… › Publish in the editor.
