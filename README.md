# Parallax for Claude

A plugin for [Parallax](https://parallax-presentations.com), the presentation editor for science and teaching, that works in Claude Code, claude.ai and Cowork. It connects Claude to your Parallax account and teaches it to build a talk the way a good speaker would: outline first with minutes, one claim per slide, live diagrams and math instead of pictures, speaker notes, and a check of every slide.

You watch the slides appear in the Parallax editor as Claude works, and a version is saved before each session, so you can undo it from History.

## Install

You sign in with your Parallax account; there's no token to make or paste.

**claude.ai and Cowork**

1. Go to Customize › Plugins › Add › Add marketplace and enter `jbirky/parallax-agent`. Then add the **parallax** plugin.
2. On the plugin's **Connectors** tab, select **Connect**, sign in to Parallax and allow access.
3. Skills need code execution, which is under Settings › Capabilities.

A plugin you add on claude.ai also appears in Claude Code.

**Claude Code**

1. Add the plugin:

   ```text
   /plugin marketplace add jbirky/parallax-agent
   /plugin install parallax@parallax-agent
   ```

2. Run `/mcp`, pick `plugin:parallax:parallax`, choose **Authenticate**, then sign in to Parallax in the browser window that opens and allow access.
3. Run `/parallax:connect` to check the connection.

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
| `/parallax:theme` | Designs a theme from a description, brand, picture or web page, checks it and saves it to the theme library |
| `/parallax:new-plugin` | Starts a community plugin from the template, builds it, and submits it for review when you're ready |
| `/parallax:connect` | Checks the connection and says how to fix it |
| `building-a-talk` skill | The workflow: audience, outline, layouts, notes, checks |
| `diagrams` skill | Which built-in element fits a subject: graphs, circuits, Feynman, logic, free-body, Venn, timing, geometry, TikZ |
| `deck-themes` skill, `theme-designer` agent | Picking among Parallax's themes, adjusting colors, fonts and stylesheets, designing a look from a reference with its contrast checked, and keeping it in the theme library with `save_theme` |
| `math-and-notation` skill | Inline math, annotated equations, derivations, chemistry |
| `review-a-deck` skill, `deck-reviewer` agent | Checks every slide, looks at the whole deck in one picture, ranks what to fix |
| `paper-to-talk` skill, `paper-reader` agent | Reads a paper into a talk brief, converts its figures to PNGs, uploads them to slides with credit |
| `scientific-figures` skill, `figure-builder` agent | Turns your data or plotting script into a live Graph (or a picture), readable from the back of the room |
| `png-data-layers` skill | Reads the data back out of a PNG of a plot (lines, points, error bars, bars, bands; linear or log axes), checks it against the picture, and rebuilds it as a Graph or as one picture per series. Needs Python 3 with numpy, pillow and scipy, or `uv` |
| `beamer-migration` skill | Moves a LaTeX Beamer talk into Parallax: imports it, puts its figures in (matplotlib PDFs as live graphs), fixes what didn't carry over |
| `parallax-plugins` skill, `plugin-developer` agent | Builds a new kind of slide element as a community plugin from the template, checks it against Parallax's rules, and submits it with `submit_plugin` |
| `translating-a-deck` skill | Translates a deck into another language, or updates stale translations: a glossary first, the texts a page at a time with math, citations and names kept, then a check that the translated text still fits, with shorter wording or a box of its own in that language. Viewers see it with `?lang=` on the share link |
| `interactive-embeds` skill | Builds interactive and animated figures as HTML embeds with JSXGraph, D3, anime.js, three.js or p5.js, from tested templates: draggable, built click by click, readable from the back of the room |
| MCP server | Parallax's account-level server at `/mcp`: list and make presentations, read and change slides, import matplotlib figures as live graphs (`import_plot`), check a deck and render its slides, translate it (`get_translatable`, `set_translations`), save themes, submit plugins |

## The render gate

When Claude finishes a turn in which it changed how slides look without looking at them since, a hook sends it back once to render the slides it changed. To turn it off, set `PARALLAX_RENDER_GATE=off` in the environment Claude Code starts in.

## What each app runs

| | claude.ai | Cowork | Claude Code |
|---|---|---|---|
| Skills | Yes | Yes | Yes |
| `/parallax:*` commands | No: ask in words, such as "make a 12-minute talk from arXiv 2401.01234" | Yes | Yes |
| Subagents (`paper-reader`, `deck-reviewer`, `figure-builder`, `theme-designer`, `plugin-developer`) | No: Claude does their work in the chat | Yes | Yes |
| The render gate | No | Yes | Yes |
| The Parallax server | Yes, once connected | Yes, once connected | Yes, once signed in |

## What Claude can and can't do

Once you sign in, Claude can open the presentations you can, list and make new ones from templates and themes, and change those you can edit. It can add pictures from your computer, from the web or that it makes itself. It can't add video or molecules yet: it leaves a note on the slide for you to add them in the editor.

Each app you sign in from is listed in Parallax under your avatar › **AI access** › **Connected apps**, with the presentations it changed. Turn one off there and it loses access at once; **Allow again** turns it back on. Edits show under the app's name, and a version is saved before each session.

## ChatGPT and other MCP apps

Apps that can't install the plugin can still reach the same server: add `https://parallax-presentations.com/mcp` as a connector and sign in to Parallax when it asks. In ChatGPT, connectors that change things are for Business and Enterprise workspaces, added by an admin. For scripts and apps that can't sign in, make an AI access token in Parallax under **AI access** and send it as `Authorization: Bearer plx_pat_…`.

## Another Parallax site

The plugin connects to parallax-presentations.com. To try it against another Parallax site, such as a development server, pack a copy that uses that site:

```text
scripts/pack-plugin.sh https://parallax.example.org
```

Then run `claude --plugin-dir dist/parallax`, or upload `dist/parallax-plugin.zip` in claude.ai under Customize › Plugins › Add › Upload plugin.

## Developing

- `node scripts/check-tools.js` checks that every tool the skills name is one the server has, from `tools.json`.
- `PARALLAX_TOKEN=… node scripts/sync-tools.js` refreshes `tools.json` from a running server.
- `claude plugin validate plugins/parallax` checks the plugin.
- `node scripts/test-render-gate.js` tests the render gate.
- `python scripts/test_png_layers.py` tests png-data-layers on plots matplotlib draws from known data (needs matplotlib too).
- `scripts/pack-plugin.sh [site]` packs the plugin for another Parallax site into `dist/parallax/` and `dist/parallax-plugin.zip`.
- `claude plugin eval plugins/parallax` runs the eval cases in `plugins/parallax/evals/` against mocked Parallax tools (`evals/mocks/parallax/`, with the server's tool list in `_tools.json`). Each case runs three times with and without the plugin; add `--case <name> --runs 1 --ablation none` for a quick check. The `from-paper` case copies a small made-up paper into the run's folder with a scaffold script, so it needs `--scaffold`.

## License

MIT. Parallax itself is AGPL-3.0; this plugin only talks to it.
