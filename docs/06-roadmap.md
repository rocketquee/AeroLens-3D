[Español](./06-roadmap.md) | [English](./en/06-roadmap.md)

# 06 — Roadmap de Desarrollo

> [!NOTE]
> **Estado actual:** `▓░░░░` **Fase 0 completada.** El repositorio está listo para iniciar la **Fase 1 (Pipeline de Datos F1 2026)**.

## Resumen de fases y Definition of Done (DoD)

| Fase | Nombre | Estado | Criterio verificable de cierre (DoD) |
| :--- | :--- | :--- | :--- |
| **Fase 0** | Fundación de arquitectura y documentación | `Completada` | Docs `01–06` coherentes sin métricas inventadas; `fetch_telemetry.py` pasa `py_compile` |
| **Fase 1** | Pipeline de datos F1 2026 (`data-pipeline/`) | `Pendiente` | `.json` y `.parquet` de ≥ 2 pilotos pasan `validate_payload` sin `NaN` + tests unitarios verdes |
| **Fase 2** | Shell Tauri v2, IPC y escena 3D base | `Pendiente` | `cargo tauri dev` abre ventana nativa, carga sesión local desde caché, selector `ES \| EN` (`i18n`) operativo y *scrubber* recorre la vuelta |
| **Fase 3** | Visualización GPU y panel Pit Wall | `Pendiente` | Shaders responden a `speed`/`brake`/`aero_mode` sin re-renders a 60 Hz; UI bilingüe `ES \| EN` y etiquetas `Real`/`Estimado` visibles |
| **Fase 4** | Comparativa (`Δt`), reportes e instaladores | `Pendiente` | Comparativa `Δt` entre 2 vueltas reales, reporte exportado y ≥ 1 instalador `release` auditado en iGPU |

---

<details>
<summary>Fase 0 — Fundación de arquitectura y documentación técnica (Completada)</summary>

- [x] Definir alcance MVP v1.0 de escritorio y exclusiones ([01-scope.md](./01-scope.md)).
- [x] Documentar justificación de escritorio, diagramas Mermaid y presupuesto objetivo ([02-architecture.md](./02-architecture.md)).
- [x] Separar estrictamente telemetría real 2026 y estimación física/visual ([03-physics-model.md](./03-physics-model.md)).
- [x] Definir esquema canónico JSON/Parquet y validaciones sin `NaN` ([04-data-schema.md](./04-data-schema.md)).
- [x] Documentar empaquetado Tauri v2, rutas de usuario y GPU integrada ([05-desktop-packaging.md](./05-desktop-packaging.md)).
- [x] Crear `.gitignore`, `data-pipeline/requirements.txt`, esqueleto `fetch_telemetry.py` y placeholders (`app/`, `src-tauri/`).

</details>

## Fase 1 — Pipeline de datos F1 2026 (`Pendiente`)

**Objetivo:** descargar, limpiar, remuestrear, validar y exportar vueltas reales de 2026 a artefactos locales JSON y Parquet.

- [ ] Crear entorno virtual Python e instalar dependencias de `data-pipeline/requirements.txt` fijando versiones exactas.
- [ ] Seleccionar el circuito inicial y 2 pilotos comparables de 2026 con datos disponibles en FastF1.
- [ ] Implementar caché local (`configure_cache`) y descarga (`load_fastest_lap_telemetry`).
- [ ] Implementar limpieza y remuestreo uniforme (`clean_telemetry`, `resample_telemetry`: lineal para continuas; *nearest*/*previous* para `gear` y `brake`).
- [ ] Implementar heurística documentada de `aero_mode` (`infer_aero_mode`).
- [ ] Implementar exportación columnar no-nula (`export_parquet`) y verificar `export_json` (`allow_nan=False`).
- [ ] Añadir pruebas unitarias de validación (rechazo de `NaN`, `brake` no binario, `t` no uniforme y `dist` decreciente).

**DoD:** artefactos `.json` y `.parquet` válidos para ≥ 2 pilotos de un mismo circuito/sesión, `validate_payload` al 100%, tests locales verdes y `fastf1_cache/` fuera de Git.

## Fase 2 — Shell Tauri v2, IPC local y motor 3D base (`Pendiente`)

**Objetivo:** levantar la app de escritorio en desarrollo, leer artefactos locales desde Rust y renderizar la escena 3D base.

- [ ] Inicializar `app/` (React + TypeScript + Tailwind CSS + Vite + Three.js).
- [ ] Inicializar `src-tauri/` con `cargo tauri init` (o CLI equivalente) y configurar `tauri.conf.json`.
- [ ] Implementar comandos Rust IPC con validación estricta (selector nativo, importación JSON/Parquet, listado de caché y carga de vuelta).
- [ ] Integrar modelo `.glb` ligero en `app/public/models/` con cámara orbital e iluminación apta para iGPU.
- [ ] Implementar *scrubber* cuadro por cuadro (`play`/`pause`, seek por `t` y `dist`).
- [ ] Configurar `react-i18next` (`i18n`) con diccionarios locales `es`/`en` y selector dinámico `ES | EN` en la barra superior.

**DoD:** `cargo tauri dev` abre la ventana nativa, importa un archivo real sin servidor web, reabre sesiones desde caché, alterna `ES | EN` en vivo y recorre la vuelta sin errores.

## Fase 3 — Visualización aerodinámica en GPU y panel Pit Wall (`Pendiente`)

**Objetivo:** implementar los shaders GLSL reactivos y la interfaz de telemetría con distinción clara `Real` vs. `Estimado`.

- [ ] Escribir shaders GLSL para *streamlines*/partículas instanciadas reactivas a `speed`, `brake` y `aero_mode`.
- [ ] Añadir mapas de presión relativos normalizados sobre alerones/piso/difusor.
- [ ] Incorporar toggle de modo aerodinámico activo (`straight` vs. `corner`) con override manual o lectura heurística.
- [ ] Construir panel lateral estilo Pit Wall (`Speed`, `RPM`, `Gear`, `Throttle`, `Brake`, estado aero) con etiquetas `Real` / `Estimado` y textos conectados a `react-i18next` (controles, modos aerodinámicos y avisos de honestidad científica).
- [ ] Implementar perfiles de calidad (`Low`, `Balanced`, `High`) y pausa del render en segundo plano.

**DoD:** respuesta visual inmediata en GPU ante cambios de `speed`, `brake` y `aero_mode` sin re-renders de React a 60 Hz; cambio en vivo `ES | EN` sin recargar la app; render en pausa al minimizar la ventana.

## Fase 4 — Modo comparativa (`Δt`), reportes y empaquetado (`Pendiente`)

**Objetivo:** habilitar comparativa de 2 vueltas, exportación local de reportes y generación de instaladores nativos auditados.

- [ ] Soportar carga simultánea de 2 pilotos/vueltas del mismo circuito y cálculo sincronizado de `Δt` por distancia.
- [ ] Implementar exportación local de reporte resumen (JSON/CSV) vía IPC de Rust.
- [ ] Ejecutar auditoría real de rendimiento (FPS, frame time, memoria) en laptop con GPU integrada y documentar resultados medidos.
- [ ] Generar instaladores `release` (`cargo tauri build`) en plataforma anfitriona y validar pipeline CI para Windows, macOS y Linux.
- [ ] Completar documentación final de uso, capturas reales y licencias de assets `.glb`.

**DoD:** comparativa `Δt` consistente entre 2 vueltas reales, reporte reproducible en disco e instalador `release` funcionando offline con mediciones reales documentadas.
