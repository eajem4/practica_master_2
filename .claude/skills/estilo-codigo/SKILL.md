---
name: estilo-codigo
description: Style of the app/ code in this project, by phase (development and refactor). Use it whenever Python code in app/ is written, refactored or reviewed.
---

# Code style

These rules are part of `AGENTS.md` and carry the same weight. They apply to all of `app/`.

## Development phase, "Fase de desarrollo" (desarrollador)

The code of this phase is deliberately simple and not meant for production: the `refactorizador`
finishes it afterwards. The detail is in `desarrollador.md`.

- The simple style applies **only to new functions and classes**. When modifying already refactored
  code, its types, docstrings, `Annotated` and `response_model` are kept.
- Endpoints have `response_model` and `status_code` from this phase on.

## Refactor phase, "Fase de refactor" (refactorizador, final standard)

- Scope: the files in `app/` that the sprint has changed, according to
  `git diff --name-only cierre-<prev> -- app` (`<prev>` is the previous sprint with two digits). When
  finished, the whole of `app/` meets these rules.
- Full type hints throughout `app/`: parameters, returns, module variables and helpers.
- Modern syntax: `X | None`, `list[int]`, `dict[int, Task]` (no `typing.List`/`Optional`).
- Endpoint parameters with `Annotated[...]` and `Query()`/`Path()` when they add validation or a
  description.
- `status_code` with the constants from `fastapi.status`.
- Google-style docstrings, **in Spanish**, in public modules, classes and functions.
- `mypy app` without errors.
- Maximum line length: 79 characters throughout `app/`, docstrings and comments included.
- The observable behaviour **does not change**: same endpoints, same codes, same JSON.
