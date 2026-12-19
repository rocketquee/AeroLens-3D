[Español](../05-desktop-packaging.md) | [English](./05-desktop-packaging.md)

# 05 — Desktop Packaging & Performance

In **Phase 0**, `src-tauri/` contains only `.gitkeep`. Native Tauri v2 initialization happens at the start of **Phase 2**.

<details>
<summary>Tauri v2 initialization commands & tauri.conf.json table</summary>

```bash
# Option A: Cargo CLI
cargo install tauri-cli --version "^2" --locked
cargo tauri init

# Option B: npx CLI (no global Rust binary required)
npx @tauri-apps/cli@latest init
```

| Field in `tauri.conf.json` | Suggested Value |
| :--- | :--- |
| `productName` | `AeroLens Desktop` |
| `frontendDist` | `../app/dist` |
| `devUrl` | `http://localhost:5173` |
| `beforeDevCommand` | `npm --prefix app run dev` |
| `beforeBuildCommand` | `npm --prefix app run build` |

</details>

## Build Profiles & OS Installers

| Profile | Command | Characteristics | Purpose |
| :--- | :--- | :--- | :--- |
| `dev` | `cargo tauri dev` | Vite HMR + incremental Rust build with debug logs | Local development & IPC inspection |
| `release` | `cargo tauri build` | Minified frontend + optimized Rust (`opt-level = 3`, `lto = true`, `strip = true`) | Installable distribution |

| Platform | Artifacts | System Prerequisites |
| :--- | :--- | :--- |
| **Windows** | `.msi`, `.exe` (NSIS) | WebView2 Runtime (preinstalled on Windows 11 and most Windows 10) |
| **macOS** | `.dmg`, `.app` | Xcode Command Line Tools; code signing & notarization for external distribution |
| **Linux** | `.AppImage`, `.deb` | `webkit2gtk-4.1`, `libgtk-3`, `libayatana-appindicator3` (per distro) |

## User Data & Local Cache Paths

Paths are always resolved via the **Tauri v2 Path API** (never hardcoded absolute paths):

| Type | Windows | macOS | Linux |
| :--- | :--- | :--- | :--- |
| `appDataDir` | `%APPDATA%\com.aerolens.desktop\` | `~/Library/Application Support/com.aerolens.desktop/` | `~/.local/share/com.aerolens.desktop/` |
| `appCacheDir` | `%LOCALAPPDATA%\com.aerolens.desktop\cache\` | `~/Library/Caches/com.aerolens.desktop/` | `~/.cache/com.aerolens.desktop/` |

Planned subdirectories: `appDataDir/{sessions,models,exports}` and `appCacheDir/parsed`. The exact identifier (`com.aerolens.desktop`) will be fixed in `tauri.conf.json` during Phase 2.

## Performance on Integrated-GPU Laptops

> [!NOTE]
> These guidelines target common integrated GPUs (Intel Iris Xe, AMD Radeon iGPU, base Apple Silicon). **No benchmarks have been executed yet**; real measurements will be recorded in Phases 2–4.

| Visual Profile | `devicePixelRatio` | Target Configuration |
| :--- | :--- | :--- |
| `Low` | `1.0` | Reduced particle/streamline count, no dynamic shadows |
| `Balanced` (default) | `min(dpr, 1.5)` | Instanced GPU streamlines, simple lighting, no heavy post-processing |
| `High` | `min(dpr, 2.0)` | Higher streamline density & smoother relative pressure maps |

- **Lightweight geometry:** `.glb` compressed with **Draco** or **Meshopt**, low draw-call count, no unnecessary 4K textures.
- **Thermal & battery control:** pause the loop (`requestAnimationFrame` / `useFrame`) when the window is minimized or unfocused.
- **Resilience:** handle `webglcontextlost` / `webglcontextrestored` with a recoverable notice instead of crashing the native window.

<details>
<summary>Notes by WebView graphics backend</summary>

- **Windows (WebView2):** runs WebGL2 over ANGLE (D3D11/D3D12); ensure up-to-date iGPU drivers.
- **macOS (WKWebView):** runs WebGL2 over Metal; validate floating-point texture support if shaders depend on it.
- **Linux (WebKitGTK):** relies on Mesa/EGL and the display server (Wayland/X11); document diagnostic env vars only if issues appear during real testing.

</details>
