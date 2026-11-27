---
name: new-talk
description: Start a new Parallax talk from a topic or material, outlining it with the person before building the slides.
argument-hint: <topic, file or notes> [minutes]
disable-model-invocation: true
---

# New talk

The person asked for a talk: $ARGUMENTS

Follow the building-a-talk skill, in this order:

1. **Brief.** From the request and any files or notes it names (read them), write a three-line brief: audience, length in minutes, and the one thing the audience should leave with. Ask only for what you can't infer; if nothing is missing, go on.
2. **Outline.** Propose the outline: sections, slide titles as claims, and minutes for each slide, adding up to the length. Show it and wait for the person's go-ahead or changes.
3. **Deck.** Suggest a theme or template in one line (deck-themes skill), then `create_deck` and `show_deck`, and give them the link to watch.
4. **Build.** Add the slides with their outline notes, minutes and sections, then fill them: titles, bodies, figures (diagrams skill), equations (math-and-notation skill) and speaker notes.
5. **Check.** `render_slide` every slide, fix what you see, and confirm the minutes add up.
6. **Hand over.** Summarize in a few lines: slide count, minutes, and what the person still has to add.
