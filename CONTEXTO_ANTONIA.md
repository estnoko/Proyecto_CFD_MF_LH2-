# EMPIEZA AQUÍ: guía de Antonia (branch Kang_multiphase)

Este archivo es para ti. `CLAUDE.md` contiene lo mismo para el asistente (Claude), en inglés, y
lo lee solo al abrir una sesión en esta carpeta. El plan de simulaciones está en `PLAN_TESIS.md`.

## 1. Una vez: acceso y entorno

1. SSH sin contraseña a Leftraru y VS Code Remote-SSH (reunión 15-10, sección 1).
2. Llave del clúster en GitHub (sección 2.1). Pide a Felipe acceso a `cryo-foam` y a
   `interface-H2-paper`.
3. Clonar y crear tu branch:
   ```bash
   git clone git@github.com:felipehuerta17/cryo-foam.git && cd cryo-foam
   git checkout Kang_multiphase && git checkout -b antonia/rerun-vof
   git clone git@github.com:felipehuerta17/interface-H2-paper.git ~/interface-H2-paper
   ```
4. Compilar el solver VoF. En el nodo de login se puede compilar, pero no correr:
   ```bash
   ml purge && ml gcc/14.2.0-nlhpc && ml openmpi/5.0.7-zen4-u
   source /home/modules/spack/opt/spack/linux-zen4/openfoam-2506-qagbgkgglnyce42gx4hjcpwouh7q276p/etc/bashrc   # módulo del clúster openfoam/2506-mpi-zen4-q
   cd OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam && wmake
   which chtMultiRegionCompressibleInterFoam
   git log -1 --format=%h -- .      # anota este hash en tu bitácora
   ```
   La build es la central del clúster, la misma que usa Felipe: no necesitas acceso a su cuenta.
5. En cada `submit.sh` cambia las líneas propias de cada cuenta (la ruta de `source` y, si
   corresponde, la partición).

## 2. Usar Claude en el clúster

- Abre VS Code en la carpeta `cryo-foam` (tu clon). Claude lee `CLAUDE.md` y las skills de
  `.claude/skills/`:
  - `parfit_cryotank`: cómo configurar y validar un tanque, y 34 trampas ya encontradas;
  - `vof-seo`: el solver VoF y sus ajustes críticos.
- Pídele las cosas así: *"Construye el caso VoF de LF_30 desde el E-E con mesh-scale 0.5 y
  ventilado; explícame qué cambia respecto del E-E antes de escribir nada."*
- **Reglas** (reunión, sección 7):
  - Claude explica cada cambio en `fvSchemes` o `fvSolution` antes de hacerlo; tú decides y anotas
    por qué.
  - Toda salida se verifica: masa, balance de energía, malla y experimento.
  - Nunca corre simulaciones en el login: Claude prepara el `sbatch` y tú lo envías.
  - Los scripts se guardan junto a la figura que generan.
- Para el paper, Claude escribe **reportes** por sección en `interface-H2-paper/reports/sections/`.
  El texto final del paper lo escriben ustedes.

### Primera sesión con Claude
1. Copia `CLAUDE.local.md.example` a `CLAUDE.local.md` y llénalo con tus datos. Ese archivo no se
   sube a git.
2. Abre Claude en la carpeta del repositorio y escribe: *"Es mi primera sesión: configura y
   verifica mi entorno"*. Claude sigue la skill `nlhpc-onboarding`:
   - módulos y compilación del solver;
   - una prueba de 10 s por sbatch;
   - verificación de masa, iteraciones y velocidades.
3. Al cerrar cada sesión, Claude agrega una entrada a `BITACORA.md`. Haz commit y push para que
   Felipe la vea.
4. Si Claude intenta correr algo pesado en el nodo de login, la guardia (`.claude/hooks/`) lo
   bloquea. Es intencional: la corrida va por sbatch.

## 3. Flujo de una corrida VoF (comparación con E-E)

```bash
cd OpenFOAM/non_isobaric/multiphase/cvof
# (a) construir desde tu caso E-E (misma malla escalada, mismas propiedades, BC y estado inicial)
python3 build_cvof_from_ee.py ../Kang/tank_h2/LF_95_n3_H2 cases/H2_LF95_vent --mesh-scale 0.5 --vent 0.1 --end 1200
# (b) tramo ventilado (isobárico) hasta el estado pseudo-estacionario
cd cases/H2_LF95_vent && sbatch submit.sh
python3 ../../tools/gate.py .           # repetir hasta que diga GATE PASSED
# (c) cerrar la válvula y correr unos minutos sellado (no isobárico)
python3 ../../tools/close_valve.py . 1500 && sbatch submit.sh
# (d) verificar
python3 ../../tools/mass_check.py . --from-time <tiempo de sellado>
# (e) registrar el caso en ../../paper/cases.json y generar figuras
python3 ../../paper/make_paper_assets.py --repo ~/interface-H2-paper
```

Para acelerar el tramo ventilado (estrategia 4.3), usa
`python3 ../../tools/wall_cp_scale.py . 0.1` antes de la corrida y
`python3 ../../tools/wall_cp_scale.py . restore` antes del tramo final. Repítelo con otro factor
para mostrar que el resultado no depende de él.

## 4. Lo que ya está verificado (15-10-2026)

- El convertidor E-E → VoF funciona con LF_95_n3_H2. Prueba corta: malla × 0.25, 8 núcleos,
  deriva de masa 4×10⁻⁹.
- Se corrigió un defecto de la condición inicial: una interfase "dentada" generaba 0.22 m/s
  espurios. Es la trampa 35 de la skill.
- Se resolvió el transitorio de la línea de contacto (trampa 36): con un dt máximo ligado al
  tamaño de celda de la interfase, la prueba queda limpia. Costo ~0.05 h-núcleo por s simulado con
  × 0.25, ~0.3 con × 0.5 y ~1.6 con la malla completa del E-E (estimados). 600 s con la malla
  completa (~1000 h-núcleo) ya es abordable. Vuelve a medir en la primera corrida de producción.
- La cuña de tu malla LH₂ es de **0.41°**, no de 5°. Los scripts la calculan desde la malla.
- Con U_ext 0.21 / 3.12 W/m²K y 298 K de ambiente, el calor que entra al acero es ~10 kW. Confirma
  con Felipe que ese es el caso que quieren.

## 5. Dónde está cada cosa

| carpeta | qué |
|---|---|
| `OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/` | tus casos E-E de LH₂ (restaurados; el commit 7f45046 los había borrado) |
| `OpenFOAM/non_isobaric/multiphase/Kang/testeo_U/LF_80_n3_9` | E-E de Kang LN₂ LF 0.80 |
| `OpenFOAM/non_isobaric/multiphase/cvof/` | convertidor, plantilla, herramientas y figuras del paper |
| `OpenFOAM/non_isobaric/multiphase/verification/Aydelott_1967/` | caso de validación (lee su README) |
| `~/interface-H2-paper` | paper: `reports/FIGURE_PLAN.md`, `reports/sections/` |
