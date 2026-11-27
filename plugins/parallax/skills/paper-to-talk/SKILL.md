---
name: paper-to-talk
description: Turn a scientific paper (an arXiv id or link, a PDF, or LaTeX source) into a Parallax talk with the paper's own figures, its key equations and a reviewed outline. Use when someone wants a talk, journal-club presentation or lecture from a paper.
---

# A talk from a paper

A talk is not the paper read aloud. Find the one result worth the audience's time, show the evidence for it with the paper's own figures, and leave the rest to the paper.

## 1. Read the paper

In Claude Code, hand the paper to the `paper-reader` subagent: it fetches the paper, converts its figures to PNGs, and returns a brief with the claim, three to five results with their figure files, key equations and caveats. Elsewhere, read the paper yourself and write the same brief.

Show the person the brief's claim and results, and agree on:

- **Talk type and length**: a conference talk (12–15 min) by default; a journal club (20–30 min) when they are presenting someone else's paper to colleagues. See the building-a-talk skill's talk types.
- **Audience**: specialists, the wider field, or non-specialists.
- Whether they are an author. If not, the talk presents the authors' work: say so on the title slide.

## 2. Outline

Follow the building-a-talk skill. A conference talk from a paper usually runs:

| Section | Slides | What |
|---|---|---|
| Opening | 1–2 | The question, as the field sees it; why it is open |
| Approach | 1–2 | What was done, in one picture if possible |
| Results | 3–5 | One result a slide: the claim as the title, its figure, the number that matters |
| Meaning | 1 | What changes because of this result |
| Close | 1 | The claim again, with the evidence in a line each; caveats; the paper's reference |

Store the outline with minutes before filling slides.

## 3. Figures

Use the paper's figures as they are, uploaded:

1. `request_upload` with the figure's file name gives a one-time address.
2. Send the file: `curl -sS -T <file> <address>`. Its answer gives `upload`, the path for `add_image`.
3. `add_image` with `upload`, `alt` (what the figure shows, from its caption), and a box. On a `title-content` slide with no body, the figure fills the space under the title by default.
4. Add a small text box under the figure crediting it: "Figure 3, Smith et al. 2024".

A figure with several panels is often clearer split across slides, or with the panel that matters enlarged. When the data behind a plot is available, the scientific-figures skill rebuilds it as a live Graph, which reads better than a screenshot.

Always `render_slide` a figure slide: labels in the paper's figures are often too small for a room. If they are, say so in your handover.

## 4. Equations and references

- Key equations go in with the math-and-notation skill: one per slide where it is the point, its symbols named.
- Cite the paper on the title slide and the closing slide in plain text ("Smith, Jones & Lee 2024, ApJ 960, 12; arXiv:2401.01234"). Use `[@key]` only for keys the deck's bibliography already has.

## 5. Review and hand over

Review the deck with the review-a-deck skill (in Claude Code, the `deck-reviewer` subagent) and fix the must-fix items. Tell the person what you built, which figures may need cropping or enlarging, and anything from the paper you left out.

## Credit and licenses

The figures belong to the paper's authors. Credit each one on its slide. If the person is not an author and the talk will be shared or published, point out the paper's license (arXiv shows it on the abstract page) so they can check reuse is allowed.
