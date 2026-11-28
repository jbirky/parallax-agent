# Parallax for Claude Code

A Claude Code plugin for [Parallax](https://parallax-presentations.com), the presentation editor for science and teaching. It connects Claude Code to your Parallax account and teaches it to build a talk the way a good speaker would: outline first with minutes, one claim per slide, live diagrams and math instead of pictures, speaker notes, and a check of every slide.

You watch the slides appear in the Parallax editor as Claude works, and a version is saved before each session, so you can undo it from History.

## Install

1. In Parallax, make an AI access token: your avatar on the dashboard › **AI access** › **Make token**. Copy it.
2. In Claude Code:

   ```text
   /plugin marketplace add jbirky/parallax-agent
   /plugin install parallax@parallax-agent
   ```

   Paste the token when the plugin asks for it. It is stored in your system's credential store, not in a file.
3. Run `/parallax:connect` to check the connection.

To change the token later: `/plugin configure parallax@parallax-agent`, then `/mcp` to reconnect.

## Use

```text
/parallax:new-talk an introduction to RC filters for second-year students, 15 minutes
```

```text
/parallax:from-paper 2401.01234 12 minutes, for my group meeting
```

Or just ask: "turn my notes in talk.md into a 12-minute conference talk", "add a Feynman diagram for Compton scattering to slide 4", "make my lecture look like a Beamer deck".

| Part | What it does |
|---|---|
| `/parallax:new-talk` | Brief, outline with minutes, then the slides, checked |
| `/parallax:from-paper` | A talk from an arXiv paper or a PDF, with the paper's own figures |
| `/parallax:review` | Reviews a deck whole and offers ranked fixes |
| `/parallax:connect` | Checks the connection and says how to fix it |
| `building-a-talk` skill | The workflow: audience, outline, layouts, notes, checks |
| `diagrams` skill | Which built-in element fits a subject: graphs, circuits, Feynman, logic, free-body, Venn, timing, geometry, TikZ |
| `deck-themes` skill | Picking among Parallax's themes, and adjusting colors, fonts and stylesheets |
| `math-and-notation` skill | Inline math, annotated equations, derivations, chemistry |
| `review-a-deck` skill, `deck-reviewer` agent | Checks every slide, looks at the whole deck in one picture, ranks what to fix |
| `paper-to-talk` skill, `paper-reader` agent | Reads a paper into a talk brief, converts its figures to PNGs, uploads them to slides with credit |
| `scientific-figures` skill, `figure-builder` agent | Turns your data or plotting script into a live Graph (or a picture), readable from the back of the room |
| `png-data-layers` skill | Reads the data back out of a PNG of a plot (lines, points, error bars, bars, bands; linear or log axes), checks it against the picture, and rebuilds it as a Graph or as one picture per series. Needs Python 3 with numpy, pillow and scipy, or `uv` |
| `interactive-embeds` skill | Builds interactive and animated figures as HTML embeds with JSXGraph, D3, anime.js, three.js or p5.js, from tested templates: draggable, built click by click, readable from the back of the room |
| MCP server | Parallax's account-level server at `/mcp`: list and make presentations, read and change slides, check a deck and render its slides |

## The render gate

When Claude finishes a turn in which it changed how slides look without looking at them since, a hook sends it back once to render the slides it changed. To turn it off, set `PARALLAX_RENDER_GATE=off` in the environment Claude Code starts in.

## What Claude can and can't do

With your token, Claude can open the presentations you can, list and make new ones from templates and themes, and change those you can edit. A token made without "Can make and change presentations" only reads. It can add pictures from your computer, from the web or that it makes itself. It can't add video or molecules yet: it leaves a note on the slide for you to add them in the editor.

Revoke a token in Parallax under **AI access** at any time; the agent loses access at once.

## claude.ai and ChatGPT

These apps can't run the plugin, but they can reach the same server, and claude.ai can use the skills:

1. Add `https://parallax-presentations.com/mcp` as a custom connector (claude.ai: Customize › Connectors › Add custom connector). Sign in to Parallax when it asks, and allow the app. It then shows in Parallax under **AI access**, where you can turn it off. In ChatGPT, custom connectors that change things are for Business and Enterprise workspaces, added by an admin.
2. In claude.ai, download the skill zips from the [latest release](https://github.com/jbirky/parallax-agent/releases/latest) and upload each one under Customize › Skills › + › Create skill › Upload a skill. Skills need code execution, which is under Settings › Capabilities.

The subagents, slash commands and render gate need Claude Code.

## Another Parallax site

If your account is on another Parallax site, set the plugin's **Parallax site** option to its address in `/plugin configure parallax@parallax-agent`.

## Developing

- `node scripts/check-tools.js` checks that every tool the skills name is one the server has, from `tools.json`.
- `PARALLAX_TOKEN=… node scripts/sync-tools.js` refreshes `tools.json` from a running server.
- `claude plugin validate plugins/parallax` checks the plugin.
- `node scripts/test-render-gate.js` tests the render gate.
- `python scripts/test_png_layers.py` tests png-data-layers on plots matplotlib draws from known data (needs matplotlib too).
- `scripts/zip-skills.sh` zips the skills for claude.ai into `dist/skills/`. Pushing a tag such as `v0.5.0` attaches them to a GitHub release.
- `claude plugin eval plugins/parallax` runs the eval cases in `plugins/parallax/evals/` against mocked Parallax tools (`evals/mocks/parallax/`, with the server's tool list in `_tools.json`). Each case runs three times with and without the plugin; add `--case <name> --runs 1 --ablation none` for a quick check. The `from-paper` case copies a small made-up paper into the run's folder with a scaffold script, so it needs `--scaffold`.

## License

MIT. Parallax itself is AGPL-3.0; this plugin only talks to it.
