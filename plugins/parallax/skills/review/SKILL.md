---
name: review
description: Review a Parallax presentation and offer fixes, ranked by how much they matter.
argument-hint: [deck id or title] [what to focus on]
disable-model-invocation: true
---

# Review a deck

The person asked for a review: $ARGUMENTS

1. Find the deck. If they named one, use it; otherwise call `list_decks` and take the most recently changed one, saying which you chose.
2. Hand the review to the `deck-reviewer` subagent with the deck, and the audience, length and focus if the person gave them. Where subagents aren't available, follow the review-a-deck skill yourself.
3. Show the person the report: must fix, should fix, could fix, each with slide numbers.
4. Ask which fixes to make. Make only those, then `render_slide` each changed slide and say what changed.
