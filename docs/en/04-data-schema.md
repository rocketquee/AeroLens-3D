[Español](../04-data-schema.md) | [English](./04-data-schema.md)

# 04 — Data Schema (JSON & Parquet)

Canonical contract shared across `data-pipeline/` (Python), `src-tauri/` (Rust), and `app/` (TypeScript) representing a **uniformly resampled single lap** in local **JSON** and **Parquet** artifacts.

## Local Filename Convention

```text
2026_<gp_slug>_<session_type>_<driver>.json
2026_<gp_slug>_<session_type>_<driver>.parquet
```

*(If multiple laps are bundled into a single session archive in Phase 4, this unit contract will be wrapped inside `laps: LapPayload[]` alongside a shared `session` object without breaking the per-lap schema.)*

## `metadata` Object

| JSON Field | Parquet Key | JSON Type | Arrow Type | Unit / Values | Origin |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `circuit` | `circuit` | `string` | `utf8` | Circuit / GP name | `Real` |
| `season` | `season` | `integer` | `int32` | Year (e.g. `2026`) | `Real` |
| `session_type` | `session_type` | `string` | `utf8` | `FP1`, `FP2`, `FP3`, `Q`, `S`, `SQ`, `R` | `Real` |
| `driver` | `driver` | `string` | `utf8` | 3-letter FIA code | `Real` |
| `team` | `team` | `string` | `utf8` | Team / constructor name | `Real` |
| `lap_time_s` | `lap_time_s` | `number` | `float64` | `s` (`> 0`) | `Real` |
| `sample_rate_hz` | `sample_rate_hz` | `number` | `float64` | `Hz` (`> 0`, uniform) | `Pipeline` |
| `source` | `source` | `string` | `utf8` | E.g. `"fastf1"` | `Pipeline` |

## `frames` Records (Parquet columns `nullable=False`)

| Field | JSON | Arrow / Parquet | Unit | Valid Range | Origin |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `t` | `number` | `float64` | `s` | `>= 0`, strictly increasing | `Derived` |
| `dist` | `number` | `float64` | `m` | `>= 0`, non-decreasing | `Derived from real` |
| `speed` | `number` | `float32` | `km/h` | `[0, 400]` | `Real` (linear) |
| `rpm` | `integer` | `int32` | `rev/min` | `[0, 20000]` | `Real` (linear + rounded) |
| `gear` | `integer` | `int8` | gear | `[0, 8]` (`0` = neutral) | `Real` (*nearest*/*previous*) |
| `throttle` | `number` | `float32` | `%` | `[0, 100]` | `Real` (linear + clamp) |
| `brake` | `integer` | `int8` | binary | `{0, 1}` | `Real` (*nearest*/*previous*) |
| `aero_mode` | `string` | `dictionary<int8, utf8>` or `utf8` | enum | `"straight"` \| `"corner"` | `Estimated` (heuristic) |

> [!NOTE]
> `gear` and `brake` are discrete signals: resampling must use *nearest* or *previous-neighbor* interpolation (never linear) to avoid fractional values.

> [!WARNING]
> The example below contains **synthetic values solely for format illustration**. It does not represent a real lap or 2026 telemetry.

<details>
<summary>View synthetic JSON example (format only)</summary>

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

## Mandatory Validation Rules (no `NaN`)

> [!IMPORTANT]
> **Strict boundary rejection:** both `data-pipeline/fetch_telemetry.py` (on export) and `src-tauri/` (on import) must abort with an explicit error on any violation. Corrupt data must never be silently imputed or suppressed.

| Rule | Verifiable Criterion |
| :--- | :--- |
| No non-finite or null values | Zero `NaN`, `Infinity`, `-Infinity`, or `null`; JSON with `allow_nan=False`, Parquet with `nullable=False` |
| Consistent types | Reject `bool` as integer and numeric strings as numbers |
| Uniform sampling | `t` strictly increasing and `abs((t[i] - t[i - 1]) - (1.0 / sample_rate_hz)) <= 1e-3` |
| Spatial monotonicity | `dist[i] >= dist[i - 1]` across the entire array |
| Exact discrete domains | `brake ∈ {0, 1}`, `gear ∈ [0, 8]`, `aero_mode ∈ {"straight", "corner"}` |
| Minimum cardinality | Non-empty `frames` and finite `metadata.lap_time_s > 0` |
