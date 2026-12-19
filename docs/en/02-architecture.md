[Español](../02-architecture.md) | [English](./02-architecture.md)

# 02 — Technical Architecture

> [!IMPORTANT]
> **Platform decision:** AeroLens Desktop is built with **Tauri v2 (Rust)** + **`app/`** (React, TypeScript, Tailwind CSS, Three.js / GLSL) + **`data-pipeline/`** (offline Python). There is no web server, remote backend, or cloud account system.

## Why Desktop (and What Is Left Out)

| Technical Reason | Advantage Over a Web App |
| :--- | :--- |
| **Direct local disk access** | Native JSON/Parquet reads with no upload limits, CORS issues, or `IndexedDB` / `localStorage` quotas. |
| **Large session caches** | Clean persistence under OS paths (`AppData`, `Application Support`, XDG) for multiple laps and FastF1 caches. |
| **Parsing off the JS thread** | Rust decodes and validates large files in `src-tauri/` before passing compact data over IPC to the WebView. |
| **Report export** | Direct writes of CSV/JSON summaries or captures to user-chosen folders via native dialogs. |
| **Native installers** | Self-contained distribution (`.msi`/`.exe`, `.dmg`/`.app`, `.AppImage`/`.deb`) running 100% offline. |

**Out by design:** web server, remote database, cloud sync, and full real-time CFD on the client.

## Layered Architecture

```mermaid
flowchart LR
    subgraph P["Offline Pipeline (Python)"]
        PY["fetch_telemetry.py\n(FastF1 -> cleanup -> resample)"]
        VAL["Strict validation\n(no NaN · uniform sampling)"]
        PY --> VAL
    end

    subgraph D["Local Storage"]
        ART["Local artifacts\n(JSON / Parquet)"]
        CACHE["OS disk cache\n(sessions/ · parsed/ · exports/)"]
    end

    subgraph R["Native Layer (Rust / Tauri v2)"]
        IPC["Tauri IPC Commands\n(import · list · load · export)"]
    end

    subgraph F["Frontend & GPU (app/)"]
        UI["React + TS + Tailwind\n(Pit Wall · scrubber · state)"]
        GPU["Three.js + GLSL Shaders\n(.glb model · streamlines · pressure)"]
        UI -->|"refs + uniforms (O(1))"| GPU
    end

    VAL -->|"export"| ART
    ART -->|"native picker"| IPC
    IPC <-->|"read / write"| CACHE
    IPC -->|"validated payload"| UI

    classDef python fill:#1d4ed8,stroke:#1e3a8a,color:#ffffff;
    classDef storage fill:#0f766e,stroke:#115e59,color:#ffffff;
    classDef rust fill:#b45309,stroke:#78350f,color:#ffffff;
    classDef ui fill:#6d28d9,stroke:#4c1d95,color:#ffffff;
    classDef gpu fill:#be123c,stroke:#881337,color:#ffffff;

    class PY,VAL python;
    class ART,CACHE storage;
    class IPC rust;
    class UI ui;
    class GPU gpu;
```

### Color Legend

| Color | Layer | Responsibility |
| :--- | :--- | :--- |
| Blue (`python`) | `data-pipeline/` | FastF1 download, cleanup, uniform resampling, and pre-export validation |
| Teal (`storage`) | User disk | JSON/Parquet artifacts, processed cache, and exported reports |
| Amber (`rust`) | `src-tauri/` (Tauri v2) | Typed IPC commands, native IO, validation, and least-privilege permissions |
| Violet (`ui`) | `app/` (React + TS) | UI state, Pit Wall panel, scrubber, and comparison controls |
| Crimson (`gpu`) | Three.js / GLSL | GPU 3D rendering, instanced streamlines, and relative pressure maps |

## Runtime Interaction Flow

```mermaid
sequenceDiagram
    participant U as User
    participant UI as UI (React + Pit Wall)
    participant IPC as Rust / Tauri IPC
    participant FS as Disk / OS Cache
    participant GPU as 3D Scene (Three.js / GLSL)

    U->>UI: Selects JSON or Parquet file
    UI->>IPC: invoke("import_session", path)
    IPC->>FS: Reads file and validates schema (no NaN)
    FS-->>IPC: Bytes / valid table
    IPC->>FS: Writes index entry into local cache
    IPC-->>UI: Metadata + validated lap buffers
    UI->>GPU: Loads .glb geometry and initializes buffers

    loop Target 60 FPS loop (useFrame)
        U->>UI: Moves scrubber or toggles aero_mode
        UI-->>GPU: Updates refs and uniforms (uSpeed, uBrake, uAeroMode)
        GPU-->>U: Renders frame without 60 Hz React re-renders
    end
```

<details>
<summary>Detailed technical decisions (GLSL, JSON+Parquet, Python decoupling)</summary>

- **GLSL shaders on GPU:** updating thousands of particles/streamlines on CPU pressures the JavaScript garbage collector and degrades integrated-GPU laptops. Moving advection, deflection, and relative pressure coloring to vertex/fragment shaders keeps per-frame cost **O(1)** via `uniforms`.
- **Dual JSON + Parquet format:** **JSON** enables human inspection, contract debugging, and unit tests; **Parquet** provides compressed, strictly typed columnar storage (Apache Arrow) for collections of laps/sessions.
- **Python decoupling:** the final installer does not bundle Python or FastF1. This keeps the binary lean and insulated from external timing API changes.
- **UI state vs. 3D loop separation:** React handles session selection, controls, and throttled Pit Wall readouts; the 3D loop updates `uniforms` and transforms via mutable refs.

</details>

## Target Performance Budget

> [!NOTE]
> The values below are **design targets**, not measured benchmark results. They will be audited and recorded in Phases 2–4 on at least one integrated-GPU laptop.

| Dimension | Design Target | Strategy |
| :--- | :--- | :--- |
| Frame time (`Balanced` profile) | ≤ 16.67 ms (60 FPS target) | GPU shaders, instancing, no heavy post-processing by default |
| `devicePixelRatio` | Max cap `2.0` (`1.0–1.5` on `Low`) | Avoid fill-rate saturation on HiDPI screens with iGPUs |
| Base `.glb` model | Lightweight & compressed (Draco/Meshopt) | Trim redundant triangles, compact textures, and draw calls |
| React re-renders during playback | Decoupled from 3D loop | Mutable refs / controlled throttling for Pit Wall readouts |
| Minimized or unfocused window | Paused rendering | Stop `requestAnimationFrame` to save GPU and battery |
