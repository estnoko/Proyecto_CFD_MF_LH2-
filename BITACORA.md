# Bitácora (decision log) — branch Kang_multiphase / antonia/rerun-vof

Una entrada fechada por sesión de trabajo o decisión. Qué se hizo, con qué hash del solver, qué job,
qué verificación (masa, energía, malla) y por qué se decidió así. Claude agrega las entradas al
final de cada sesión; Antonia y Felipe las revisan. Lo más nuevo, abajo.

- **2026-10-15 (Felipe + Claude)** — Set-up VoF: convertidor E-E → VoF, plantilla, herramientas
  (gate, close_valve, wall_cp_scale, mass_check), figuras del paper, andamiaje Aydelott. Prueba
  smoke LH₂ LF 0.95 ×0.25: deriva de masa 4e-9; defecto de interfase dentada corregido (trampa 35);
  queda abierto un transitorio numérico en la línea de contacto (~3.8 s) que limita el dt.
- **2026-10-19 (Felipe + Claude)** — OpenFOAM: usar la build del clúster (módulo
  openfoam/2506-mpi-zen4-q), no la ruta de Felipe. Guardia contra corridas en el nodo de login
  (.claude/hooks), skill de primera sesión (nlhpc-onboarding), CLAUDE.local.md personal.
  Pruebas de la línea de contacto en curso (CL1 dt 5 ms, CL2 dt 1 ms, CL3 sin cambio de fase).
- **2026-10-19 (Felipe + Claude)** — Línea de contacto resuelta (trampa 36): onda de gravedad
  inestable con dt 20 ms en celdas de 0.4 mm. Pruebas desde 3.0 s: CL1 (5 ms) limpia hasta 10 s, max
  |u| 0.7 mm/s, deriva 5e-8, 0.05 h-núcleo/s; CL3 (sin cambio de fase, 20 ms) repite la ráfaga, así que
  el cambio de fase no es la causa. El convertidor fija maxDeltaT = 0.75 √(dz_min/g).
