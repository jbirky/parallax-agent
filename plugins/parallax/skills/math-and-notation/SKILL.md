---
name: math-and-notation
description: Write equations, derivations, units and chemistry on Parallax slides, choosing between inline math, the annotated equation element and LaTeX display math. Use when a slide has formulas, symbols, a derivation, chemical equations or reactions, or when converting math from LaTeX or a paper.
---

# Math and notation in Parallax

Parallax renders math with KaTeX. Choose the form by what the math is doing on the slide.

| The math | Use |
|---|---|
| A symbol or short formula inside a sentence or bullet | Inline `$…$` in any Markdown text: `- The cutoff is $f_c = 1/2\pi RC$` |
| The one equation the slide is about, to explain term by term | The `equation` element: labels, braces and callouts on its parts, revealed at steps or on hover |
| Display math with no annotations, aligned lines, matrices | The `latex` element (display math), or the `equation` element without labels |
| A TikZ figure or a LaTeX tabular | The `latex` element; draw with `[color=white]` on dark slides |
| Chemistry | `\ce{…}` (mhchem) inside `$…$`: `$\ce{2H2 + O2 -> 2H2O}$` |

Read `get_element_guide` for `equation` or `latex` before adding one.

## Writing it

- Write TeX as you would in LaTeX; in JSON strings, backslashes are escaped (`\\frac`).
- Units upright and spaced: `$9.8\,\mathrm{m\,s^{-2}}$`.
- Name every symbol the first time it appears, on the slide or in the speaker notes.
- Keep one equation per slide where the equation is the point. Several equations on one slide read as a derivation, which the audience can't follow at speaking pace.

## Derivations

Show the start, the key step and the result. Put the full derivation on backup slides, or build it with an `equation` element whose parts appear at steps. Say in the notes what each step does.

## From a paper or Beamer

- LaTeX macros (`\newcommand`) don't carry over: expand them.
- `import_beamer` converts whole Beamer frames, math included, and BibTeX into the bibliography.
- Check every converted slide with `render_slide`: a formula KaTeX can't read shows as red source.
