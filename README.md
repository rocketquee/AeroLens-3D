[Español](./README.md) | [English](./README.en.md)

# AeroLens Desktop

![Tauri v2](https://img.shields.io/badge/Tauri-v2-24C8D8?style=flat-square&logo=tauri&logoColor=white)
![Rust](https://img.shields.io/badge/Rust-IPC%20%26%20IO-000000?style=flat-square&logo=rust&logoColor=white)
![React](https://img.shields.io/badge/React-18+-61DAFB?style=flat-square&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5+-3178C6?style=flat-square&logo=typescript&logoColor=white)
![Three.js](https://img.shields.io/badge/Three.js-GLSL%20Shaders-000000?style=flat-square&logo=three.js&logoColor=white)
![Python](https://img.shields.io/badge/Python-FastF1%20%7C%20PyArrow-3776AB?style=flat-square&logo=python&logoColor=white)
![F1 2026](https://img.shields.io/badge/F1-2026%20Aero%20Activa-E10600?style=flat-square)

Aplicación de escritorio nativa multiplataforma estilo túnel de viento para visualizar el comportamiento aerodinámico estimado de un monoplaza de Fórmula 1 a partir de telemetría real de la temporada 2026 (reparto 50/50 ICE/eléctrico y aerodinámica activa recta/curva).  
Diseñada como aplicación instalable *offline-first* con acceso directo a disco local, cachés de sesiones, exportación de reportes y renderizado 3D en GPU.

## Vista rápida de arquitectura

```mermaid
flowchart LR
    PY["Python / FastF1\n(data-pipeline/)"] --> DATA["JSON y Parquet Local\n(validado sin NaN)"]
    DATA --> RUST["Tauri v2 / Rust IPC\n(src-tauri/ + caché SO)"]
    RUST --> UI["React + Three.js / GLSL\n(app/ · meta 60 FPS)"]

    classDef py fill:#1d4ed8,stroke:#1e3a8a,color:#ffffff;
    classDef data fill:#0f766e,stroke:#115e59,color:#ffffff;
    classDef rust fill:#b45309,stroke:#78350f,color:#ffffff;
    classDef ui fill:#6d28d9,stroke:#4c1d95,color:#ffffff;

    class PY py;
    class DATA data;
    class RUST rust;
    class UI ui;
```

## Progreso del proyecto

**Progreso actual:** `▓░░░░` **1 / 5 fases completadas (Fase 0)**

| Fase | Nombre | Estado | Entregable clave |
| :--- | :--- | :--- | :--- |
| **Fase 0** | Fundación de arquitectura y documentación técnica | `Completada` | Docs `01–06`, esquema y esqueleto Python |
| **Fase 1** | Pipeline de datos F1 2026 (`data-pipeline/`) | `Pendiente` | Artefactos `.json` y `.parquet` sin `NaN` |
| **Fase 2** | Shell Tauri v2, IPC local y motor 3D base (`src-tauri/` + `app/`) | `Pendiente` | Ventana nativa, carga local y *scrubber* |
| **Fase 3** | Visualización aerodinámica en GPU y panel Pit Wall | `Pendiente` | Shaders GLSL, mapas relativos y toggle aero |
| **Fase 4** | Modo comparativa (`Δt`), reportes y empaquetado | `Pendiente` | Comparativa 2 pilotos e instaladores `release` |

## Plataformas objetivo y stack

| Sistema operativo | Instaladores objetivo | Backend gráfico WebView |
| :--- | :--- | :--- |
| **Windows** (x64 / ARM64) | `.msi`, `.exe` (NSIS) | WebView2 (ANGLE / D3D11–D3D12) |
| **macOS** (Apple Silicon / Intel) | `.dmg`, `.app` | WKWebView (Metal) |
| **Linux** (x64) | `.AppImage`, `.deb` | WebKitGTK (EGL / Mesa) |

| Capa | Tecnología | Propósito |
| :--- | :--- | :--- |
| **Shell nativo e IPC** | **Tauri v2 (Rust)** | Ventana nativa, acceso a disco, lectura JSON/Parquet, caché local y empaquetado |
| **Interfaz y motor 3D** | **React, TypeScript, Tailwind CSS, Three.js / GLSL** | Panel Pit Wall, *scrubber* cuadro por cuadro, escena 3D y *streamlines* en GPU |
| **Pipeline de datos** | **Python (`fastf1`, `pandas`, `numpy`, `pyarrow`)** | Descarga, limpieza, remuestreo uniforme, validación y exportación local |

> [!NOTE]
> En Fase 0, `src-tauri/` contiene solo `.gitkeep` porque Tauri v2 aún no ha sido inicializado. El procedimiento exacto está en [docs/05-desktop-packaging.md](./docs/05-desktop-packaging.md).

## Mapa de documentación

| Documento | Contenido principal |
| :--- | :--- |
| [01-scope.md](./docs/01-scope.md) | Alcance MVP v1.0 de escritorio, RF/RNF y exclusiones |
| [02-architecture.md](./docs/02-architecture.md) | Justificación de escritorio, diagramas Mermaid y presupuesto objetivo |
| [03-physics-model.md](./docs/03-physics-model.md) | Frontera estricta entre telemetría real 2026 y estimación visual |
| [04-data-schema.md](./docs/04-data-schema.md) | Contrato canónico JSON/Parquet, unidades y reglas sin `NaN` |
| [05-desktop-packaging.md](./docs/05-desktop-packaging.md) | Perfiles `dev`/`release`, rutas de usuario y GPU integrada |
| [06-roadmap.md](./docs/06-roadmap.md) | Fases 0–4 con checklists y *Definition of Done* (DoD) |
| [fetch_telemetry.py](./data-pipeline/fetch_telemetry.py) | Esqueleto modular Python con `validate_payload` y `TODO(Fase 1)` |

> [!IMPORTANT]
> **Honestidad científica:** los mapas aerodinámicos reales de los equipos de F1 ($C_L$, $C_D$, $C_p$, balance aerodinámico) son confidenciales. AeroLens Desktop separa estrictamente la **telemetría real medida** (velocidad, RPM, marcha, acelerador, freno y tiempos) de la **estimación física y visual** (*streamlines*, mapas relativos de presión y heurística de `aero_mode`). Detalle completo en [docs/03-physics-model.md](./docs/03-physics-model.md).

<details>
<summary>Estructura del repositorio</summary>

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
<summary>Comandos rápidos de inicialización Tauri v2 (Fase 2)</summary>

```bash
# Opción A: CLI de Cargo
cargo install tauri-cli --version "^2" --locked
cargo tauri init

# Opción B: CLI vía npx
npx @tauri-apps/cli@latest init
```

Consulta la configuración recomendada de `tauri.conf.json` en [docs/05-desktop-packaging.md](./docs/05-desktop-packaging.md).

</details>
