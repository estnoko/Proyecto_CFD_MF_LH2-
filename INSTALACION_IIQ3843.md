# IIQ3843: instalación, compilación y pruebas del tutorial

Guía común para todos los proyectos individuales de CFD de IIQ3843 en el clúster NLHPC (Leftraru).
Síguela en orden. **No empieces tu proyecto hasta que el paso 4 diga `ALL CHECKS PASSED`.**
Tu proyecto tiene además su propio archivo en `estudiantes/<APELLIDO>_<Pxx>.md`.

Tiempo estimado: unas 2 h la primera vez, más la cola del clúster. Costo de cómputo: menos de
1 hora-núcleo.

---

## 0. Reglas del clúster (léelas antes de todo)

- **Nunca corras simulaciones en el nodo de login.** Eso incluye el solver, `mpirun`, `blockMesh`,
  `decomposePar`, `setFields` y `./Allrun`. Todo va por **`sbatch`**. En el login solo se edita,
  se compila (`wmake`), se revisan logs y se corre Python liviano. Si usas Claude en el clúster,
  la guardia `.claude/hooks/login_node_guard.py` bloquea esos comandos: es intencional.
- Trabaja **solo en tu cuenta**.
- Ver tus trabajos: `squeue -u $USER`. Cancelar uno: `scancel JOBID`.
- Antes de lanzar algo largo, estima el costo en horas-núcleo y pregúntale al profesor si cabe en la
  cuota del curso.

## 1. Acceso (una vez)

1. Crea una llave SSH en tu computador y cópiala al clúster. En Windows usa Git Bash:
   ```bash
   ssh-keygen -t ed25519 -C "tu_correo@uc.cl"
   ssh-copy-id -p 4603 TU_USUARIO@leftraru.nlhpc.cl
   ssh -p 4603 TU_USUARIO@leftraru.nlhpc.cl      # debe entrar sin pedir contraseña
   ```
2. Opcional pero recomendado: VS Code con la extensión **Remote - SSH**, conectado a
   `leftraru.nlhpc.cl:4603`.
3. Dentro del clúster, crea una llave para GitHub y agrégala a tu cuenta de GitHub (Settings → SSH
   keys). Después pide acceso al repositorio:
   ```bash
   ssh-keygen -t ed25519 -C "tu_correo@uc.cl" && cat ~/.ssh/id_ed25519.pub
   ssh -T git@github.com                            # debe saludarte con tu usuario
   ```

## 2. Clonar el repositorio y crear tu branch

```bash
cd ~
git clone git@github.com:felipehuerta17/cryo-foam.git
cd cryo-foam
git checkout IIQ3843
git checkout -b iiq3843/<tu_apellido>      # tu branch personal: aquí haces commit y push
git log -1 --oneline                        # anota este hash en tu bitácora
```

Copia `CLAUDE.local.md.example` a `CLAUDE.local.md` y complétalo con tu usuario y tus rutas. Ese
archivo no se sube a git.

## 3. Compilar el solver

Compilar en el login está permitido.

```bash
ml purge && ml gcc/14.2.0-nlhpc && ml openmpi/5.0.7-zen4-u
source /home/modules/spack/opt/spack/linux-zen4/openfoam-2506-qagbgkgglnyce42gx4hjcpwouh7q276p/etc/bashrc
echo $WM_PROJECT_VERSION                    # -> v2506
cd ~/cryo-foam/OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam
wmake 2>&1 | tail -3                        # termina sin "Error"
which chtMultiRegionCompressibleInterFoam   # debe estar en $FOAM_USER_APPBIN (tu home)
git log -1 --format=%h -- .                 # hash del solver: anótalo
```

Si quieres, agrega las líneas `ml ...` y `source ...` a tu `~/.bashrc`, para no repetirlas.

## 4. Prueba del tutorial: tanque de LH₂ (10 s, ~0.5 horas-núcleo)

Es un tanque industrial de LH₂: radio 1.19 m, altura 14 m, pared de acero de 21 mm, 95 % lleno,
cuña 2-D axisimétrica. Se usa una malla gruesa (×0.25, 24.6k celdas), el tanque está sellado y
parte isotérmico a 882 kPa.

```bash
cd ~/cryo-foam/OpenFOAM/non_isobaric/multiphase/cvof
python3 build_cvof_from_ee.py ../Kang/tank_h2/LF_95_n3_H2 cases/tutorial --mesh-scale 0.25 --end 10 --write 1 --hours 1 --np 8
cat cases/tutorial/submit.sh                # revisa la partición, las horas y la línea source
cd cases/tutorial && sbatch submit.sh
squeue -u $USER                             # espera a que termine (unos 5 min de cálculo)
python3 ../../tools/tutorial_check.py .
```

Resultado esperado (referencia medida el 19-10-2026):

| chequeo | debe dar | referencia |
|---|---|---|
| 1. llega a endTime, sin FATAL ni nan | t_end = 10 s | 10.0 s |
| 2. iteraciones de p_rgh | < 200 | ~55 |
| 3. deriva de masa total | < 1e-5 | ~5e-8 |
| 4. max \|u\| en la primera escritura | < 1e-4 m/s | ~5e-7 m/s (tanque en reposo) |
| 5. max \|u\| al final | < 0.05 m/s | ~1e-3 m/s (capa límite de la pared, abajo) |
| 6. dt alcanza maxDeltaT | sí | 4.8 ms |
| costo | — | ~0.05 h-núcleo por s simulado |

Abre el caso en ParaView y mira T, U y alpha.liquid. ParaView 6.1.0 debe tener la misma versión
en el cliente y el servidor; para un caso en paralelo usa `Case Type = Decomposed Case`.

## 5. Prueba de mallado (opcional, 1 minuto): esfera con pared

Sirve para quienes necesiten una geometría distinta del cilindro. Muestra cómo generar un
`blockMeshDict` desde Python.

```bash
cd ~/cryo-foam/OpenFOAM/non_isobaric/multiphase/verification/Aydelott_1967/mesh_test
sbatch run.sh && squeue -u $USER
tail -3 log.checkMesh                       # -> "Mesh OK."
```

## 6. Cómo seguir

- Lee tu archivo `estudiantes/<APELLIDO>_<Pxx>.md`. Trae la pregunta del proyecto, cómo armar el
  caso, qué cambiar, qué verificar y los costos.
- Lee `OpenFOAM/non_isobaric/multiphase/cvof/README.md`. Explica qué hace el convertidor y qué
  ajustes no se deben tocar.
- Haz **un cambio a la vez**. Cada cambio va con una corrida corta (10–30 s simulados) y
  `tutorial_check.py` antes de alargarla.
- Al final de cada sesión, escribe una entrada en la *Bitácora* de tu archivo. Después
  `git commit` y `git push origin iiq3843/<tu_apellido>`.

## 7. Uso de Claude en el clúster (opcional)

Abre Claude en la carpeta `~/cryo-foam`. Lee `CLAUDE.md`, las skills de `.claude/skills/` y tu
archivo de estudiante. La primera vez escribe: *"Es mi primera sesión: configura y verifica mi
entorno"*. Así Claude sigue la skill `nlhpc-onboarding`, que repite los pasos 3–4 contigo.
Después, para todo lo de tu proyecto, Claude usa el agente **`iiq3843-mentor`** (lo elige solo
ante preguntas del proyecto; también puedes escribir *"usa el agente iiq3843-mentor"*, o abrir la
sesión con `claude --agent iiq3843-mentor`).

Reglas:
- Pídele que explique cada cambio antes de hacerlo.
- Verifica cada resultado: masa, energía, malla, orden de magnitud.
- Guarda los scripts junto a las figuras.
- Las corridas se lanzan siempre por sbatch.

## Problemas frecuentes

| síntoma | causa probable | qué hacer |
|---|---|---|
| `wmake: command not found` | no cargaste el entorno | repite los `ml` y el `source` del paso 3 |
| `source: ... Permission denied` | estás usando la ruta de otra cuenta | usa la ruta `/home/modules/spack/...` del paso 3 |
| el trabajo termina al instante; `slurm-*.out` dice `command not found` | no se encuentra el solver | compila (paso 3); revisa `which chtMultiRegionCompressibleInterFoam` |
| falla el chequeo 4 (velocidades > 1e-4 m/s al inicio) | la interfase inicial quedó "dentada" | construye el caso con `build_cvof_from_ee.py` (corrige esto solo); no edites `setFieldsDict` a mano (trampa 35) |
| falla el chequeo 5 (0.1–1 m/s en la interfase) | dt máximo muy grande: onda de gravedad | no subas `maxDeltaT` por sobre lo que escribe el convertidor (trampa 36) |
| la deriva de masa crece | se relajó la tolerancia de p_rgh | vuelve a la tolerancia 1e-11 y maxIter 200 (trampa 24) |
| `FOAM FATAL ... cannot find patchField entry` | falta una condición de borde para un parche | agrega la entrada del parche en todos los campos de `0.orig/cryogen` o `0.orig/solid` |
| el trabajo queda `PD` mucho rato | cola del clúster | revisa `squeue -u $USER`; no lances copias |
