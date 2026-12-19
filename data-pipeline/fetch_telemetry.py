"""Esqueleto del pipeline offline de telemetría F1 2026 para AeroLens Desktop.

Descarga, limpia, remuestrea de forma uniforme, valida (sin NaN) y exporta
vueltas individuales a artefactos locales JSON y/o Parquet compatibles con
``docs/04-data-schema.md``.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
from typing import Literal, Sequence, TypedDict

try:
    import pandas as pd
except ImportError:  # Permite inspeccionar sintaxis/ayuda antes de instalar dependencias.
    pd = None  # type: ignore[assignment]

AeroMode = Literal["straight", "corner"]
OutputFormat = Literal["json", "parquet", "both"]

VALID_AERO_MODES: frozenset[str] = frozenset({"straight", "corner"})
TIME_STEP_TOLERANCE_S: float = 1e-3


class TelemetryMetadata(TypedDict):
    """Metadatos de vuelta alineados con ``docs/04-data-schema.md``."""

    circuit: str
    season: int
    session_type: str
    driver: str
    team: str
    lap_time_s: float
    sample_rate_hz: float
    source: str


class TelemetryFrame(TypedDict):
    """Muestra individual de telemetría remuestreada."""

    t: float
    dist: float
    speed: float
    rpm: int
    gear: int
    throttle: float
    brake: int
    aero_mode: AeroMode


class TelemetryPayload(TypedDict):
    """Contrato completo exportado por vuelta."""

    metadata: TelemetryMetadata
    frames: list[TelemetryFrame]


def _slugify(value: str) -> str:
    """Convierte un nombre de circuito o sesión en un identificador de archivo seguro."""
    return re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")


def configure_cache(cache_dir: Path) -> None:
    """Configura el directorio de caché local de FastF1.

    TODO(Fase 1):
        - Importar ``fastf1`` y habilitar ``fastf1.Cache.enable_cache(cache_dir)``.
        - Registrar en logs la ruta resuelta para confirmar que queda fuera de Git.
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    raise NotImplementedError("TODO(Fase 1): habilitar fastf1.Cache.enable_cache.")


def load_fastest_lap_telemetry(
    season: int,
    gp: str,
    session_type: str,
    driver: str,
) -> tuple[TelemetryMetadata, pd.DataFrame]:
    """Carga la vuelta más rápida del piloto indicado y sus metadatos.

    TODO(Fase 1):
        - Cargar la sesión con ``fastf1.get_session(season, gp, session_type)``.
        - Llamar a ``session.load(telemetry=True, laps=True, weather=False, messages=False)``.
        - Seleccionar la vuelta más rápida válida del piloto (``pick_drivers`` / ``pick_fastest``).
        - Extraer ``lap.get_car_data().add_distance()`` y construir ``TelemetryMetadata``.
    """
    raise NotImplementedError(
        f"TODO(Fase 1): descargar telemetría de {season} {gp} {session_type} ({driver})."
    )


def clean_telemetry(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza columnas y elimina muestras inválidas o duplicadas.

    TODO(Fase 1):
        - Mapear columnas de FastF1 (Time, Distance, Speed, RPM, nGear, Throttle, Brake)
          al esquema interno (t, dist, speed, rpm, gear, throttle, brake).
        - Convertir ``Time`` a segundos relativos desde 0.0 y ``Brake`` a entero binario {0, 1}.
        - Ordenar por ``t``, eliminar timestamps duplicados y descartar filas con nulos en canales críticos.
    """
    raise NotImplementedError("TODO(Fase 1): limpiar y normalizar el DataFrame de telemetría.")


def resample_telemetry(clean_df: pd.DataFrame, sample_rate_hz: float) -> pd.DataFrame:
    """Remuestrea la vuelta a una rejilla temporal uniforme.

    TODO(Fase 1):
        - Construir rejilla uniforme ``t`` con paso ``dt = 1.0 / sample_rate_hz``.
        - Aplicar interpolación lineal para señales continuas (``dist``, ``speed``, ``rpm``, ``throttle``).
        - Aplicar interpolación *nearest* o *previous-neighbor* para señales discretas
          (``gear`` y ``brake``) evitando valores fraccionarios.
        - Acotar ``throttle`` a [0, 100], redondear ``rpm`` a entero y garantizar ``dist`` no decreciente.
    """
    raise NotImplementedError("TODO(Fase 1): remuestrear telemetría a frecuencia uniforme.")


def infer_aero_mode(resampled_df: pd.DataFrame) -> pd.Series:
    """Estima el modo aerodinámico activo (``straight`` vs. ``corner``).

    Nota de honestidad científica:
        Si el feed público de 2026 no expone el estado real de los actuadores de
        aerodinámica activa, esta función produce una **estimación heurística**
        documentada en ``docs/03-physics-model.md``.

    TODO(Fase 1):
        - Definir umbrales configurables sobre ``speed``, ``throttle`` y ``brake``.
        - Aplicar histéresis o ventana mínima para evitar parpadeos en transiciones.
        - Verificar que la serie resultante solo contenga ``"straight"`` o ``"corner"``.
    """
    raise NotImplementedError("TODO(Fase 1): implementar heurística documentada de aero_mode.")


def build_payload(metadata: TelemetryMetadata, df: pd.DataFrame) -> TelemetryPayload:
    """Convierte un DataFrame limpio y remuestreado al contrato ``TelemetryPayload``.

    TODO(Fase 1):
        - Iterar de forma vectorizada o con ``to_dict(orient="records")`` asegurando tipos nativos
          de Python (``float``, ``int``, ``str``) antes de validar y serializar.
    """
    raise NotImplementedError("TODO(Fase 1): construir TelemetryPayload desde DataFrame.")


def _is_finite_number(value: object) -> bool:
    """Verifica que ``value`` sea int/float real (excluyendo bool) y finito."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(float(value))


def _is_strict_int(value: object) -> bool:
    """Verifica que ``value`` sea entero estricto (excluyendo bool)."""
    return isinstance(value, int) and not isinstance(value, bool)


def validate_payload(payload: TelemetryPayload) -> None:
    """Valida el contrato de datos según ``docs/04-data-schema.md``.

    Lanza ``ValueError`` ante cualquier violación (sin rellenar ni silenciar errores).
    """
    meta = payload["metadata"]
    frames = payload["frames"]

    if not frames:
        raise ValueError("El payload no contiene frames de telemetría.")
    if not _is_strict_int(meta["season"]) or meta["season"] < 1950:
        raise ValueError(f"metadata.season inválido: {meta['season']!r}")
    if not _is_finite_number(meta["lap_time_s"]) or float(meta["lap_time_s"]) <= 0.0:
        raise ValueError(f"metadata.lap_time_s debe ser finito y > 0: {meta['lap_time_s']!r}")
    if not _is_finite_number(meta["sample_rate_hz"]) or float(meta["sample_rate_hz"]) <= 0.0:
        raise ValueError(
            f"metadata.sample_rate_hz debe ser finito y > 0: {meta['sample_rate_hz']!r}"
        )

    expected_dt = 1.0 / float(meta["sample_rate_hz"])
    prev_t: float | None = None
    prev_dist: float | None = None

    for idx, frame in enumerate(frames):
        for float_field in ("t", "dist", "speed", "throttle"):
            value = frame[float_field]  # type: ignore[literal-required]
            if not _is_finite_number(value):
                raise ValueError(f"frames[{idx}].{float_field} no es número finito: {value!r}")

        t_val = float(frame["t"])
        dist_val = float(frame["dist"])
        speed_val = float(frame["speed"])
        throttle_val = float(frame["throttle"])
        rpm_val = frame["rpm"]
        gear_val = frame["gear"]
        brake_val = frame["brake"]
        aero_mode = frame["aero_mode"]

        if t_val < 0.0:
            raise ValueError(f"frames[{idx}].t negativo: {t_val}")
        if dist_val < 0.0:
            raise ValueError(f"frames[{idx}].dist negativo: {dist_val}")
        if not (0.0 <= speed_val <= 400.0):
            raise ValueError(f"frames[{idx}].speed fuera de [0, 400]: {speed_val}")
        if not (0.0 <= throttle_val <= 100.0):
            raise ValueError(f"frames[{idx}].throttle fuera de [0, 100]: {throttle_val}")
        if not _is_strict_int(rpm_val) or not (0 <= rpm_val <= 20000):
            raise ValueError(f"frames[{idx}].rpm inválido: {rpm_val!r}")
        if not _is_strict_int(gear_val) or not (0 <= gear_val <= 8):
            raise ValueError(f"frames[{idx}].gear inválido: {gear_val!r}")
        if not _is_strict_int(brake_val) or brake_val not in (0, 1):
            raise ValueError(f"frames[{idx}].brake debe ser 0 o 1: {brake_val!r}")
        if aero_mode not in VALID_AERO_MODES:
            raise ValueError(f"frames[{idx}].aero_mode inválido: {aero_mode!r}")

        if prev_t is not None:
            dt = t_val - prev_t
            if dt <= 0.0:
                raise ValueError(f"frames[{idx}].t no es estrictamente creciente: {prev_t} -> {t_val}")
            if abs(dt - expected_dt) > TIME_STEP_TOLERANCE_S:
                raise ValueError(
                    f"frames[{idx}].t no tiene muestreo uniforme: dt={dt:.6f}s, esperado={expected_dt:.6f}s"
                )
        if prev_dist is not None and dist_val < prev_dist:
            raise ValueError(
                f"frames[{idx}].dist decrece respecto al frame anterior: {prev_dist} -> {dist_val}"
            )

        prev_t = t_val
        prev_dist = dist_val


def export_json(payload: TelemetryPayload, output_path: Path) -> None:
    """Exporta un ``TelemetryPayload`` validado a JSON estricto (sin NaN/Infinity)."""
    validate_payload(payload)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, allow_nan=False, indent=2)


def export_parquet(payload: TelemetryPayload, output_path: Path) -> None:
    """Exporta un ``TelemetryPayload`` validado a Parquet columnar no-nulo.

    TODO(Fase 1):
        - Validar el payload con ``validate_payload(payload)``.
        - Definir ``pyarrow.schema`` explícito con ``nullable=False`` en todas las columnas
          según ``docs/04-data-schema.md``.
        - Adjuntar ``metadata`` serializada en UTF-8 dentro de los metadatos del archivo Parquet.
        - Escribir con ``pyarrow.parquet.write_table`` (compresión ``zstd`` o ``snappy``).
    """
    validate_payload(payload)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    raise NotImplementedError("TODO(Fase 1): implementar exportación columnar a Parquet con PyArrow.")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Define y procesa los argumentos CLI del pipeline."""
    parser = argparse.ArgumentParser(
        description="Exporta telemetría F1 2026 validada a JSON/Parquet para AeroLens Desktop."
    )
    parser.add_argument("--season", type=int, default=2026, help="Temporada F1 (por defecto: 2026).")
    parser.add_argument("--gp", type=str, required=True, help="Nombre del Gran Premio / circuito.")
    parser.add_argument(
        "--session",
        type=str,
        default="Q",
        help="Tipo de sesión (FP1, FP2, FP3, Q, S, SQ, R).",
    )
    parser.add_argument(
        "--driver",
        type=str,
        required=True,
        help="Código FIA de 3 letras del piloto (ej. VER, NOR).",
    )
    parser.add_argument(
        "--sample-rate-hz",
        type=float,
        default=20.0,
        help="Frecuencia uniforme de remuestreo en Hz.",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=Path("data-pipeline/fastf1_cache"),
        help="Carpeta de caché local para FastF1 (excluida de Git).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data-pipeline/output"),
        help="Carpeta local destino para artefactos JSON/Parquet.",
    )
    parser.add_argument(
        "--format",
        dest="output_format",
        choices=("json", "parquet", "both"),
        default="both",
        help="Formato de exportación local.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Punto de entrada del pipeline offline."""
    args = parse_args(argv)

    configure_cache(args.cache_dir)
    metadata, raw_df = load_fastest_lap_telemetry(
        season=args.season,
        gp=args.gp,
        session_type=args.session,
        driver=args.driver,
    )
    clean_df = clean_telemetry(raw_df)
    resampled_df = resample_telemetry(clean_df, sample_rate_hz=args.sample_rate_hz)
    resampled_df["aero_mode"] = infer_aero_mode(resampled_df)

    payload = build_payload(metadata, resampled_df)
    validate_payload(payload)

    base_name = f"{args.season}_{_slugify(args.gp)}_{args.session.upper()}_{args.driver.upper()}"
    if args.output_format in ("json", "both"):
        export_json(payload, args.output_dir / f"{base_name}.json")
    if args.output_format in ("parquet", "both"):
        export_parquet(payload, args.output_dir / f"{base_name}.parquet")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
