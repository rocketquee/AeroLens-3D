[Español](../01-scope.md) | [English](./01-scope.md)

# 01 — Scope & MVP v1.0

**AeroLens Desktop** is a native cross-platform desktop application (Windows, macOS, and Linux) for inspecting real **2026** Formula 1 telemetry —50/50 ICE/electric split and active aerodynamics (straight / low-drag vs. corner / high-downforce mode)— inside an interactive wind-tunnel-style 3D scene.

**Audience:** motorsport simulation/software engineers, technical recruiters, and the open-source community.

> [!IMPORTANT]
> **Offline-first desktop application:** AeroLens Desktop is **not** a website and does not rely on a remote backend. Import, 3D visualization, and report export all run locally on JSON and Parquet artifacts.

## MVP v1.0 vs. Out of Scope

| Included in MVP v1.0 | Out of Scope in v1.0 |
| :--- | :--- |
| Local import of **JSON and Parquet** via native file picker & Tauri IPC | Website or browser deployment (no Vercel / GitHub Pages) |
| Persistent local cache under standard OS user directories | Web server, remote API, user accounts, or cloud sync |
| **Comparison mode** (2 drivers/laps at the same circuit with `Δt`) | **Full real-time CFD** (Navier-Stokes / RANS / LES) |
| 3D scene (lightweight `.glb`, orbit camera, GPU streamlines driven by `speed` and `brake`) | Bundled download of all 24 rounds of 2026 by default |
| Active aero toggle (`straight` vs. `corner`) & frame-by-frame scrubber | Collision physics, damage, deformable suspension, or tire thermal model |
| Pit Wall side panel (`Speed`, `RPM`, `Gear`, `Throttle`, `Brake`, `Δt`) | Confidential internal telemetry (battery SoC, MGU-K, real $C_L$/$C_D$ maps) |
| Local summary report export for session/comparison (JSON or CSV) | External plugins or live trackside streaming |
| **Dynamic language toggle (`ES \| EN`)** in top bar (`react-i18next`) | Remote machine translation or cloud language packs |

> [!WARNING]
> **Key exclusions:** this project does not claim to run real CFD or deliver cloud services. Its engineering value lies in local pipeline rigor, clear separation between real and estimated data, and smooth performance on standard laptops.

## Functional Requirements (FR)

| ID | Requirement | Priority |
| :--- | :--- | :--- |
| `FR-01` | Open and import local `.json` and `.parquet` files with strict schema validation prior to scene load. | High |
| `FR-02` | Manage a local disk cache to list and reopen previously imported sessions. | High |
| `FR-03` | Play back a lap frame by frame with scrubber controls (`t`, `dist`, playback speed). | High |
| `FR-04` | Render GPU streamlines and relative pressure maps reacting to `speed`, `brake`, and `aero_mode`. | High |
| `FR-05` | Toggle between active aero modes `straight` (low drag) and `corner` (high downforce). | High |
| `FR-06` | Compare two laps from the same circuit showing `Δt` and distance-aligned traces. | Medium |
| `FR-07` | Export a local summary report (lap/comparison data and physics assumptions) to disk. | Medium |
| `FR-08` | Provide a dynamic language toggle (`ES \| EN`) in the top bar using `react-i18next` (`i18n`) to live-translate the *Pit Wall* panel, controls, aerodynamic modes, and scientific honesty notices. | Medium |

## Non-Functional Requirements (NFR)

| ID | Category | Target Criterion (to be audited in Phases 2–4) |
| :--- | :--- | :--- |
| `NFR-01` | Performance | Target of stable **60 FPS** on integrated-GPU laptops under the `Balanced` profile (no benchmarks yet). |
| `NFR-02` | Offline operation | Import, visualization, and export work 100% offline once artifacts are on disk. |
| `NFR-03` | Data integrity | Strict rejection of `NaN`, `Infinity`, nulls, or non-uniform sampling; never silently impute at runtime. |
| `NFR-04` | Visual honesty | Explicit UI labels distinguishing measured channels (`Real`) from estimated outputs (`Estimated`). |
| `NFR-05` | Portability | Native installable bundles for Windows (`.msi`/`.exe`), macOS (`.dmg`/`.app`), and Linux (`.AppImage`/`.deb`). |
| `NFR-06` | Power efficiency | Pause the 3D render loop when the window is minimized or unfocused. |

<details>
<summary>Portfolio success criteria</summary>

1. Demonstrate clean architecture across three explicit boundaries: offline ingestion (`Python`), native IO/validation (`Rust / Tauri v2`), and GPU visualization (`Three.js / GLSL`).
2. Prove strict quality control over real data (no-`NaN` schema and proper resampling for continuous vs. discrete signals).
3. Transparently document what is measured versus visually approximated, avoiding unsupported aerodynamic claims.

</details>
