[Español](./04-data-schema.md) | [English](./en/04-data-schema.md)

# 04 — Esquema de Datos (JSON y Parquet)

Contrato canónico compartido entre `data-pipeline/` (Python), `src-tauri/` (Rust) y `app/` (TypeScript) para una **vuelta muestreada de forma uniforme** en artefactos locales **JSON** y **Parquet**.

## Convención de nombres de archivo local

```text
2026_<gp_slug>_<session_type>_<driver>.json
2026_<gp_slug>_<session_type>_<driver>.parquet
```

*(Para agrupar varias vueltas en un único paquete en Fase 4, se envolverá este esquema en `laps: LapPayload[]` junto con un objeto `session` común, sin romper el contrato unitario.)*

## Objeto `metadata`

| Campo JSON | Clave Parquet | Tipo JSON | Tipo Arrow | Unidad / Valores | Origen |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `circuit` | `circuit` | `string` | `utf8` | Nombre del circuito / GP | `Real` |
| `season` | `season` | `integer` | `int32` | Año (ej. `2026`) | `Real` |
| `session_type` | `session_type` | `string` | `utf8` | `FP1`, `FP2`, `FP3`, `Q`, `S`, `SQ`, `R` | `Real` |
| `driver` | `driver` | `string` | `utf8` | Código FIA de 3 letras | `Real` |
| `team` | `team` | `string` | `utf8` | Nombre de la escudería | `Real` |
| `lap_time_s` | `lap_time_s` | `number` | `float64` | `s` (`> 0`) | `Real` |
| `sample_rate_hz` | `sample_rate_hz` | `number` | `float64` | `Hz` (`> 0`, uniforme) | `Pipeline` |
| `source` | `source` | `string` | `utf8` | Ej. `"fastf1"` | `Pipeline` |

## Registros de `frames` (columnas Parquet `nullable=False`)

| Campo | JSON | Arrow / Parquet | Unidad | Rango válido | Origen |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `t` | `number` | `float64` | `s` | `>= 0`, estrictamente creciente | `Derivado` |
| `dist` | `number` | `float64` | `m` | `>= 0`, no decreciente | `Derivado de real` |
| `speed` | `number` | `float32` | `km/h` | `[0, 400]` | `Real` (lineal) |
| `rpm` | `integer` | `int32` | `rev/min` | `[0, 20000]` | `Real` (lineal + redondeo) |
| `gear` | `integer` | `int8` | marcha | `[0, 8]` (`0` = neutro) | `Real` (*nearest*/*previous*) |
| `throttle` | `number` | `float32` | `%` | `[0, 100]` | `Real` (lineal + *clamp*) |
| `brake` | `integer` | `int8` | binario | `{0, 1}` | `Real` (*nearest*/*previous*) |
| `aero_mode` | `string` | `dictionary<int8, utf8>` o `utf8` | enum | `"straight"` \| `"corner"` | `Estimado` (heurística) |

> [!NOTE]
> `gear` y `brake` son señales discretas: el remuestreo debe usar *nearest* o *previous-neighbor* (nunca interpolación lineal) para evitar valores fraccionarios.

> [!WARNING]
> El siguiente ejemplo contiene valores **sintéticos exclusivamente ilustrativos del formato**. No corresponde a una vuelta ni a telemetría real de la temporada 2026.

<details>
<summary>Ver ejemplo sintético de JSON (solo formato)</summary>

```json
{
  "metadata": {
    "circuit": "EJEMPLO_SINTETICO",
    "season": 2026,
    "session_type": "Q",
    "driver": "DRV",
    "team": "Example Team",
    "lap_time_s": 0.2,
    "sample_rate_hz": 10.0,
    "source": "synthetic_schema_example"
  },
  "frames": [
    {
      "t": 0.0,
      "dist": 0.0,
      "speed": 300.0,
      "rpm": 11500,
      "gear": 8,
      "throttle": 100.0,
      "brake": 0,
      "aero_mode": "straight"
    },
    {
      "t": 0.1,
      "dist": 8.33,
      "speed": 298.5,
      "rpm": 11420,
      "gear": 8,
      "throttle": 0.0,
      "brake": 1,
      "aero_mode": "corner"
    }
  ]
}
```

</details>

## Reglas obligatorias de validación (sin `NaN`)

> [!IMPORTANT]
> **Rechazo estricto en frontera:** tanto `data-pipeline/fetch_telemetry.py` (al exportar) como `src-tauri/` (al importar) deben abortar con error explícito ante cualquier violación. Nunca se permite imputar ni silenciar datos corruptos.

| Regla | Criterio verificable |
| :--- | :--- |
| Sin no-finitos ni nulos | Cero `NaN`, `Infinity`, `-Infinity` o `null`; JSON con `allow_nan=False`, Parquet con `nullable=False` |
| Tipos consistentes | Rechazar `bool` como entero y `string` como número |
| Muestreo uniforme | `t` estrictamente creciente y `abs((t[i] - t[i - 1]) - (1.0 / sample_rate_hz)) <= 1e-3` |
| Monotonicidad espacial | `dist[i] >= dist[i - 1]` en todo el arreglo |
| Dominios discretos | `brake ∈ {0, 1}`, `gear ∈ [0, 8]`, `aero_mode ∈ {"straight", "corner"}` |
| Cardinalidad mínima | `frames` no vacío y `metadata.lap_time_s` finito y `> 0` |
