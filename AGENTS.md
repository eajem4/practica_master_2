# AGENTS.md — Task manager API with FastAPI

An API to create, read, update and delete work tasks. It is the base of a project that will grow in
later assignments. It is built, **in sprints**, by a team of subagents that work **in sequence** and
are launched by hand.

If an agent's instructions contradict this file, **this file wins**. What is common to everyone is
here; the detail of each job is in `.claude/agents/`.

## Language

These instructions are in English, but **the project is in Spanish**: documents, code names,
docstrings, test names, API messages, reports and replies to the human, including those of the main
session. The exception is what the assignment names in English: see "Decisions already made". Agents
recognise each other's work by fixed words; use them exactly, never translated:

| What | Fixed words |
|---|---|
| Modes | `backlog`, `planificar`, `cerrar` (product-owner); `plan`, `final` (criticator) |
| Sprint states | `Propuesto`, `Aprobado`, `Cerrado` |
| Story states | `Pendiente`, `En sprint NN`, `Terminada (sprint NN)`, `Descartada` |
| Spec states | `Borrador (sprint NN)`, `Aprobada` |
| CA changes | `Nuevo`, `Modificado`, `Eliminado` (plural: Nuevos, Modificados, Eliminados) |
| Verdicts | `OK`, `KO`, `WARNING` (qa-tester); `APTO`, `APTO CON RIESGOS`, `NO APTO` (criticator) |
| Severities | `BLOQUEANTE`, `RIESGO RÚBRICA`, `INCOHERENCIA`, `SUGERENCIA` (criticator) |
| Other | `Ajuste`, `último sprint`, and the section titles and table headers of `docs/` |

`HU` is a user story, `CA` an acceptance criterion, `RN` a business rule and `P` a decision or open
question.

## Decisions already made

The human approved them on 2026-12-29. They settle what the assignment leaves open: do not ask about
them again. The `product-owner` takes them to the stories and the `arquitecto` to the spec.

- **`id`:** auto-incrementing integer. The id of a deleted task is never reused, not even after
  restarting the API.
- **Enum values:** in Spanish and exactly as in the assignment. `priority`: `baja`, `media`, `alta`,
  `bloqueante`. `status`: `pendiente`, `en progreso`, `en revisión`, `completada` (with the space and
  the accent).
- **Creating:** only `title` is mandatory. By default, `description` is empty, `priority` is `media`,
  `effort_hours` is 0, `status` is `pendiente` and the task is unassigned.
- **`effort_hours`:** accepts decimals and rejects negative numbers.
- **PUT:** replaces the whole task, except its `id`.
- **DELETE** (reading of the assignment, not one of the approved points): really deletes the task
  (204). After that, its id gives 404. It is not a soft delete. From sprint 3 on (approved by the
  human on 2026-12-29), a task with subtasks gives 409 and nothing is deleted, unless `cascade=true`
  is sent, which also deletes all its descendants.
- **Names:** the routes (`/tasks`), the JSON fields and the `Task` model are in English, because the
  assignment names them that way. The rest of the code is in Spanish.

## Environment

- Python 3.13 or 3.14.
- Everything is installed in the `.venv` virtual environment. **Never** with global `pip`, with
  `sudo` or outside `.venv`. The human creates it: `python3 -m venv .venv`.
- Each command runs in a new shell, so **activating the venv is not enough**: always use the path
  `.venv/bin/python` (on Windows, `.venv\Scripts\python`).
- `requirements.txt` has what is needed to **run and test** the API: `fastapi[standard]`, `uvicorn[standard]`,  `pytest`, `httpx2`, `mypy` and `pydantic`. The `[standard]` extra brings `uvicorn` and the `fastapi dev`
  command, which the rubric requires.
- A new dependency is installed in `.venv` and added by hand to `requirements.txt`, without dumping
  `pip freeze`. **Do not pin versions**: only the package name.

| Action | Command |
|---|---|
| Install | `.venv/bin/python -m pip install -r requirements.txt` |
| Start the API | `.venv/bin/python -m fastapi dev` → http://127.0.0.1:8000/docs |
| Tests | `.venv/bin/python -m pytest -v` (not plain `pytest`: it might not find `app`) |
| Check types | `.venv/bin/python -m mypy app` |

## Sprints

- **Agile:** work advances in small sprints, and each one ends with something that works. **SDD:**
  specify before programming. **TDD:** the test is written before the code.
- **Sprint 0** is the empty skeleton created by the `arquitectura-skill` skill: no stories, CAs or
  tests. After that, **nothing is regenerated**: work always builds on what is there.
- Stories come from `docs/PA01_entregable1.md`: everything it asks for must be in the backlog. Those of the
  subtasks extension come from `docs/propuesta-subtareas.md`. The spec **does not get ahead**: it only grows with the stories of the current sprint.
- The rubric is covered across all the sprints. Whatever is still pending in the backlog is not a
  BLOQUEANTE, except in the sprint the human marks as the **last** one (`último sprint`).
- **Size:** 1 to 3 stories per sprint is the usual. By decision of the human (2026-12-29), sprints 3, 4 and
  5 are an exception: each one does a whole block of `docs/propuesta-subtareas.md`, with 5, 4 and 4
  stories. Do not propose splitting them.
- The human states the sprint number when launching each agent. If it is missing, the agent asks for
  it and stops.
- **`Ajuste`:** a one-off change requested by the human that does not alter the API's behaviour. It has
  no sprint number, CAs or new tests: the `desarrollador` makes it, the `qa-tester` reviews it and the
  human commits it. If it changes routes, fields, codes or messages, it is not an `Ajuste` and goes in
  through the spec. If a sprint is open, the `product-owner` records the `Ajuste` in
  `docs/sprints/sprint-NN.md` when the human requests it, without waiting for the closing.
- Work only on the sprint's stories; anything that comes up along the way goes to the backlog.
- Step 2 only starts with the sprint in state `Aprobado`, and step 4 with the spec in state
  `Aprobada`. The human always approves; the `product-owner` and the `arquitecto` only record it.

### Documents

| File | Contents |
|---|---|
| `docs/backlog.md` | All the `HU-xx` stories, with their `HU-xx-C1` criteria, priority and state |
| `docs/sprints/sprint-NN.md` | Brief for the sprint: goal, chosen stories, tasks and closing |
| `docs/spec.md` | **Single, cumulative** specification: it describes the whole API, not just the sprint |
| `docs/PA01_entregable1.md` | Assignment and rubric: origin of the stories. Nobody modifies it |
| `docs/propuesta-subtareas.md` | Subtasks extension approved by the human: origin of the stories of sprints 3 to 5. Only the human modifies it |

### Traceability

`HU-xx-C1` → `CA-xx` (spec) → `S1-T01` (task) → test → code.

- IDs (`HU`, `CA`, `RN`, `P`) are **never reused**. The first free one follows the highest in
  `docs/spec.md`, history included (for `HU`, in `docs/backlog.md`). If there is none, it is 01.
- Tasks are numbered per sprint: `S1-T01`, `S1-T02`…
- Each criterion of each story in the sprint has at least one CA.
- `docs/spec.md` is **edited**, not rewritten. Each sprint raises the version and adds a row to the
  history, with the **Nuevos**, **Modificados** and **Eliminados** CAs and the story they come from.

### Compatibility and changes

- **Regression:** from sprint 2 on, the tests of the CAs that the sprint neither modifies nor removes
  always stay green.
- If a story contradicts a `P-xx` or `RN-xx`, the old one is not deleted: it is marked as replaced and
  a new one is created, approved by the human.
- If a story changes something the rubric assesses, the human is warned before continuing.
- Every new field in `db/tareas.json` is optional, has a default value or includes a migration,
  and a CA checks that a file in the previous format loads.
- **A change in behaviour always enters through the spec, never directly through the code.**
- If the human decides a `P-xx` with a behaviour that no story covers, even if it only specifies a
  response the user sees, the `product-owner` also adds it to the backlog at that moment, without
  waiting for the closing.
- If step 7 or 8 finds a problem, go back to the agent responsible and repeat up to step 8.
- **KO or WARNING:** KO is whatever breaks a CA, can damage data or fails under reasonable use. A
  contrived case that affects none of that is a WARNING and does not reopen the spec. The
  `qa-tester`'s other reasons for KO (tests, mypy and mandatory rules) stay the same.
- The findings of a single audit are corrected together, in one change to the spec.
- If an already approved spec changes, the `arquitecto` returns it to `Borrador (sprint NN)` and raises
  its version; the `criticator` (`plan`) reviews it, the human approves it and work resumes from step 4.
- An error in a closed sprint enters the backlog with priority `Alta`; if it is urgent, a sprint is
  opened just for it. The closed sprint is not reopened.

### Definition of done

A story is finished only if it meets all of this; there are no half-finished stories:

- [ ] All its criteria have a CA, and all its CAs have a test.
- [ ] The full suite is green and `mypy app` reports no errors.
- [ ] The `qa-tester` reports no KO and the `criticator` no BLOQUEANTE.
- [ ] `README.md` describes the new behaviour.

Before closing the **last** sprint, `README.md` also has the installation and start instructions, which
AI assistant was used and two or three representative prompts. The human writes it and keeps the
prompts as the work goes on.

### Git

- Agents only read git (`status`, `diff`, `log`). Everything that modifies it, and pushes to GitHub,
  belongs to the human. Branches, commits and closing the sprint: `git-sprints` skill.
- Agents compare against the previous sprint's tag, `cierre-NN` (sprint 0's is `cierre-00`), so it is
  never moved or deleted.

## Workflow

It is **sequential and manual**: the human launches each agent and reviews its output before moving on
to the next. No agent launches another.

| Step | Agent | Reads | Produces | Exit condition |
|---|---|---|---|---|
| 0 | `product-owner` (`backlog`) | `docs/PA01_entregable1.md`, the human's ideas, backlog, spec | `docs/backlog.md` | There is at least one ready story, with no open questions |
| 1 | `product-owner` (`planificar`) | backlog, spec, previous sprint | `docs/backlog.md`, `docs/sprints/sprint-NN.md` | The human approves the goal and the stories |
| 2 | `arquitecto` | sprint, backlog, spec, `app/` | `docs/spec.md` and the sprint's "Tareas" section | The human reviews the spec |
| 3 | `criticator` (`plan`) | sprint, backlog, spec | report | The human resolves the findings and approves the spec |
| 4 | `tester` | spec, sprint, `tests/` | `tests/` | Sprint tests red and **regression green** |
| 5 | `desarrollador` | spec, sprint, `tests/` | `app/` | **All** tests pass (green phase) |
| 6 | `refactorizador` | `app/` files changed in the sprint | those files, typed and documented | Tests green and `mypy` without errors |
| 7 | `qa-tester` | spec, sprint, `app/`, `tests/` | OK / KO / WARNING report: sprint CAs, regression and PEP 8 | No KO. The human updates `README.md` before step 8 |
| 8 | `criticator` (`final`) | everything | report | No BLOQUEANTE |
| 9 | `product-owner` (`cerrar`) | reports from steps 7 and 8 | sprint closing and up-to-date backlog | The human merges the branch into `main` and tags it |

- Step 0 is mandatory if there are no ready stories; if there are, start at step 1. It can also be
  launched at any time to record ideas, without changing the open sprint.
- Agents do not share memory: they communicate through the files in `docs/`. The reports from steps 3,
  7 and 8 are not saved: the human passes them to the agent that needs them.
- On closing, the human decides which lessons from "Qué cambiar en el próximo sprint" move here.

### Write zones

Each agent writes **only** in its zone. Whatever is not in its row, it does not touch:

| Who | May write in |
|---|---|
| product-owner | `docs/backlog.md`, `docs/sprints/sprint-NN.md` (except the "Tareas" section) |
| arquitecto | `docs/spec.md`, "Tareas" section of `docs/sprints/sprint-NN.md`, `requirements.txt` |
| tester | `tests/` |
| desarrollador | `app/`, `requirements.txt`, `mypy.ini` |
| refactorizador | `app/` |
| qa-tester, criticator | nowhere |
| only the human | `README.md`, `scripts/`, `AGENTS.md`, `CLAUDE.md`, `.claude/` |

Before running the tests, each agent looks at `db/tareas.json`: if it holds tasks, it stops and warns
the human, because the tests could delete them.

## General rules

- Language: code (names) and documentation in Spanish, without accents or ñ in identifiers. Routes,
  JSON fields and the `Task` model are in English.
- Style: the code in `app/` follows the `estilo-codigo` skill, which is mandatory.
- When in doubt, **do not resolve it by inventing**. The `product-owner` asks the human, and the story is
  not ready until it is resolved. The `arquitecto` records it in section 9 of `docs/spec.md` with the
  simplest option as an assumption, and the human decides on approval. The others stop and say so.
- Do not modify a test to make it pass: if it seems incorrect, stop and explain it. A test only changes
  if its CA has changed first in the spec, and the `tester` is the one who changes it.
- When finished, each agent returns a short report: sprint, what it has created or changed and the
  result of the tests if it has run them. It takes nothing for granted that it has not checked.
