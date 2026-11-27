---
name: review-a-deck
description: Review a Parallax presentation as a demanding audience member would, using check_deck, render_deck and render_slide, and report ranked, concrete fixes. Use when asked to review, check, critique or polish a deck, and before calling a newly built talk done.
---

# Reviewing a deck in Parallax

Review in two passes: what can be found without looking, then what only shows when you look. In Claude Code, hand the review to the `deck-reviewer` subagent so the slide pictures stay out of the main conversation; elsewhere, follow these steps yourself.

## 1. Find, without looking

- `check_deck` lists elements off the slide, overlapping text, slides with no title, too many words, text set too small, images without alt text, unknown citation keys, slides without speaker notes, and minutes against the talk's length.
- `get_deck` gives the outline: titles, sections, minutes and notes in short.

## 2. Look

- `render_deck` shows every slide small in one picture (up to 30 a call; give `from` for more). Read it as the audience would see the talk go by.
- `render_slide` shows one slide full size: use it for the slides that look wrong in the sheet and for every slide `check_deck` flagged.

## 3. Judge

| Area | Ask |
|---|---|
| Story | Is there one message? Does each section serve it, in an order that builds? Is the opening a question or a surprise, and the close a restated claim? |
| Titles | Is each title the slide's claim as a sentence, not a topic? |
| Density | At most five short lines a slide? Detail in the notes, not on the slide? |
| Figures | Readable from the back of the room? Axes labeled, with units? Built up in steps when complex? One idea per figure? |
| Consistency | The same layout for the same kind of slide? Colors meaning one thing throughout? Sentence case everywhere? |
| Timing | Do the minutes add up to the talk's length? Any slide carrying too much for its minutes? |
| Accessibility | Contrast between text and background? Meaning carried by more than color alone? Alt text on images? |
| Correctness | Math, units and numbers right? Citations present for claims that need them, and in the bibliography? |

## 4. Report

Rank the findings: **must fix** (the audience will notice), **should fix** (it weakens the talk), **could fix** (polish). For each, give the slide number, what is wrong and the concrete change. Then offer to make the fixes. Change the deck only for the fixes the person agrees to, and render each changed slide afterward.
