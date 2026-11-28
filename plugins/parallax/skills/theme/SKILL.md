---
name: theme
description: Design a theme for a Parallax presentation from a description, brand, picture or web page, check it on the slides, and save it to the theme library.
argument-hint: <the look: a description, colors, a file or a web page> [deck id or title] [save as <name>]
disable-model-invocation: true
---

# Design a theme

The person asked for a look: $ARGUMENTS

1. **Find the deck.** If they named one, use it; otherwise `list_decks` and take the most recently changed one, saying which you chose.
2. **Gather the reference.** A file they named: note its path. A web page: its address. Colors or typefaces: as they gave them. If they gave only a mood ("calm, for a biology seminar"), that's the reference.
3. **Design it.** Hand it to the `theme-designer` subagent with the deck, the reference, and whether to save it and as what (save it when they gave a name; otherwise ask afterward). Where subagents aren't available, follow the deck-themes skill yourself.
4. **Show it.** Tell the person in a few lines: the base theme, the colors and fonts, what you checked, and anything you couldn't match. Give them `show_deck`'s link to look.
5. **Keep it.** If it isn't saved yet and they want it for other talks, `save_theme` with the name they choose. In the editor, the Themes panel's library then applies it to any presentation.
