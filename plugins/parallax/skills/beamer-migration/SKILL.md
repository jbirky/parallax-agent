---
name: beamer-migration
description: Bring a LaTeX Beamer talk into Parallax with import_beamer, then clean it up slide by slide - put its figures in, fix what didn't carry over, and make it read as a talk rather than a page of LaTeX. Use when someone gives a Beamer .tex file or an Overleaf project and wants it as Parallax slides, or is moving their Beamer talks to Parallax.
---

# From Beamer to Parallax

`import_beamer` turns Beamer source into ordinary Parallax slides, as the editor's Beamer import does: each frame becomes slides with text boxes, math, lists, tables, code, TikZ and speaker notes, and `\pause` becomes steps. Two things don't come with it: the figures, since the tool has no copy of the files, and Beamer's themes. A cleanup pass slide by slide does the rest.

Moving a talk is not rewriting it. Keep the person's words and order; split a crowded frame, but ask before cutting what they wrote.

## What carries over

| Beamer | In Parallax |
|---|---|
| Frames, `\frametitle`, `\titlepage` | A slide each; a title slide from `\title`, `\author`, `\institute`, `\date` |
| Lists, math, `align`, `\newcommand` | The same, math drawn by KaTeX, macros expanded |
| `block`, `theorem`, `columns` | A tinted box with its title; side-by-side columns |
| `tabular`, `tikzpicture`, `lstlisting` | A table, a LaTeX element drawn by TikZJax, code |
| `\cite`, `\note`, `\section` | Citations (with the BibTeX), speaker notes, sections |
| `\pause`, `<2->` | Steps; a frame whose parts also disappear (`\only`, `<1-2>`) becomes a slide per step |

Not carried over: figures (dashed boxes naming the file), Beamer themes' headlines, footlines and logos (only their colors), `\ref` and `\eqref` (shown as "?"), and commands from packages Parallax doesn't know (their text stays, and the answer names them).

## 1. Read the project

Find the main `.tex` (the one with `\documentclass{beamer}`), the files it `\input`s or `\include`s, the `.bib` files, `\graphicspath`, and the figures `\includegraphics` names. Note the title, the aspect ratio, the sections, the frame count, each figure's format, and any TikZ.

`import_beamer` takes one source, up to 200,000 characters: put the `\input` files' contents in at their places. A longer talk goes in a section at a time, each `after` the last.

## 2. Import it

1. `create_deck` with the talk's `\title`, in a theme that suits it (the deck-themes skill): a light theme such as Preprint or Turin for Beamer's usual white slides.
2. `import_beamer` with the source, `after: 1`, and `bibtex` with the entries it cites. The new deck's own title slide comes first: if the source has a `\titlepage`, `delete_slide` slide 1 afterward.
3. Read the answer: how many slides from how many frames, the references that joined, citations it couldn't find, figures it had no copy of, frames that may overflow, and anything it couldn't read.

## 3. Put the figures in

Each figure the answer lists sits on its slide as a dashed box with the file's name in it, at the size and place the source asked. `get_slide` gives their ids and boxes. For each one:

- **PNG, JPEG, GIF or SVG**: `request_upload` and `curl -sS -T`, then `add_image` with the dashed box's `x`, `y`, `width` and `height`, and alt text from its `\caption` or what it shows.
- **A PDF saved from matplotlib**: `import_plot` in the same box, for a live Graph of its data (scientific-figures skill). Any other PDF: make it a PNG (`pdftoppm -png -r 200 -singlefile figure.pdf figure`), then `add_image`.
- **EPS**: make it a PDF first (`epstopdf figure.eps`), then as a PDF.

Then `delete_element` the dashed box and the text box with the name. A figure that isn't among the files stays as it is: tell the person which ones they need to add. Credit figures that aren't the person's own.

## 4. Fix what didn't carry over

- **"?" for `\ref` and `\eqref`**: write the words in ("Eq. 3", "Figure 2").
- **Commands the answer names**: fix each where it appears, usually by writing out what it meant.
- **Citations it couldn't find**: add their BibTeX, or fix the keys.
- **Frames that may overflow**: `render_slide` each. Text was shrunk to fit; split the frame into two slides, or move detail into the speaker notes.
- **Slides made per step**: where parts hiding and showing reads better as one slide that builds, say so to the person rather than rebuilding it unasked.

## 5. Make it a Parallax talk

This is what the move is for, slide by slide:

- Plots that were pictures, where the data or a matplotlib figure exists: rebuild them as Graphs that build up (scientific-figures skill).
- The key equation: consider the annotated equation element, one term per click (math-and-notation skill).
- Circuits and diagrams drawn as pictures: the built-in elements (diagrams skill). TikZ stays as LaTeX.
- Speaker notes from `\note` came across; ask whether to draft notes for the other slides.
- `update_outline` with each slide's minutes, adding up to the talk's length if the person gave it.

## 6. Review and hand over

`render_deck`, then the review-a-deck skill (in Claude Code, the `deck-reviewer` subagent), and fix the must-fix items. Tell the person: slides from frames, figures put in and those still missing, what you changed beyond the import, and what to check in the editor.
