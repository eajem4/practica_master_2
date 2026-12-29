# SPEC — Gestor de tareas

**Versión:** 0.0
**Estado:** Borrador
**Última actualización:** 2026-12-29

## 1. Objetivo

_Sin rellenar._

## 2. Alcance

### Incluido

_Sin rellenar._

### Fuera de alcance

_Sin rellenar._

## 3. Glosario

| Término | Definición |
|---------|------------|

## 4. Modelo de datos

_Sin rellenar._

### Esquemas de la API

| Esquema | Uso | Campos |
|---------|-----|--------|

## 5. Contrato de la API

_Sin rellenar._

## 6. Reglas de negocio

_Sin rellenar._

## 7. Criterios de aceptación

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|

## 8. Requisitos no funcionales

- Interfaz de pruebas, en `app/storage.py`:
  - `storage.RUTA_DB`: ruta del fichero de datos (`db/tareas.json`).
  - `storage.reset()`: reinicia el estado. Las pruebas la usan para empezar
    desde cero.
  - `storage.cargar()`: carga los datos desde `storage.RUTA_DB`. Las pruebas la
    usan para comprobar la carga inicial.

## 9. Preguntas abiertas

_Sin rellenar._

## 10. Historial de cambios

| Versión | Fecha | Cambio | CA afectados |
|---------|-------|--------|--------------|
| 0.0 | 2026-12-29 | Plantilla sin rellenar (sprint 0) | — |
