---
name: spec-template
description: Template and rules for writing or updating docs/spec.md in Python/FastAPI projects that follow SDD with manual launches, adding input files to agents when appropriate. Use it whenever a new feature has to be specified, an existing one modified, or acceptance criteria written before implementing.
---

# Spec Template (SDD · FastAPI)

The spec is the project's **single source of truth**. The desarrollador implements what it says and the qa-tester audits against it.
Golden rule: **a change always enters through the spec, never through the code.**

## Language

These instructions are in English, but **the spec is written in Spanish**. The section titles, table headers and states of the template below are fixed words that the agents look for: use them exactly as they are, never translated.

## When to use this skill

- A new feature has to be defined.
- A requirement changes (before touching code).
- The current spec is incomplete or ambiguous and has to be normalised.

## Process

1. **Read the context**: `docs/spec.md` if it exists, `AGENTS.md` / `CLAUDE.md` and the stories of the current sprint. Specify only those.
2. **Detect gaps**: if information that changes the contract is missing (fields, validations, error codes, permissions, persistence), **do not invent requirements**.
   - Record the question in the *Preguntas abiertas* section as an unchecked `P-xx`, with the simplest option chosen as an assumption. The CA that depends on it cites that `P-xx`.
   - If the question prevents you from writing the contract, do not write the CA: ask the human.
3. **Write or update** `docs/spec.md` following the template below, without omitting sections (if one does not apply, write `N/A`). If it already has content, edit only what changes.
4. **Update the change history** at the end of the spec.
5. **Go through the final checklist** before considering the spec closed.

## Writing rules

- Describe **what** the system must do, not **how** to implement it. No code, internal function names or folder structure (unless it is a requirement).
- What is part of the contract and must be exact: routes, HTTP methods, field names and types, whether they are mandatory, default values, restrictions, status codes and error bodies.
- Field names are in `snake_case` and match those in the JSON exactly.
- Use **DEBE** for what is mandatory and **PUEDE** for what is optional. Avoid "debería", "normalmente", "rápido", "etc.".
- Each **acceptance criterion**:
  - has a unique, stable ID: `CA-01`, `CA-02`… (a removed ID is never reused);
  - is **atomic** (a single behaviour) and **verifiable** with a single pytest test;
  - uses the *Dado / Cuando / Entonces* format with concrete values.
- Cover the happy paths **and** the error cases (validation 422, not found 404, conflict 409, etc.).
- What will not be done is written explicitly in *Fuera de alcance*.

## Template for `docs/spec.md`

````markdown
# SPEC — <Nombre del proyecto / funcionalidad>

**Versión:** 1.0
**Estado:** Borrador | Aprobada
**Última actualización:** AAAA-MM-DD

## 1. Objetivo
Qué problema resuelve y para quién, en 2-4 frases.

## 2. Alcance
### Incluido
- ...
### Fuera de alcance
- ...

## 3. Glosario
| Término | Definición |
|---------|------------|
| ... | ... |

## 4. Modelo de datos
### <Entidad>
| Campo | Tipo | Obligatorio | Por defecto | Restricciones | Descripción |
|-------|------|-------------|-------------|---------------|-------------|
| id | int | Sí (generado) | — | > 0, único | Identificador |
| name | str | Sí | — | 1-100 caracteres | Nombre |
| price | float | Sí | — | > 0 | Precio en euros |
| stock | int | No | 0 | ≥ 0 | Unidades disponibles |

### Esquemas de la API
| Esquema | Uso | Campos |
|---------|-----|--------|
| `<Entidad>Create` | Entrada en POST | name, price, stock |
| `<Entidad>Update` | Entrada en PATCH | todos opcionales |
| `<Entidad>Read` | Salida | id, name, price, stock |

## 5. Contrato de la API
### 5.1 `POST /items` — Crear item
- **Entrada:** `ItemCreate`
- **Respuesta OK:** `201 Created` → `ItemRead`
- **Errores:**
  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | Validación fallida | Formato estándar de FastAPI |
  | 409 | Ya existe un item con ese `name` | `{"detail": "Item already exists"}` |

### 5.2 `GET /items/{item_id}` — Obtener item
...

## 6. Reglas de negocio
- **RN-01:** ...
- **RN-02:** ...

## 7. Criterios de aceptación
| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-01 | POST /items | no existe ningún item | envío `{"name": "Teclado", "price": 25.5}` | recibo 201 y el cuerpo contiene `id`, `name="Teclado"`, `price=25.5`, `stock=0` |
| CA-02 | POST /items | — | envío `{"name": "", "price": 25.5}` | recibo 422 |
| CA-03 | POST /items · RN-01 | existe un item con `name="Teclado"` | envío otro con `name="Teclado"` | recibo 409 con `{"detail": "Item already exists"}` |

## 8. Requisitos no funcionales
- Persistencia: <en memoria / SQLite / ...>
- Autenticación: <N/A / ...>
- Otros: ...

## 9. Preguntas abiertas
- [ ] ...

## 10. Historial de cambios
| Versión | Fecha | Cambio | CA afectados |
|---------|-------|--------|--------------|
| 1.0 | AAAA-MM-DD | Versión inicial | CA-01…CA-03 |
````

## Checklist before closing the spec

- [ ] All sections exist (with `N/A` if they do not apply).
- [ ] Each endpoint has a method, route, input, OK response with its code, and an error table.
- [ ] Each field has a type, whether it is mandatory, a default value and restrictions.
- [ ] Each endpoint and each business rule is covered by at least one CA.
- [ ] There are CAs for the error cases, not only for the happy path.
- [ ] Each CA is atomic, uses concrete values and can be verified with a single test.
- [ ] There are no vague terms ("rápido", "adecuado", "etc.", "debería").
- [ ] There are no implementation details that are not part of the contract.
- [ ] Unresolved questions are in *Preguntas abiertas*, with the assumption chosen, and the CAs that depend on them cite them.
- [ ] The change history is up to date and the IDs of removed CAs have not been reused.
