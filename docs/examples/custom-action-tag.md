# Custom action tag: `translate`

This shows an adopter adding an action tag of their own, from the `ia.md` row
to the file the watcher writes. The page and the annotation are fictional, and
the domain is a reserved `example.*` name. The action file in step 3 came from
the watcher's own `write_action_file`, called on this annotation. Its
Instructions paragraph was written by hand to stand in for Sonnet's answer, so
no billed call went into the docs.

## 1. Add a row to `architecture/ia.md`

Any table whose header row is `| Tag | Directive |` defines action tags, so a
new tag can join an existing table or start its own section under Action
vocabulary:

```markdown
### Publishing

| Tag         | Directive |
|-------------|-----------|
| `translate` | Render the anchored passage in the language the note names: supply the translated text, keep its register, and flag any idiom that does not carry over |
```

The tag is the first cell, with or without backticks. It must be a plain slug
(letters, digits, `-` or `_`), because it becomes part of the action file's
name. The directive is what Sonnet is asked to do, since every classification
prompt includes `ia.md`. Run `python3 scripts/doctor.py --offline` after
editing: it names any row the watcher cannot use and stays quiet when every row
is good. The next poll picks the tag up, with no restart.

## 2. Tag an annotation

On the card's English text, the annotation quotes one sentence and is tagged
`translate` and `outstanding`:

> Leave every rock the way you found it, and if you turn one over, set it back gently on the same side.

The note reads: "The Spanish column is still missing this line. Keep it as
plain as the English: families read these cards aloud at the shore."

## 3. The file the next poll writes

`translate` writes one file, `actions/2026-07-15-translate-Tp8vQ2rNk5Wd.md`.
`outstanding` is a status tag, so it is recorded in `map.jsonl` and writes
nothing:

````markdown
# Translate: Tide Pool Etiquette (bilingual card)

- **artifact**: https://guides.example.org/tide-pools/
- **annotation**: https://hyp.is/Tp8vQ2rNk5Wd/guides.example.org/tide-pools/
- **tagged**: translate, outstanding
- **created**: 2026-07-15T00:00:00+00:00

## Anchor

> Leave every rock the way you found it, and if you turn one over, set it back gently on the same side.

## Annotation note

The Spanish column is still missing this line. Keep it as plain as the English: families read these cards aloud at the shore.

## Instructions

Add this line to the Spanish column, beside the English: 'Deja cada roca tal como la encontraste y, si le das la vuelta a una, vuelve a ponerla con cuidado del mismo lado.' It uses informal tú, like the other imperatives on the card, and keeps the English's two steps in the same order, so a parent reading both columns aloud can follow line by line. 'Le das la vuelta' reads as natural in every Spanish-speaking region, while 'la volteas' leans Latin American. Nothing in the English is an idiom that fails to carry. Do not add a reason (the animals living under the rock): the English gives none, and the note asks for a plain line.
````

To retire the tag, delete its row. Files it already wrote stay in `actions/`.
From the next poll on, an annotation that still carries the tag is classified
as if it were not there.
