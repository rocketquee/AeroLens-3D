[Español](./01-scope.md) | [English](./en/01-scope.md)

# 01 — Alcance y MVP v1.0

**AeroLens Desktop** es una aplicación nativa de escritorio multiplataforma (Windows, macOS y Linux) para inspeccionar telemetría real de la temporada de Fórmula 1 **2026** —reparto 50/50 ICE/eléctrico y aerodinámica activa (modo recta / baja resistencia vs. modo curva / alta carga)— mediante una visualización 3D estilo túnel de viento.

**Audiencia:** ingenieros de simulación/software en motorsport, reclutadores técnicos y comunidad open-source.

> [!IMPORTANT]
> **Aplicación de escritorio *offline-first*:** AeroLens Desktop **no** es un sitio web ni depende de un backend remoto. Todas las funciones de importación, visualización 3D y exportación operan localmente sobre artefactos JSON y Parquet.

## MVP v1.0 vs. Fuera de alcance

| Incluido en MVP v1.0 | Fuera de alcance en v1.0 |
| :--- | :--- |
| Importación local de **JSON y Parquet** vía selector nativo e IPC de Tauri | Sitio web o despliegue en navegador (sin Vercel ni GitHub Pages) |
| Caché local persistente en rutas estándar del sistema operativo | Servidor web, API remota, cuentas o sincronización en la nube |
| **Modo comparativa** (2 pilotos/vueltas del mismo circuito con `Δt`) | **CFD completo en tiempo real** (Navier-Stokes / RANS / LES) |
| Escena 3D (`.glb` ligero, cámara orbital, *streamlines* reactivas a `speed` y `brake`) | Descarga embebida por defecto de las 24 rondas de 2026 |
| Toggle de aerodinámica activa (`straight` vs. `corner`) y *scrubber* cuadro por cuadro | Física de colisiones, daños, suspensión deformable o térmico de neumáticos |
| Panel lateral estilo Pit Wall (`Speed`, `RPM`, `Gear`, `Throttle`, `Brake`, `Δt`) | Telemetría interna confidencial (SoC de batería, MGU-K, mapas reales de $C_L$/$C_D$) |
| Exportación local de reporte resumen de sesión/comparativa (JSON o CSV) | Plugins externos o streaming en vivo desde pista |
| **Selector dinámico de idioma (`ES \| EN`)** en barra superior (`react-i18next`) | Traducción automática remota o paquetes de idioma en la nube |

> [!WARNING]
> **Sobre las exclusiones clave:** el proyecto no intenta simular CFD real ni ofrecer servicios en la nube. Su valor de ingeniería reside en el rigor del pipeline local, la honestidad entre datos reales y estimados, y el rendimiento fluido en laptops estándar.

## Requisitos funcionales (RF)

| ID | Requisito | Prioridad |
| :--- | :--- | :--- |
| `RF-01` | Abrir e importar `.json` y `.parquet` locales validando el esquema antes de cargar en escena. | Alta |
| `RF-02` | Gestionar una caché local en disco para listar y reabrir sesiones importadas previamente. | Alta |
| `RF-03` | Reproducir la vuelta cuadro por cuadro con controles de *scrubber* (`t`, `dist`, velocidad de playback). | Alta |
| `RF-04` | Renderizar *streamlines* y mapas de presión relativos en GPU según `speed`, `brake` y `aero_mode`. | Alta |
| `RF-05` | Alternar entre modo aerodinámico `straight` (baja resistencia) y `corner` (alta carga). | Alta |
| `RF-06` | Comparar dos vueltas del mismo circuito mostrando `Δt` y trazas alineadas por distancia. | Media |
| `RF-07` | Exportar un reporte resumen local (datos de vuelta/comparativa y supuestos físicos) a disco. | Media |
| `RF-08` | Incluir selector dinámico de idioma (`ES \| EN`) en la barra superior con `react-i18next` (`i18n`) para traducir en vivo el panel *Pit Wall*, controles, modos aerodinámicos y avisos de honestidad científica. | Media |

## Requisitos no funcionales (RNF)

| ID | Categoría | Criterio objetivo (a auditar en Fases 2–4) |
| :--- | :--- | :--- |
| `RNF-01` | Rendimiento | Meta de **60 FPS** estables en laptops con GPU integrada en perfil `Balanced` (sin benchmarks aún). |
| `RNF-02` | Operación offline | Lectura, visualización y exportación funcionan 100% sin conexión tras importar los datos. |
| `RNF-03` | Integridad de datos | Rechazo estricto de `NaN`, `Infinity`, nulos o muestreo no uniforme; nunca rellenar silenciosamente. |
| `RNF-04` | Honestidad visual | Etiquetado explícito en UI entre canales medidos (`Real`) y salidas estimadas (`Estimado`). |
| `RNF-05` | Portabilidad | Instaladores nativos para Windows (`.msi`/`.exe`), macOS (`.dmg`/`.app`) y Linux (`.AppImage`/`.deb`). |
| `RNF-06` | Eficiencia energética | Pausar el bucle de render 3D cuando la ventana esté minimizada o sin foco. |

<details>
<summary>Criterios de éxito del portafolio</summary>

1. Demostrar arquitectura limpia en tres fronteras bien definidas: ingestión offline (`Python`), E/S y validación nativa (`Rust / Tauri v2`) y visualización GPU (`Three.js / GLSL`).
2. Evidenciar control de calidad sobre datos reales (esquema estricto sin `NaN` y remuestreo correcto de señales continuas vs. discretas).
3. Documentar con transparencia qué es medición y qué es aproximación visual, evitando afirmaciones aerodinámicas no sustentadas.

</details>
