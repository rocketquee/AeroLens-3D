[Español](./02-architecture.md) | [English](./en/02-architecture.md)

# 02 — Arquitectura Técnica

> [!IMPORTANT]
> **Decisión de plataforma:** AeroLens Desktop se construye con **Tauri v2 (Rust)** + **`app/`** (React, TypeScript, Tailwind CSS, Three.js / GLSL) + **`data-pipeline/`** (Python offline). No existe servidor web, backend remoto ni cuentas en la nube.

## Por qué escritorio (y qué queda fuera)

| Razón técnica | Ventaja frente a una app web |
| :--- | :--- |
| **Acceso directo a disco local** | Lectura nativa de JSON/Parquet sin límites de subida, CORS ni cuotas de `IndexedDB` / `localStorage`. |
| **Cachés grandes de sesiones** | Persistencia ordenada en rutas del SO (`AppData`, `Application Support`, XDG) para múltiples vueltas y caché FastF1. |
| **Parseo fuera del hilo JS** | Rust decodifica y valida archivos grandes en `src-tauri/` antes de pasar datos compactos por IPC al WebView. |
| **Exportación de reportes** | Escritura directa de resúmenes CSV/JSON o capturas a la carpeta elegida mediante diálogos nativos. |
| **Instaladores nativos** | Distribución autocontenida (`.msi`/`.exe`, `.dmg`/`.app`, `.AppImage`/`.deb`) ejecutable 100% offline. |

**Fuera del diseño:** servidor web, base de datos remota, sincronización en la nube y CFD completo en tiempo real en el cliente.

## Arquitectura por capas

```mermaid
flowchart LR
    subgraph P["Pipeline Offline (Python)"]
        PY["fetch_telemetry.py\n(FastF1 -> limpieza -> remuestreo)"]
        VAL["Validación estricta\n(sin NaN · muestreo uniforme)"]
        PY --> VAL
    end

    subgraph D["Almacenamiento Local"]
        ART["Artefactos locales\n(JSON / Parquet)"]
        CACHE["Caché en disco (SO)\n(sessions/ · parsed/ · exports/)"]
    end

    subgraph R["Capa Nativa (Rust / Tauri v2)"]
        IPC["Tauri IPC Commands\n(import · list · load · export)"]
    end

    subgraph F["Frontend y GPU (app/)"]
        UI["React + TS + Tailwind\n(Pit Wall · scrubber · estado)"]
        GPU["Three.js + GLSL Shaders\n(modelo .glb · streamlines · presiones)"]
        UI -->|"refs + uniforms (O(1))"| GPU
    end

    VAL -->|"exportación"| ART
    ART -->|"selector nativo"| IPC
    IPC <-->|"lectura / escritura"| CACHE
    IPC -->|"payload validado"| UI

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

### Leyenda de colores

| Color | Capa | Responsabilidad |
| :--- | :--- | :--- |
| Azul (`python`) | `data-pipeline/` | Descarga FastF1, limpieza, remuestreo uniforme y validación previa |
| Verde azulado (`storage`) | Disco del usuario | Artefactos JSON/Parquet, caché procesada y reportes exportados |
| Ámbar (`rust`) | `src-tauri/` (Tauri v2) | Comandos IPC tipados, E/S nativa, validación y permisos mínimos |
| Violeta (`ui`) | `app/` (React + TS) | Estado de interfaz, panel Pit Wall, *scrubber* y comparativa |
| Carmesí (`gpu`) | Three.js / GLSL | Render 3D en GPU, *streamlines* instanciadas y mapas relativos |

## Flujo de interacción en tiempo de ejecución

```mermaid
sequenceDiagram
    participant U as Usuario
    participant UI as UI (React + Pit Wall)
    participant IPC as Rust / Tauri IPC
    participant FS as Disco / Caché SO
    participant GPU as Escena 3D (Three.js / GLSL)

    U->>UI: Selecciona archivo JSON o Parquet
    UI->>IPC: invoke("import_session", path)
    IPC->>FS: Lee archivo y valida esquema sin NaN
    FS-->>IPC: Bytes / tabla válida
    IPC->>FS: Guarda índice en caché local
    IPC-->>UI: Metadata + buffers validados de la vuelta
    UI->>GPU: Carga geometría .glb e inicializa buffers

    loop Bucle objetivo 60 FPS (useFrame)
        U->>UI: Mueve scrubber o alterna aero_mode
        UI-->>GPU: Actualiza refs y uniforms (uSpeed, uBrake, uAeroMode)
        GPU-->>U: Renderiza frame sin re-renders de React a 60 Hz
    end
```

<details>
<summary>Decisiones técnicas detalladas (GLSL, JSON+Parquet, desacoplamiento Python)</summary>

- **Shaders GLSL en GPU:** actualizar miles de partículas/*streamlines* en CPU satura el *Garbage Collector* de JavaScript y degrada laptops con GPU integrada. Mover la advección, deflexión y color de presión relativa al vertex/fragment shader mantiene un costo **O(1)** por frame mediante `uniforms`.
- **Doble formato JSON + Parquet:** **JSON** facilita inspección humana, depuración del contrato y pruebas; **Parquet** aporta almacenamiento columnar comprimido y tipado estricto (Apache Arrow) para colecciones de vueltas/sesiones.
- **Desacoplamiento de Python:** el instalador final no empaqueta Python ni FastF1. El binario se mantiene compacto y aislado frente a cambios en APIs externas de cronometraje.
- **Separación de estado UI vs. loop 3D:** React gestiona selección de sesión, controles y lecturas acotadas del panel Pit Wall; el loop 3D actualiza `uniforms` y transformaciones mediante referencias mutables.

</details>

## Presupuesto objetivo de rendimiento

> [!NOTE]
> Los siguientes valores son **objetivos de diseño**, no resultados de benchmarks ejecutados. Se medirán y documentarán en Fases 2–4 sobre al menos una laptop con GPU integrada.

| Dimensión | Meta de diseño | Estrategia |
| :--- | :--- | :--- |
| Frame time (perfil `Balanced`) | ≤ 16.67 ms (meta 60 FPS) | Shaders GPU, instancing, sin postprocesado pesado por defecto |
| `devicePixelRatio` | Cap máximo `2.0` (`1.0–1.5` en `Low`) | Evitar sobrecarga de *fill-rate* en pantallas HiDPI con iGPU |
| Modelo `.glb` base | Ligero y comprimido (Draco/Meshopt) | Reducir triángulos redundantes, texturas compactas y *draw calls* |
| Re-renders de React en playback | Desacoplados del loop 3D | Refs mutables / *throttling* controlado en panel Pit Wall |
| Ventana minimizada o sin foco | Render en pausa | Detener `requestAnimationFrame` para cuidar GPU y batería |
