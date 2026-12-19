[Español](./05-desktop-packaging.md) | [English](./en/05-desktop-packaging.md)

# 05 — Empaquetado de Escritorio y Rendimiento

En **Fase 0**, `src-tauri/` contiene solo `.gitkeep`. La inicialización nativa con Tauri v2 se ejecuta al arrancar la **Fase 2**.

<details>
<summary>Comandos de inicialización Tauri v2 y tabla para tauri.conf.json</summary>

```bash
# Opción A: CLI de Cargo
cargo install tauri-cli --version "^2" --locked
cargo tauri init

# Opción B: CLI vía npx (sin instalar binario Rust global)
npx @tauri-apps/cli@latest init
```

| Campo en `tauri.conf.json` | Valor sugerido |
| :--- | :--- |
| `productName` | `AeroLens Desktop` |
| `frontendDist` | `../app/dist` |
| `devUrl` | `http://localhost:5173` |
| `beforeDevCommand` | `npm --prefix app run dev` |
| `beforeBuildCommand` | `npm --prefix app run build` |

</details>

## Perfiles de build e instaladores por SO

| Perfil | Comando | Características | Uso |
| :--- | :--- | :--- | :--- |
| `dev` | `cargo tauri dev` | Vite HMR + Rust incremental con logs | Desarrollo e inspección IPC |
| `release` | `cargo tauri build` | Bundle minificado + Rust (`opt-level = 3`, `lto = true`, `strip = true`) | Distribución instalable |

| Plataforma | Artefactos | Prerrequisitos de sistema |
| :--- | :--- | :--- |
| **Windows** | `.msi`, `.exe` (NSIS) | WebView2 Runtime (preinstalado en Windows 11 y la mayoría de Windows 10) |
| **macOS** | `.dmg`, `.app` | Xcode Command Line Tools; firma y notarización para distribución externa |
| **Linux** | `.AppImage`, `.deb` | `webkit2gtk-4.1`, `libgtk-3`, `libayatana-appindicator3` (según distribución) |

## Rutas de datos de usuario y caché local

Se resuelven siempre mediante la **API de Paths de Tauri v2** (sin rutas absolutas fijas):

| Tipo | Windows | macOS | Linux |
| :--- | :--- | :--- | :--- |
| `appDataDir` | `%APPDATA%\com.aerolens.desktop\` | `~/Library/Application Support/com.aerolens.desktop/` | `~/.local/share/com.aerolens.desktop/` |
| `appCacheDir` | `%LOCALAPPDATA%\com.aerolens.desktop\cache\` | `~/Library/Caches/com.aerolens.desktop/` | `~/.cache/com.aerolens.desktop/` |

Subcarpetas previstas: `appDataDir/{sessions,models,exports}` y `appCacheDir/parsed`. El identificador exacto (`com.aerolens.desktop`) se fijará al inicializar `tauri.conf.json`.

## Rendimiento en laptops con GPU integrada

> [!NOTE]
> Estas pautas apuntan a GPUs integradas comunes (Intel Iris Xe, AMD Radeon iGPU, Apple Silicon base). **No existen benchmarks ejecutados todavía**; las mediciones reales se registrarán en Fases 2–4.

| Perfil visual | `devicePixelRatio` | Configuración objetivo |
| :--- | :--- | :--- |
| `Low` | `1.0` | Conteo reducido de partículas/*streamlines*, sin sombras dinámicas |
| `Balanced` (defecto) | `min(dpr, 1.5)` | *Streamlines* instanciadas en GPU, iluminación simple, sin postprocesado pesado |
| `High` | `min(dpr, 2.0)` | Mayor densidad de *streamlines* y suavizado en mapas de presión relativos |

- **Geometría ligera:** `.glb` comprimido con **Draco** o **Meshopt**, pocos *draw calls* y sin texturas 4K innecesarias.
- **Control térmico y batería:** pausar el loop (`requestAnimationFrame` / `useFrame`) cuando la ventana esté minimizada o pierda foco.
- **Resiliencia:** manejar `webglcontextlost` / `webglcontextrestored` con aviso recuperable sin cerrar la app nativa.

<details>
<summary>Notas por backend gráfico de WebView</summary>

- **Windows (WebView2):** ejecuta WebGL2 sobre ANGLE (D3D11/D3D12); comprobar drivers de iGPU actualizados.
- **macOS (WKWebView):** ejecuta WebGL2 sobre Metal; validar soporte de texturas flotantes si los shaders lo requieren.
- **Linux (WebKitGTK):** depende de Mesa/EGL y del servidor gráfico (Wayland/X11); documentar variables de diagnóstico solo si aparecen incidencias en pruebas reales.

</details>
