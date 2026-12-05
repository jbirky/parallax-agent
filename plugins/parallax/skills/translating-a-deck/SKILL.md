---
name: translating-a-deck
description: Translate a Parallax presentation into another language, or bring an existing translation up to date, with list_languages, get_translatable and set_translations, then check that the translated text still fits. Use when someone asks to translate a deck or talk, add a language to it, give it in another language, or update translations that went stale after the slides changed.
---

# Translating a deck in Parallax

A Parallax deck is written in one language and can carry translations into others. Each translation sits on the text it translates, so the slides, figures and layout stay the same and only the words change. A viewer sees the deck in their own language by adding `?lang=<code>` to the share link (`?lang=es`), or from their browser's language. Present mode and exports use it too.

When the source text changes, its translation goes **stale**: it still shows until someone updates or confirms it. What you write goes in as a **draft**, marked as a machine translation for the author to review, and stays marked until they do.

## 1. See where it stands

`list_languages` names the language the deck is written in and each language it's translated into, with how many texts are current, drafts, stale and missing.

- If the deck's own language isn't set, set it first with `update_deck` (`lang`). Translations start from it.
- If the person hasn't said which language, ask. For a language with formal and informal address (German Sie/du, French vous/tu, Spanish usted/tú, Japanese politeness levels), ask which they want unless the audience makes it obvious: a lecture to students and a talk to a committee read differently. Ask about regional variety where it matters (pt-BR or pt-PT, zh or zh-Hant).
- Use a BCP 47 code: `es`, `fr`, `de`, `pt-BR`, `zh-Hant`.

## 2. Build a glossary first

Read the deck's titles and key terms before translating anything: `get_deck` for the outline, or the first page of `get_translatable`. Write a short glossary of the subject's terms and how you'll render each, and use it on every slide. Keep a field's own conventions: many technical terms stay in English in some languages; follow how the field writes in that language, not a dictionary. When unsure about a key term, ask the person.

## 3. Translate a page at a time

`get_translatable` (`lang`) lists the texts to translate, missing and stale ones by default, in slide order under each slide's number and title. Each text is one line of JSON: its `id`, `kind`, `status`, `source`, and the old `translation` for a stale one. Give `slides` to work on part of the deck, and follow the `cursor` in its "More" line for the next page.

Translate faithfully for the subject and the audience:

- Keep `$…$` math, `[@key]` citations, code, numbers, units, symbols, names of people and products exactly as they are. Math and citations that don't match the source are refused.
- `html` texts are text boxes in Markdown: keep their headings, lists and bold where they are.
- `label` texts sit in small spaces (diagram labels, axis titles, poll options): translate them concisely, the shortest natural wording.
- `dsl` texts are whole sources in a little language (a chart's table, a Gantt chart, WaveJSON, ABC notation, a geometry script): translate only the words the line's note names and send the whole source back with its syntax intact. One that no longer parses, or parses into a different number of series, tasks or signals, is refused.
- For a stale text, compare the source with the old translation and change only what changed.
- Speaker notes are for the speaker: translate them in full, in the register the speaker will use.

## 4. Write them back

`set_translations` (`lang`, `items`) writes up to 300 at a time as one change, `{ id, text }` each, with the ids exactly as `get_translatable` gave them. A language the deck doesn't have yet is added. The answer lists refused items with the reason: fix those and send them again. Leave `draft` as it is (true) for your translations. Use `draft: false` only for wording the person gave you.

Other items it takes: `{ id, confirm: true }` marks a translation reviewed (only when the person asks you to), `{ id, remove: true }` deletes one, and `{ id, box }` gives an element its own box in that language (see below).

## 5. Check that it fits

Translated text is often longer than the source: German and French run about 20 to 35% longer than English, and CJK shorter but taller. `check_deck` with `lang` runs the usual checks on the translated deck and estimates which text boxes no longer fit, by slide.

For each one flagged, in this order:

1. **Shorter wording.** Tighten the translation without losing meaning, and send it again.
2. **A box of its own in that language.** `set_translations` with `{ id: "s<slide>.<element>", box: { width, height } }` (or `x`, `y`) moves or resizes the element in that language only; the source keeps its own layout. Make sure the bigger box doesn't overlap its neighbors.

Then look: `render_slide` with `lang` on the title slide, the densest slides, any slide with a diagram or chart, and every slide `check_deck` flagged. The estimate can't see what a picture shows.

## 6. Report

Tell the person which language you translated into, how many texts, and what's left: stale and missing counts from `list_languages`, and any you skipped and why. Remind them that your translations stay marked as drafts until they review them, and give them the share link form with `?lang=` so their audience sees the translated deck. If they no longer want a language, `update_deck` with `languages` set to the ones to keep removes it, deleting its translations: ask before doing that.
