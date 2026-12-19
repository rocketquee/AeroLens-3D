[Español](./03-physics-model.md) | [English](./en/03-physics-model.md)

# 03 — Modelo Físico y Honestidad Científica

> [!WARNING]
> **Sin CFD en tiempo real ni mapas confidenciales:** los mapas aerodinámicos reales de un monoplaza de Fórmula 1 ($C_L$, $C_D$, coeficientes de presión $C_p$, sensibilidad a altura de piso y balance) son propiedad intelectual confidencial de cada escudería. AeroLens Desktop utiliza aproximaciones paramétricas documentadas y **no** afirma reproducir fuerzas exactas de un equipo.

## Separación estricta: Real vs. Estimado

| Categoría | Canal / Magnitud | Origen | Clasificación | Uso en AeroLens Desktop |
| :--- | :--- | :--- | :--- | :--- |
| Entrada | `speed` (km/h) | Feed FastF1 | `Real` | Velocidad base de flujo, $q$ conceptual, Pit Wall |
| Entrada | `rpm` (rev/min) | Feed FastF1 | `Real` | Lectura Pit Wall y contexto de unidad de potencia |
| Entrada | `gear` (0–8) | Feed FastF1 | `Real` | Lectura Pit Wall (`0` = neutro) |
| Entrada | `throttle` (0–100 %) | Feed FastF1 | `Real` | Demanda de potencia y heurística de `aero_mode` |
| Entrada | `brake` (0 / 1) | Feed FastF1 | `Real` | Perturbación visual de frenada e indicador Pit Wall |
| Entrada | Tiempos de vuelta/sector (s) | Cronometraje oficial | `Real` | `lap_time_s` y referencia de comparativa `Δt` |
| Derivada | `dist` (m) | Integración / feed FastF1 | `Derivado de real` | Eje espacial común para alinear dos vueltas |
| Salida visual | Velocidad/deflexión de *streamlines* | Shader GLSL paramétrico | `Estimado / Visual` | Representación intuitiva del flujo relativo |
| Salida visual | Mapas de presión relativos (alerones/piso/difusor) | Función normalizada `[0, 1]` | `Estimado / Visual` | Zonas cualitativas de baja y alta presión |
| Salida conceptual | Índices conceptuales $C_L$, $C_D$ y balance | Modelo paramétrico simple | `Estimado` | Compromiso carga vs. resistencia entre modos |
| Heurística | `aero_mode` (`"straight"` \| `"corner"`) | Regla sobre `speed`/`throttle`/`brake` | `Estimado (heurística)` | Activar visualización baja resistencia vs. alta carga |

> [!NOTE]
> **Reglamento F1 2026 (50/50 ICE/eléctrico):** el reparto instantáneo de potencia térmica vs. eléctrica (MGU-K, SoC de batería, *deployment*/*harvesting*) no se expone completo en telemetría pública. La aplicación **no inventa canales internos de batería**: su efecto se observa indirectamente en las trazas reales de `speed`, `throttle`, `rpm` y `gear`.

<details>
<summary>Formulación paramétrica conceptual (escalado visual)</summary>

Las relaciones físicas clásicas se usan únicamente como **escalado coherente**, nunca como predicción certificada:

1. **Presión dinámica relativa:**
   $$q = \frac{1}{2} \rho v^2$$
   con $v = \text{speed} / 3.6$ (`m/s`) y $\rho$ constante configurable de aire de referencia (ISA al nivel del mar).

2. **Regímenes de aerodinámica activa 2026:**
   - **`straight` (baja resistencia):** menor incidencia conceptual en alerones para ilustrar menor resistencia ($C_D$ menor) y menor carga ($C_L$ menor) en rectas.
   - **`corner` (alta carga):** mayor incidencia conceptual para ilustrar mayor deflexión de flujo y mayor carga relativa en frenada y curva.
   - Si el feed público no expone actuadores reales, el pipeline asigna `aero_mode` con una heurística transparente y la UI permite override manual para inspección educativa.

3. **Efecto visual de frenado (`brake = 1`):** modula la dispersión visual en la estela y acentúa la señal cualitativa frontal como referencia de transferencia longitudinal.

</details>

<details>
<summary>Supuestos y limitaciones explícitas</summary>

| Supuesto / Limitación | Implicación |
| :--- | :--- |
| Flujo idealizado e incompresible | Sin efectos transitorios, vórtices desprendidos, separación real de capa límite ni aeroelasticidad |
| Sin viento cruzado ni *yaw* | El flujo incidente se asume paralelo al eje longitudinal del vehículo |
| Sin aire sucio (*wake*) | Cada vuelta se visualiza como si el monoplaza rodara en aire limpio |
| Geometría `.glb` genérica | Los mapas relativos se proyectan sobre zonas semánticas, no sobre malla CFD calibrada |
| Escalas relativas, no absolutas | Nunca se reportan Newtons ni kgf atribuibles a un equipo real |

</details>
