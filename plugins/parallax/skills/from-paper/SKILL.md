---
name: from-paper
description: Build a Parallax talk from a scientific paper, with its own figures, outlined with the person first.
argument-hint: <arXiv id, link or PDF path> [minutes] [audience]
disable-model-invocation: true
---

# Talk from a paper

The person asked for a talk from: $ARGUMENTS

Follow the paper-to-talk skill:

1. **Read.** Hand the paper to the `paper-reader` subagent (or read it yourself where there are none). Show the person the claim and results from its brief, with the talk type, length and audience you'll aim for, in a few lines.
2. **Outline.** Propose the outline with minutes, adding up to the length. Wait for their go-ahead or changes.
3. **Build.** `create_deck` (a theme suited to the field, deck-themes skill), `show_deck` and give them the link. Add the slides with outline notes, minutes and sections. Upload the figures (`request_upload`, then `curl -sS -T`, then `add_image`), credit each one, add the key equations, and write speaker notes.
4. **Review.** Run the `deck-reviewer` subagent on the finished deck (or follow the review-a-deck skill yourself where there are none) and fix the must-fix items.
5. **Hand over.** Say in a few lines: slide count and minutes, figures that may need cropping or enlarging, and what from the paper you left out.
