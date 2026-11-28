---
name: deck-themes
description: Choose and adjust the look of a Parallax presentation, picking one of its themes for the subject and audience, or tuning colors, fonts, text sizes and a scoped stylesheet. Use when making a new deck, or when someone asks to change how slides look, match a brand, or make a deck "look like" something.
---

# Themes in Parallax

A theme sets a deck's colors, fonts, text sizes and decorations, in the editor and when presenting. Start from the theme closest to what the person wants and change as little as possible: Parallax's own themes are designed whole, and small changes keep them that way.

## Pick a theme

`list_themes` lists every theme with its id, whether it's dark or light, and what it looks like. [references/theme-picker.md](references/theme-picker.md) groups them by subject and audience.

- Match the subject when a theme was made for it (Eigenstate for quantum mechanics, Cell for cell biology, Fanout for software architecture). Otherwise match the setting: Preprint or Turin for a research talk, Parallax for a clean modern talk, Ledger for a pitch.
- Light themes suit lit rooms and projectors; dark themes suit screens and dark halls.
- A template (`list_templates`) comes with its theme and slides that show the theme off; it is often the quickest good start.

Set it with `create_deck` (`theme`) for a new deck, or `update_deck` (`theme`) for an existing one. A new theme clears the deck's own colors unless you give them too.

## Adjust it

Read `get_theme` first: it shows the theme, the deck's own colors, font and text styles, its stylesheet, and the selectors and color variables a stylesheet can target.

In order of preference:

1. **Text styles** (`update_deck` `textStyles`): the size of titles, headings and body text, and the headings' font and weight. Only the fields you give change; `null` restores one.
2. **Font** (`update_deck` `font`): a CSS font family list for body text.
3. **Colors** (`update_deck` `themeColors`): background, text, heading, link and accent over the theme's.
4. **Stylesheet** (`update_deck` `themeCss`): rules scoped to the deck's slides, for anything else. Target only what `get_theme` lists. The stylesheet replaces the old one, so send the whole of it.

## Check it

Render three kinds of slide with `render_slide`: the title slide, a content slide with a body, and a section header. Check contrast (text against background), that nothing decorative covers text, and that headings still fit on one line.

## Keep it

When the person wants the look for other presentations, `save_theme` keeps it in their theme library: the base theme, the deck's own colors, font, text styles and stylesheet, under a name. `library: "team"` keeps it in the team's library instead, for a team's presentation. A name that's taken needs `replace: true`, which saves a new version. In the editor, the Themes panel's library applies it to any of their presentations.

To design a theme from a brand guide, a picture or a description, hand it to the `theme-designer` subagent (`/parallax:theme`), which designs, checks and saves it.

## Matching a brand

Use the brand's colors through `themeColors` on a light or dark base theme close in feel, and its typeface through `font` and `textStyles` when it is a web font Parallax loads. Never copy a company's logo or marks into a deck unless the person supplies them for a deck of their own organization.
