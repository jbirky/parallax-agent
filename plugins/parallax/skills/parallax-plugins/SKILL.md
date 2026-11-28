---
name: parallax-plugins
description: Build a Parallax community plugin - a new kind of slide element, as a web page in a sandbox - from the plugin template, check it against Parallax's rules, publish it on GitHub and submit it for review with submit_plugin. Use when someone wants a slide element Parallax doesn't have (an interactive model, a widget, a chart of their own) to reuse across talks or share, or asks to write, update or publish a Parallax plugin. Needs a shell, git and Node.
---

# Parallax plugins

A plugin is a web page that draws one kind of slide element. Parallax shows the page in a sandboxed frame, gives it the element's settings and saves the settings it changes. The plugin lives in a public GitHub repo; Parallax imports a version from a tag, and an admin reviews it before the gallery lists it. The full rules: https://parallax-presentations.com/#docs/tutorials/writing-plugins.

## Plugin or embed?

- For one slide in one talk, an HTML embed is quicker: no repo, no review (interactive-embeds skill).
- For an element people insert again and again, with its settings kept per element, or one to share: a plugin.

## Start from the template

github.com/jbirky/parallax-plugin-template is a GitHub template with a working example (a pendulum), a build with no dependencies, tests, and `npm run check`, which applies Parallax's import rules.

- With the GitHub CLI: `gh repo create <owner>/parallax-<name> --public --template jbirky/parallax-plugin-template --clone`. On its first push, the repo's setup workflow names the plugin after the repo (id `io.github.<owner>.<name>`, element type, name, README). A copy made another way: `npm run setup`.
- Creating a public repo puts the person's name on something public: ask before you do it.

| Path | What it is |
|---|---|
| `parallax-plugin.json` | The manifest |
| `src/` | The page (`sandbox.html`, `app.js`, `styles.css`), the logic as plain functions, `icon.svg` |
| `dist/` | What Parallax imports: `sandbox.html` (one self-contained page) and the icon. Built by `npm run build`, and committed |
| `test/` | `node --test` tests of the logic and the manifest |

## The manifest

| Field | Rule |
|---|---|
| `id` | Lower-case reverse-DNS, `io.github.<owner>.<name>`; it can't change once used, and no other repo can take it |
| `version` | Semver, the same as the tag: tag `v1.2.0` needs `"version": "1.2.0"` |
| `name`, `description` | Required; at most 60 and 300 characters |
| `license` | Required: an SPDX id, such as `MIT` |
| `sandbox`, `icon` | The page (`.html`) and an optional `.svg` or `.png`, both in `dist/` |
| `categories` | At most 3 of: math, physics, chemistry, biology, astronomy, data, computer science, teaching, other |
| `permissions` | The hosts the page may reach, as `network:<host>`; at most 20. None means it works offline and in exported decks |
| `contributes.elementTypes` | 1 to 10 types: `type` (lower-case letters, digits, hyphens; not one another plugin uses), `label`, `defaultSize` (20 to 4,000 px), `defaultData` (the new element's settings, up to 64 KB) |

A community plugin can't have `main` or anything that runs inside the editor itself (`toolbarItems`, `propertyPanels`, `exportHooks`, `dataProcessors`). `dist/` holds at most 40 files, 2 MB in all and 1 MB each, with no symbolic links.

## The page

- One self-contained page: Parallax writes it into the frame, so links to other files in `dist/` lead nowhere. The template's build inlines the scripts and styles.
- Size it to `window.innerWidth` and `window.innerHeight` and redraw on resize; leave the background transparent, or offer a setting for it.
- Draw from `parallax.data`, and again in `parallax.onDataChanged(fn)`: in the editor the settings arrive a moment after the page loads, and change on Undo or when a co-editor changes them. Save a change with `parallax.updateData(patch)`.
- `parallax.width`, `parallax.height`, `parallax.onResize(fn)`; `parallax.datasets` (`list`, `schema`, `query`, `load`) for the deck's data; `parallax.fetch` for the hosts in `permissions`; `parallax.reportError(message)`.
- Opened on its own, there's no `window.parallax`: start from the defaults so it can be tried in a browser.
- The sandbox has no cookies, and `localStorage` throws: keep what should last in the settings. Only `https` hosts in `permissions` load; inline scripts, `data:` and `blob:` work.
- Keep the logic in plain functions with tests; keep each version's settings readable by the next (add settings with defaults, don't rename them).

## Check, publish, submit

1. `npm run build`, `npm test`, `npm run check`. Fix every rule `check` names: Parallax's import refuses the same.
2. Open `dist/sandbox.html` in a browser to try it with its defaults.
3. Commit `dist/` with the sources, set `version`, tag it (`git tag v1.0.0`) and push the tag. Ask the person before pushing: it publishes their code.
4. `submit_plugin` with the repo and the tag. Its answer says it's waiting for review, or lists each rule it breaks. Without a tag, it lists the repo's tags and what became of each.
5. An admin reviews the version; the person follows it in the editor under Plugins › Browse plugins… › Publish. Once approved, the gallery lists it.

A new version: change `version`, build, commit, tag and push. Parallax imports new tags of listed plugins each night; `submit_plugin` has one reviewed sooner.
