[Español](./README.md) | [English](./README.en.md)

# AeroLens Desktop

![Tauri v2](https://img.shields.io/badge/Tauri-v2-24C8D8?style=flat-square&logo=tauri&logoColor=white)
![Rust](https://img.shields.io/badge/Rust-IPC%20%26%20IO-000000?style=flat-square&logo=rust&logoColor=white)
![React](https://img.shields.io/badge/React-18+-61DAFB?style=flat-square&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5+-3178C6?style=flat-square&logo=typescript&logoColor=white)
![Three.js](https://img.shields.io/badge/Three.js-GLSL%20Shaders-000000?style=flat-square&logo=three.js&logoColor=white)
![Python](https://img.shields.io/badge/Python-FastF1%20%7C%20PyArrow-3776AB?style=flat-square&logo=python&logoColor=white)
![F1 2026](https://img.shields.io/badge/F1-2026%20Active%20Aero-E10600?style=flat-square)

Native cross-platform desktop application styled like a wind tunnel to visualize the estimated aerodynamic behavior of a Formula 1 car driven by real 2026 season telemetry (50/50 ICE/electric split and active straight/corner aerodynamics).  
Built as an installable *offline-first* desktop app with direct local disk access, session caching, report export, and GPU-accelerated 3D rendering.

## Architecture Quick Look

```mermaid
flowchart LR
    PY["Python / FastF1\n(data-pipeline/)"] --> DATA["Local JSON & Parquet\n(validated, no NaN)"]
    DATA --> RUST["Tauri v2 / Rust IPC\n(src-tauri/ + OS cache)"]
    RUST --> UI["React + Three.js / GLSL\n(app/ · 60 FPS target)"]

    classDef py fill:#1d4ed8,stroke:#1e3a8a,color:#ffffff;
    classDef data fill:#0f766e,stroke:#115e59,color:#ffffff;
    classDef rust fill:#b45309,stroke:#78350f,color:#ffffff;
    classDef ui fill:#6d28d9,stroke:#4c1d95,color:#ffffff;

    class PY py;
    class DATA data;
    class RUST rust;
    class UI ui;
```

## Project Progress

**Current progress:** `▓░░░░` **1 / 5 phases completed (Phase 0)**

| Phase | Name | Status | Key Deliverable |
| :--- | :--- | :--- | :--- |
| **Phase 0** | Architecture foundation and technical docs | `Completed` | Docs `01–06`, schema & Python skeleton |
| **Phase 1** | F1 2026 data pipeline (`data-pipeline/`) | `Pending` | `.json` & `.parquet` artifacts (no `NaN`) |
| **Phase 2** | Tauri v2 shell, local IPC & base 3D engine (`src-tauri/` + `app/`) | `Pending` | Native window, local load & scrubber |
| **Phase 3** | GPU aero visualization & Pit Wall panel | `Pending` | GLSL shaders, relative maps & aero toggle |
| **Phase 4** | Comparison mode (`Δt`), reports & packaging | `Pending` | 2-driver delta & `release` installers |

## Target Platforms & Stack

| Operating System | Target Installers | WebView Graphics Backend |
| :--- | :--- | :--- |
| **Windows** (x64 / ARM64) | `.msi`, `.exe` (NSIS) | WebView2 (ANGLE / D3D11–D3D12) |
| **macOS** (Apple Silicon / Intel) | `.dmg`, `.app` | WKWebView (Metal) |
| **Linux** (x64) | `.AppImage`, `.deb` | WebKitGTK (EGL / Mesa) |

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Native shell & IPC** | **Tauri v2 (Rust)** | Native window, disk access, JSON/Parquet IO, local cache & packaging |
| **UI & 3D engine** | **React, TypeScript, Tailwind CSS, Three.js / GLSL** | Pit Wall panel, frame-by-frame scrubber, 3D scene & GPU streamlines |
| **Data pipeline** | **Python (`fastf1`, `pandas`, `numpy`, `pyarrow`)** | Download, cleanup, uniform resampling, validation & local export |

> [!NOTE]
> In Phase 0, `src-tauri/` only contains `.gitkeep` because Tauri v2 has not been initialized yet. See [docs/en/05-desktop-packaging.md](./docs/en/05-desktop-packaging.md) for the exact initialization procedure.

## Documentation Map

| Document | Core Content |
| :--- | :--- |
| [01-scope.md](./docs/en/01-scope.md) | Desktop MVP v1.0 scope, FR/NFR & out-of-scope items |
| [02-architecture.md](./docs/en/02-architecture.md) | Desktop rationale, Mermaid diagrams & target performance budget |
| [03-physics-model.md](./docs/en/03-physics-model.md) | Strict boundary between real 2026 telemetry & visual estimation |
| [04-data-schema.md](./docs/en/04-data-schema.md) | Canonical JSON/Parquet contract, units & no-`NaN` rules |
| [05-desktop-packaging.md](./docs/en/05-desktop-packaging.md) | `dev`/`release` profiles, user paths & integrated GPU notes |
| [06-roadmap.md](./docs/en/06-roadmap.md) | Phases 0–4 with checklists & *Definition of Done* (DoD) |
| [fetch_telemetry.py](./data-pipeline/fetch_telemetry.py) | Modular Python skeleton with `validate_payload` & `TODO(Fase 1)` |

> [!IMPORTANT]
> **Scientific honesty:** real F1 aerodynamic maps ($C_L$, $C_D$, $C_p$, aero balance) are confidential. AeroLens Desktop strictly separates **real measured telemetry** (speed, RPM, gear, throttle, brake, lap times) from **physical and visual estimation** (streamlines, relative pressure maps, and `aero_mode` heuristic). Full details in [docs/en/03-physics-model.md](./docs/en/03-physics-model.md).

<details>
<summary>Repository structure</summary>

```text
AeroLens Desktop/
├── README.md
├── README.en.md
├── .gitignore
├── docs/
│   ├── 01-scope.md
│   ├── 02-architecture.md
│   ├── 03-physics-model.md
│   ├── 04-data-schema.md
│   ├── 05-desktop-packaging.md
│   ├── 06-roadmap.md
│   └── en/
│       ├── 01-scope.md
│       ├── 02-architecture.md
│       ├── 03-physics-model.md
│       ├── 04-data-schema.md
│       ├── 05-desktop-packaging.md
│       └── 06-roadmap.md
├── data-pipeline/
│   ├── requirements.txt
│   └── fetch_telemetry.py
├── app/
│   ├── public/models/.gitkeep
│   └── src/.gitkeep
└── src-tauri/
    └── .gitkeep
```

</details>

<details>
<summary>Quick Tauri v2 initialization commands (Phase 2)</summary>

```bash
# Option A: Cargo CLI
cargo install tauri-cli --version "^2" --locked
cargo tauri init

# Option B: npx CLI
npx @tauri-apps/cli@latest init
```

See the recommended `tauri.conf.json` settings in [docs/en/05-desktop-packaging.md](./docs/en/05-desktop-packaging.md).

</details>
