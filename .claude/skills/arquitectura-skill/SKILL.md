---
name: arquitectura-skill
description: Generates the folder structure and the empty skeleton of a NEW Python/FastAPI project that will be developed in sprints. The human launches it only once, before sprint 1. It is not for a project that already has code.
disable-model-invocation: true
---

# Before you start: only for new projects

Check whether `app/main.py` or `docs/spec.md` exists. **If either exists, stop and say so: do not
create, empty or overwrite any file.** The skeleton would leave the project without code and without a
spec.

These instructions are in English, but the project is in Spanish: file names, code names, texts and
your reply to the human are in Spanish, without accents or ñ in identifiers.

Ask the human, if not already given, for:

- the name of the project;
- the main resources (for example, `tareas`);
- the name of the data file.

# Structure

`<recurso>` and `<datos>` are replaced with the real names.

```text
├── AGENTS.md                 # provided by the human
├── CLAUDE.md                 # provided by the human
├── .claude/                  # agents and skills: provided by the human
├── .gitignore                # CREATE
├── requirements.txt          # CREATE
├── docs/
│   ├── <enunciado>.md        # the assignment, provided by the human, if there is one
│   ├── spec.md               # CREATE: template not filled in
│   ├── backlog.md            # later: product-owner, backlog mode
│   └── sprints/
│       └── sprint-NN.md      # later: product-owner, planificar mode
├── db/
│   └── <datos>.json          # CREATE: empty state
├── app/
│   ├── __init__.py           # CREATE: empty
│   ├── main.py               # CREATE: only the app, no routes
│   ├── models.py             # later: desarrollador
│   ├── storage.py            # CREATE: RUTA_DB, empty reset() and cargar()
│   └── routers/
│       ├── __init__.py       # CREATE: empty
│       └── <recurso>.py      # later: desarrollador
└── tests/
    ├── __init__.py           # CREATE: empty
    ├── conftest.py           # later: tester
    └── test_<recurso>.py     # later: tester
```

# What you create

Only the files marked CREATE. It is the minimum needed for the tests to be able to **import** the
project and fail for the right reason (an assertion), not because of an `ImportError`:

- empty `app/__init__.py`, `app/routers/__init__.py` and `tests/__init__.py`;
- `app/main.py` with only `app = FastAPI(title=...)`, without routes;
- `app/storage.py` with `RUTA_DB = Path("db/<datos>.json")` and the functions `reset()` and `cargar()`,
  both with `pass` as their body. The tests use `reset()` to reset the state and `cargar()` to test the
  initial load;
- `db/<datos>.json` with an empty list per resource, not a 0-byte file, which is not valid JSON. For
  example: `{"tareas": []}`;
- `docs/spec.md` with the titles of the `spec-template` skill's template, in Spanish, version 0.0, state
  `Borrador` and the sections not filled in, except section 8, which records the testing interface:
  `storage.RUTA_DB`, `storage.reset()` and `storage.cargar()`. The arquitecto needs it to exist, because
  it only edits;
- `requirements.txt` with the dependencies listed in `AGENTS.md`, without versions;
- `.gitignore` with `.venv/`, `__pycache__/`, `.pytest_cache/` and `.mypy_cache/`.

Nothing else: no models, no endpoints, no tests, no logic in `reset()` or `cargar()`. **Do not create the
backlog or the sprints either**: they depend on what the human wants and are the `product-owner`'s job.

# How you finish

Return the list of files created and these steps for the human:

1. Create the environment and install `requirements.txt`.
2. Make the first commit on `main` and tag it as `cierre-00`: it is sprint 0, and the agents compare
   against that tag.
3. Create the `sprint-01` branch and launch the `product-owner` in `backlog` mode.
