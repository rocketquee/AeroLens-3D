[Español](../06-roadmap.md) | [English](./06-roadmap.md)

# 06 — Development Roadmap

> [!NOTE]
> **Current status:** `▓░░░░` **Phase 0 completed.** The repository is ready to start **Phase 1 (F1 2026 Data Pipeline)**.

## Phase Summary & Definition of Done (DoD)

| Phase | Name | Status | Verifiable Exit Criterion (DoD) |
| :--- | :--- | :--- | :--- |
| **Phase 0** | Architecture foundation & documentation | `Completed` | Docs `01–06` consistent with no invented metrics; `fetch_telemetry.py` passes `py_compile` |
| **Phase 1** | F1 2026 data pipeline (`data-pipeline/`) | `Pending` | `.json` & `.parquet` for ≥ 2 drivers pass `validate_payload` (no `NaN`) + green unit tests |
| **Phase 2** | Tauri v2 shell, IPC & base 3D scene | `Pending` | `cargo tauri dev` opens native window, loads cached session, `ES \| EN` toggle (`i18n`) works & scrubber traverses the lap |
| **Phase 3** | GPU visualization & Pit Wall panel | `Pending` | Shaders respond to `speed`/`brake`/`aero_mode` without 60 Hz React re-renders; bilingual `ES \| EN` UI & `Real`/`Estimated` labels visible |
| **Phase 4** | Comparison (`Δt`), reports & installers | `Pending` | `Δt` comparison across 2 real laps, exported report & ≥ 1 `release` installer audited on iGPU |

---

<details>
<summary>Phase 0 — Architecture foundation and technical docs (Completed)</summary>

- [x] Define desktop MVP v1.0 scope & exclusions ([01-scope.md](./01-scope.md)).
- [x] Document desktop rationale, Mermaid diagrams & target budget ([02-architecture.md](./02-architecture.md)).
- [x] Strictly separate real 2026 telemetry from visual estimation ([03-physics-model.md](./03-physics-model.md)).
- [x] Define canonical JSON/Parquet schema & no-`NaN` rules ([04-data-schema.md](./04-data-schema.md)).
- [x] Document Tauri v2 packaging, OS paths & integrated GPU notes ([05-desktop-packaging.md](./05-desktop-packaging.md)).
- [x] Create `.gitignore`, `data-pipeline/requirements.txt`, `fetch_telemetry.py` skeleton & placeholders (`app/`, `src-tauri/`).

</details>

## Phase 1 — F1 2026 Data Pipeline (`Pending`)

**Goal:** download, clean, resample, validate, and export real 2026 laps to local JSON and Parquet artifacts.

- [ ] Create Python virtual environment and install `data-pipeline/requirements.txt` with pinned versions.
- [ ] Select the initial circuit and 2 comparable 2026 drivers available in FastF1.
- [ ] Implement local cache (`configure_cache`) and download (`load_fastest_lap_telemetry`).
- [ ] Implement cleanup and uniform resampling (`clean_telemetry`, `resample_telemetry`: linear for continuous; *nearest*/*previous* for `gear` and `brake`).
- [ ] Implement documented `aero_mode` heuristic (`infer_aero_mode`).
- [ ] Implement non-nullable columnar export (`export_parquet`) and verify `export_json` (`allow_nan=False`).
- [ ] Add validation unit tests (rejecting `NaN`, non-binary `brake`, non-uniform `t`, and decreasing `dist`).

**DoD:** valid `.json` and `.parquet` artifacts for ≥ 2 drivers from the same circuit/session, `validate_payload` at 100%, green local tests, and `fastf1_cache/` ignored by Git.

## Phase 2 — Tauri v2 Shell, Local IPC & Base 3D Engine (`Pending`)

**Goal:** boot the desktop app in development, read local artifacts from Rust, and render the base 3D scene.

- [ ] Initialize `app/` (React + TypeScript + Tailwind CSS + Vite + Three.js).
- [ ] Initialize `src-tauri/` via `cargo tauri init` (or equivalent CLI) and configure `tauri.conf.json`.
- [ ] Implement typed Rust IPC commands with strict validation (native picker, JSON/Parquet import, cache listing, and lap load).
- [ ] Integrate a lightweight `.glb` model under `app/public/models/` with orbit camera and iGPU-friendly lighting.
- [ ] Implement frame-by-frame scrubber (`play`/`pause`, seek by `t` and `dist`).
- [ ] Set up `react-i18next` (`i18n`) with local `es`/`en` dictionaries and a dynamic `ES | EN` toggle in the top bar.

**DoD:** `cargo tauri dev` opens the native window, imports a real file with no web server, reopens cached sessions, live-toggles `ES | EN`, and scrubs the lap cleanly.

## Phase 3 — GPU Aero Visualization & Pit Wall Panel (`Pending`)

**Goal:** build reactive GLSL shaders and telemetry UI with explicit `Real` vs. `Estimated` labeling.

- [ ] Write GLSL shaders for instanced streamlines/particles reacting to `speed`, `brake`, and `aero_mode`.
- [ ] Add normalized relative pressure maps across wings/floor/diffuser.
- [ ] Add active aero toggle (`straight` vs. `corner`) with manual override or heuristic playback.
- [ ] Build the Pit Wall side panel (`Speed`, `RPM`, `Gear`, `Throttle`, `Brake`, aero state) with `Real` / `Estimated` labels wired to `react-i18next` (controls, aerodynamic modes, and scientific honesty notices).
- [ ] Implement quality profiles (`Low`, `Balanced`, `High`) and background render pause.

**DoD:** immediate GPU visual response to `speed`, `brake`, and `aero_mode` without 60 Hz React re-renders; live `ES | EN` switching without reload; render paused when minimized.

## Phase 4 — Comparison Mode (`Δt`), Reports & Packaging (`Pending`)

**Goal:** enable two-lap comparison, local report export, and audited native installers.

- [ ] Support loading 2 drivers/laps at the same circuit with distance-aligned `Δt` calculation.
- [ ] Implement local summary report export (JSON/CSV) via Rust IPC.
- [ ] Run a real performance audit (FPS, frame time, memory) on an integrated-GPU laptop and record measured results.
- [ ] Build `release` installers (`cargo tauri build`) on the host OS and validate CI workflows for Windows, macOS, and Linux.
- [ ] Finalize usage docs, real screenshots, and `.glb` asset licensing credits.

**DoD:** consistent `Δt` comparison across 2 real laps, reproducible exported report on disk, and a `release` installer running offline with documented real measurements.
