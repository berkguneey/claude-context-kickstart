# {{Project name}}

<!-- Verified {{YYYY-MM-DD}} against {{commit}}. -->

{{Two or three lines: what this is, in the user's words.}}

@docs/context/PRODUCT.md
@docs/context/CONSTRAINTS.md

## Commands

- Build: `{{command}}`
- Test: `{{command}}`
- Lint: `{{command}}`
- Run: `{{command}}`

Mark any command you have not seen succeed with `(unverified)`.

## Conventions

- {{rule}}: {{short reason, if the cause is not obvious}}

## Do

- {{concrete instruction}}

## Don't

- {{concrete prohibition}}: {{reason}}

## Context map (read when relevant, not imported)

- `docs/context/ARCHITECTURE.md`: read before changing service boundaries, data stores or integrations.
- `docs/adr/`: read before reversing a past technical decision; never edit, supersede with `/kickstart:adr`.
- `docs/research/`: market, domain and regulation evidence behind the context documents; read before changing scope or rules.
- `docs/specs/`: spec, optional HTTP/data contract and plan per feature; read the ones for the feature at hand.

## Keeping docs current

Run `/kickstart:context-sync` at the end of every feature.
