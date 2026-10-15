# Plan de simulaciones: tesis de Antonia (E-E vs VoF, transporte interfacial)

Versión 15-10-2026 (Claude, a partir de la reunión del 15-10-2026). Felipe y Antonia lo ajustan;
las fechas van en la carta Gantt (20-10-2026).

## Pregunta

¿Cómo se transfieren calor y masa a través de la interfase líquido–vapor de un tanque de LH₂
durante los primeros minutos tras sellarlo? ¿Cuánto cambia la respuesta según el modelo
multifásico: E-E con cierres calibrados, o VoF con la interfase resuelta y sin coeficiente
ajustado?

## Matriz de casos

Misma malla (escalada igual para ambos modelos cuando haga falta), mismas propiedades, mismas
condiciones de borde y mismo estado inicial.

| caso | E-E | VoF ventilado (pseudo-estacionario) | VoF sellado (minutos) | rol |
|---|---|---|---|---|
| LH₂ LF 0.95 (`LF_95_n3_H2`) | listo (re-correr con el estado inicial común) | `--vent 0.1` → gate | 300–600 s | caso principal |
| LH₂ LF 0.30 (`LF_30_n3_fine_H2`) | por correr | ídem | 300–600 s | efecto del llenado: pared seca alta |
| Kang LN₂ LF 0.80 (`testeo_U/LF_80_n3_9`) | verificación | opcional* | ídem | experimento con P y T |
| Aydelott 1967 (2–3 ensayos) | — | no (parte saturado o con el perfil medido) | duración del ensayo | **validación del VoF**, 3 mallas |

\* Kang LN₂ con VoF ya fue estudiado en la campaña Seo (`Seo/final/iso2d/KANG_*`, cuentas de
Felipe). Resultado: el VoF reproduce T_bulk pero no forma la capa superficial del líquido.
Corregirlo requiere un Pr_t dependiente de Richardson en el solver, y está documentado como límite.
Para la tesis basta la comparación E-E vs VoF con los mismos supuestos.

## Protocolo por caso

1. Construir el caso con `cvof/build_cvof_from_ee.py`. Primero `--mesh-scale 0.25` como prueba
   (minutos de cómputo) y después 0.5 para producción, si el costo lo permite.
2. **Tramo ventilado:** el líquido y la pared llegan al régimen. Opciones de inicialización, de
   menor a mayor esfuerzo:
   - 4.3: c_p de la pared × 0.1 y después restaurar. Es la más barata, y la campaña Seo la usó.
   - 4.1: perfil estacionario de la pared.
   - 4.4: corrida gruesa (× 0.25) hasta el régimen, `mapFields` a × 0.5 y relajar.
3. **Gate** (`tools/gate.py`): Q_in y la transferencia interfacial cambian < 1 % en 60 s,
   dE_w/dt < 3 % de Q_ext y dH_L/dt < 5 %.
4. **Cerrar la válvula** (`tools/close_valve.py`) y correr el período sellado (no isobárico).
5. **El mismo estado inicial para E-E:** mapear con `mapFields` el estado VoF al cerrar la válvula
   (T, p, α) al caso E-E, o bien correr el E-E con el mismo protocolo. Decidirlo en la próxima
   reunión, porque define la comparación.
6. Verificar (masa < 0.1 %, balance de energía) y registrar en `cvof/paper/cases.json`.

## Observables (los mismos tiempos de escritura en ambos modelos; los calcula `cvof/paper/state.py`)

- p_V(t) y Δp desde el sellado.
- T_L(z) y T_V(z) en el núcleo (r < 0.6 R) y cerca de la pared.
- Transferencia de calor: q_w(z) en la pared mojada y en la seca, y η_w(t).
- Transferencia de masa: ṁ_evap, ṁ_cond y ṁ_net (t), y m″(r) en la interfase.
- Coeficientes interfaciales: h_IL y h_IV (flujo conductivo, incluida la difusividad turbulenta,
  dividido por la diferencia T_s − T_bulk).
- Espesor de las capas térmicas δ_L y δ_V (umbral θ = 0.05).
- Costo en horas-núcleo por segundo simulado, y velocidades espurias en la interfase.

## Costo estimado (con base en la prueba del 15-10-2026; volver a medir en la primera producción)

| corrida | malla | s simulados | h-núcleo aprox. |
|---|---|---|---|
| prueba LF 0.95 | × 0.25 | 10 | 2 (medido) |
| ventilado LF 0.95 (con c_p × 0.1) | × 0.25 | 600–1200 | 250–500 |
| sellado LF 0.95 | × 0.5 | 600 | ~2000 |
| ídem LF 0.30 | | | ~3000–4000 |
| Aydelott, 3 mallas × 3 ensayos | 3–15k celdas | duración del ensayo | a medir |

Si el total no cabe en la cuota, la prioridad es:
1. LF 0.95 sellado a × 0.25;
2. Aydelott en malla media;
3. LF 0.30;
4. × 0.5.

## Entregables al paper (interface-H2-paper)

Figuras 1–11 según `reports/FIGURE_PLAN.md`: esquema, Aydelott, pseudo-estacionario, presión,
perfiles, campos (estilo Seo), capas, h interfacial, pared, evaporación y costo. Tablas de casos,
métricas y conservación.

## Riesgos y decisiones pendientes

1. Calor de entrada de ~10 kW (U_ext del E-E): ¿es el caso industrial que se quiere representar?
2. El signo de `iDmdt` en E-E (`state.EE_DMDT_SIGN`). Comprobarlo con un caso E-E.
3. Resolución de la interfase en VoF a × 0.5: celdas de 0.2 mm. Comparar δ_L con la malla.
4. **Línea de contacto (prueba del 15-10):** a los ~3.8 s el líquido sube por la pared mojada a
   0.4 m/s con ΔT < 1 mK. Es numérico. Decae, pero deja ~5 cm/s en el vapor cerca de la pared, y
   eso fija el dt en ~2 ms, unas 10 veces más caro de lo que permitirían las velocidades físicas.
   Hay que diagnosticarlo antes de producción: BC de alpha y p_rgh en `cryogen_to_solid` y la razón
   de aspecto de la esquina.
