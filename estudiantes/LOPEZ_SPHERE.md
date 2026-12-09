# LOPEZ: esfera K-site, autopresurización de LH2

Proyecto individual IIQ3843. Rama: `iiq3843/lopez`.

## 1. La pregunta

Evaluar el calentamiento transitorio de la pared, el líquido y el vapor de
hidrógeno líquido en un tanque K-site, y su efecto sobre la presión y la
evaporación/condensación cerca de la interfaz.

Observables principales: `p(t)`, temperatura de ambas fases, movimiento cerca de
la interfaz y tasa neta de cambio de masa por fase.

## 2. Datos iniciales declarados

| parámetro | valor |
|---|---:|
| diámetro interior mayor | 2.2 m (`R = 1.1 m`) |
| razón mayor/menor | 1.14 |
| espesor de pared | 2.08 mm (`0.00208 m`) |
| volumen total | 4.89 m³ (geométrico esfera: 5.58 m³) |
| llenado líquido inicial | 49 % (`z_int = -0.01467 m`) |
| presión inicial | 103.7 kPa (`103700 Pa`) |
| temperatura inicial | 24.4 K |
| flujo de calor de pared | 3.5 W/m² |

## 3. Decisiones confirmadas

- geometría: sección transversal circular 2-D completa (`x in [-R, +R]`, `z in [-R, +R]`, parches `front` y `back` de tipo `empty`) de la esfera de diámetro interior `2.2 m` (`R = 1.1 m`), generada con `cvof/cases/sphere_Ksite/make_sphere_full2d.py` (`14` bloques en O-grid: `8` bloques en `cryogen` con `5088` celdas y `6` bloques en `solid` con `1008` celdas), con frontera horizontal de bloques exactamente en la interfaz `z_int = -0.0146677 m` de pared a pared y refinamiento vertical bidireccional hacia la interfaz (`grade-i = 0.25`, siguiendo a Fernandes et al., 2026);
- pared de acero de `2.08 mm` (`t = 0.00208 m`), `rho = 7930 kg/m3`, `cp = 500 J/kg/K`,
  `k = 15 W/m/K`;
- propiedades termofísicas de LH₂ a ~1 bar (`103.7 kPa`, `24.4 K`) actualizadas según Korsukova et al. (2025, Ec. 16), Fernandes et al. (2026, Tabla 3) y NIST (`references/cryogens.md`):
  - líquido (`thermophysicalProperties.liquid`): `rho(T) = 92.378 - 1.0547*T` (`66.64332 kg/m³` a `24.4 K`), `Cp = 9702.0 J/(kg·K)`, `mu = 1.32e-5 Pa·s`, `kappa = 0.101 W/(m·K)`;
  - vapor (`thermophysicalProperties.gas`): gas ideal compresible (`M = 2.01588 g/mol`, `rho = 1.03043 kg/m³` a `24.4 K` y `103.7 kPa`), `Cp = 12010.0 J/(kg·K)`, `Cv = 7885.517 J/(kg·K)`, `Href = 445600.0 J/kg` (`h_fg` a ~1 bar), `mu = 1.408e-6 Pa·s`, `Pr = 0.7909` (`kappa_v = 0.02138 W/(m·K)`);
- condición externa Robin (`codedMixed` en `wallNorth`, `wallEquator`, `wallSouth` con nombres distintos):
  `k dT/dn = U_ext (T_air - T_wall,out)` con `T_air = 298.15 K` y `U_ext = 0.012785 W/(m²·K)` para entregar `q = 3.5 W/m²` a `T0 = 24.4 K`;
- equilibrio térmico inicial: curva de Antoine anclada en `T_sat(103.7 kPa) = 24.4 K` (`A = 18.6732445, B = -228.86545, C = 7.726`), e interfaz inicial en `z_int = -0.0146667 m` (`+1 µm` sobre `-0.0146677 m`, trampa 35);
- aceleración numérica y paso de tiempo: `maxDeltaT = 0.01 s` (Fernandes et al., 2026 Sec. 3.5), `maxCo = 0.75`, `maxAlphaCo = 0.75`, y solver `PCG` precondicionado con `GAMG` (`DICGaussSeidel`) para `"p_rgh.*"` con `tolerance = 1e-11`, `relTol = 0`.

La esfera de diámetro 2.2 m tiene un volumen geométrico de aproximadamente
5.58 m³, distinto de los 4.89 m³ declarados en la tabla original. Se mantiene
la esfera solicitada y se registra esta discrepancia; el llenado del 49 % se
calcula respecto del volumen geométrico de la esfera (`z_int = -0.0146677 m` respecto del centro en `z = 0`).

## 4. Plan de implementación

1. Confirmar geometría (`R = 1.1 m`), pared (`t = 2.08 mm`) y propiedades de LH₂ a ~1 bar.
2. Generar `system/blockMeshDict` con `make_sphere_full2d.py` (`--R 1.1 --t 0.00208 --z-int -0.0146677 --nx 36 --nz-lo 24 --nz-up 24 --nr 20 --nw 6`), con zonas `cryogen` (`5088` celdas) y `solid` (`1008` celdas) y corte horizontal exacto en `z_int`.
3. Organizar `cvof/cases/sphere_Ksite` con la estructura estándar de OpenFOAM (`0/`, `0.orig/`, `constant/`, `system/`).
4. Ejecutar `blockMesh`, `splitMeshRegions -cellZonesOnly -overwrite`, `setFields`, `setExprFields`, `checkMesh` (`./prepare_local.sh`) y `decomposePar -allRegions -force` para 6 procesadores (`np = 6`).
5. Ejecutar la corrida desde `t = 0` y verificar conservación de masa, iteraciones de `p_rgh`, ausencia de `FOAM FATAL` y velocidades físicas sin ondas parásitas en la interfaz.

## 5. Bitácora

- **2026-11-02**: creada la rama `iiq3843/lopez` y esta ficha. Se confirmó la
  esfera de 2.2 m, la pared de acero y la condición Robin externa.
  `blockMesh` y `snappyHexMesh` están disponibles localmente, pero la
  compilación del solver falla porque el computador tiene OpenFOAM 14 y el
  código requiere la estructura de OpenFOAM v2506 (`saturationModels`,
  `geometricVoF`, `regionModel`, entre otras dependencias).
- **2026-11-02**: se encontró un binario de
  `chtMultiRegionCompressibleInterFoam` en
  `/home/estnoko/OpenFOAM/estnoko-v2512/platforms/linux64GccDPInt32Opt/bin`,
  pero la instalación está incompleta: no contiene `etc/bashrc` ni las
  bibliotecas compartidas requeridas (`libfiniteVolume.so`,
  `libgeometricVoF.so`, `libsaturationModel.so`, etc.). El binario no inicia
  por `libfiniteVolume.so: cannot open shared object file`.
- **2026-11-02**: se activó OpenFOAM v2512 del sistema y el solver local
  (`Build: _bd2b6720-20260127`) quedó operativo. El `-dry-run` del caso VoF
  tutorial terminó correctamente, leyendo 23 504 celdas de `cryogen`,
  fase interfacial Fourier, `buoyancyTurbSource` y ambas regiones; no se
  ejecutó aún una corrida física de la esfera porque sus diccionarios 3-D no
  existen.
- **2026-11-02**: creado `cvof/cases/sphere_Ksite` usando el tutorial LH2 como
  base para propiedades, numerics y cambio de fase. Se generó una malla 3-D
  esférica y `splitMeshRegions` creó `cryogen` y `solid`; `checkMesh` aún
  reporta celdas cóncavas, por lo que no se lanzó el solver. La frontera
  externa aparece como `background` y debe conectarse a la condición Robin.
- **2026-11-03**: se corrigió y reorganizó por completo `cvof/cases/sphere_Ksite` siguiendo el flujo estándar de `cryo-foam` (`0/`, `0.orig/`, `constant/`, `system/`):
  - Se reemplazó el intento fallido de malla 3-D `snappyHexMesh` (que dejaba 4194 regiones desconectadas en `cryogen`, 21 449 celdas cóncavas y había borrado `constant/cryogen` y `constant/solid` en `prepare_local.sh`) por la malla 2-D axisimétrica O-grid de `make_sphere_wedge.py` con `R = 1.1 m` y espesor de pared `t = 2.08 mm` (`0.00208 m`), resultando en `5712` celdas en `cryogen` y `816` celdas en `solid` (`Mesh OK` en `checkMesh`).
  - Se restauraron y configuraron los diccionarios de `constant/cryogen` (`thermophysicalProperties.liquid`, `thermophysicalProperties.gas` a `103.7 kPa` y `24.4 K`, `phaseChangeProperties` con Antoine anclado en `T_sat(103.7 kPa) = 24.4 K`) y `constant/solid` (`rho = 7930`, `Cp = 500`, `kappa = 15`).
  - Se configuraron `0.orig/` y `0/` con `p0 = 103700 Pa`, `T0 = 24.4 K`, interfaz inicial de 49 % en `z_int = -0.0146667 m` (trampa 35) y condición Robin (`codedMixed`) en `wallNorth`, `wallEquator` y `wallSouth` con `U_ext = 0.012785 W/(m²·K)` y `T_air = 298.15 K` (`q = 3.5 W/m²`).
  - Se verificó el arranque del solver `chtMultiRegionCompressibleInterFoam`: compila las condiciones `codedMixed` sin errores, resuelve `p_rgh` en 4–14 iteraciones (`< 1e-11`), conserva masa (`drift ~ 1e-13 %`) y mantiene velocidades iniciales en reposo (`max|U| ~ 1e-5 m/s`).
- **2026-11-07**: diagnóstico integral de la corrida previa (`t = 0 -> 4.769 s`), revisión bibliográfica de Fernandes et al. (2026, *IJHMT* 256, 128067) y Korsukova et al. (2025, *IJHE* 160, 150263), y reconstrucción del caso `sphere_Ksite`:
  - **Diagnóstico de la simulación anterior (`t = 0 .. 4.769 s`)**:
    1. *Falla en chequeos 4 y 5 de `tutorial_check.py` (ondas parásitas de gravedad en la interfaz)*: se observaron velocidades espurias de `0.339 m/s` en `t = 1.0 s`, `0.501 m/s` en `t = 3.0 s` y `0.408 m/s` en `t = 4.0 s` concentradas sobre la interfaz (`z ~ -0.01 m`). La causa raíz geométrica fue que en la malla previa (`make_sphere_wedge.py`), las líneas radiales del bloque ecuatorial lateral (`r in [0.55, 1.10] m`) se abrían en abanico desde `z in [-0.55, +0.55] m` hasta `z in [-0.7778, +0.7778] m`. Como `z_int = -0.0146677 m != 0`, la cara de celda que separaba `alpha.liquid = 1` (fila 32) de `alpha.liquid = 0` (fila 33) era horizontal en el núcleo (`z = -0.01618 m`), pero se inclinaba hacia abajo hasta `z = -0.02533 m` en la pared (`9.15 mm` de desnivel). En la formulación `ghf * snGrad(rho)` de OpenFOAM, esa inclinación generó un desequilibrio hidrostático inicial de `~6.3 Pa` a lo largo de la interfaz, disparando una onda de gravedad parásita.
    2. *Falla en chequeo 2 de `tutorial_check.py` y lentitud extrema (`1.082 core-h/s`, 21× más lento que la referencia)*: el solver `GAMG` puro en `"p_rgh.*"` se estancaba en un piso numérico de `~7e-10` sin alcanzar `tolerance = 1e-11`, agotando `maxIter = 200` en los 8 sub-pasos de presión por cada paso de tiempo (`1600` iteraciones de `GAMG` por `dt`).
    3. *Desajuste de propiedades termofísicas*: `thermophysicalProperties.liquid` y `thermophysicalProperties.gas` conservaban valores del tutorial de `882 kPa` (`30.5 K`, cerca del punto crítico de `1.296 MPa`: `Cp_L = 32406 J/(kg·K)`, `Cp_V = 40200 J/(kg·K)`, `Href = 266841 J/kg`), que difieren en un factor `>3×` respecto del LH₂ a `~1 bar` (`103.7 kPa`, `24.4 K`).
  - **Hallazgos de los papers de apoyo y `INSTALACION_IIQ3843.md` (punto 5)**:
    1. *Fernandes et al. (2026)* modela un tanque esférico de LH₂ de diámetro `2.9 m` mediante una sección transversal circular 2-D completa (`x in [-R, +R]`, `z in [-R, +R]`, Fig. 1a y Fig. 17) con malla estructurada O-grid que alinea una frontera horizontal de bloques con la interfaz líquido-vapor y aplica refinamiento vertical bidireccional hacia ella (Fig. 2a), empleando `maxCo = 0.75` y `maxDeltaT = 0.01 s` (Sec. 3.5). Además demuestra que el término fuente de cambio de fase domina cerca de la unión interfaz-pared (triple línea de contacto, Fig. 6).
    2. *Korsukova et al. (2025)* recopila los polinomios NIST de propiedades de LH₂ a ~1 bar (Ecs. 13–19) y documenta las condiciones iniciales y de borde del experimento K-Site de NASA (`D = 2.2 m`, llenado 49 %, `P0 = 103.7 kPa`, `q = 3.5 W/m²`, Tabla 1 y Sec. 3).
  - **Modificaciones aplicadas en `cvof/cases/sphere_Ksite`**:
    1. Se creó `make_sphere_full2d.py` para generar una malla 2-D de sección circular completa (`x in [-1.1, +1.1] m`, `z in [-1.1, +1.1] m`, `front`/`back` `empty`) de `14` bloques hexaédricos (`8` bloques en `cryogen` con `5088` celdas y `6` bloques en `solid` con `1008` celdas), dividiendo los bloques ecuatoriales exactamente en el plano horizontal `z = z_int = -0.0146677 m` de pared a pared y aplicando grading vertical `0.25` hacia la interfaz desde ambos lados y grading radial `0.2` hacia la pared. `checkMesh -allRegions` reporta `Mesh OK.` (`max non-orthogonality = 37.60°` en `cryogen`, `0.50°` en `solid`) y `setFields` selecciona exactamente las `2544/5088` celdas bajo `z_int` sin ningún escalón ni inclinación interfacial.
    2. Se actualizaron `constant/cryogen/thermophysicalProperties.liquid`, `constant/cryogen/thermophysicalProperties.gas` y `system/cryogen/setExprFieldsDict` con las propiedades físicas de LH₂ a ~1 bar (`rho_L(T) = 92.378 - 1.0547*T` -> `66.64332 kg/m³` a `24.4 K`, `Cp_L = 9702 J/(kg·K)`, `mu_L = 1.32e-5 Pa·s`, `kappa_L = 0.101 W/(m·K)`, `Cp_V = 12010 J/(kg·K)`, `Cv_V = 7885.517 J/(kg·K)`, `Href = 445600 J/kg`, `mu_V = 1.408e-6 Pa·s`, `Pr_V = 0.7909`, `p_rgh = 103690.41068 Pa` en líquido y `103699.85173 Pa` en gas).
    3. Se cambió el solver lineal de `"p_rgh.*"` en `system/cryogen/fvSolution` a `PCG` precondicionado por `GAMG` (`DICGaussSeidel`) para superar el piso de estancamiento de `GAMG` puro sin tocar `tolerance = 1e-11` (`relTol = 0`), y se actualizó `system/controlDict` con `deltaT = 1e-4 s`, `maxDeltaT = 0.01 s`, `maxCo = 0.75` y `maxAlphaCo = 0.75`.
    4. Se limpiaron todos los directorios de tiempos previos y logs antiguos, y se ejecutó `./prepare_local.sh` seguido de `decomposePar -allRegions -force` (`848` celdas de fluido y `168` de sólido por procesador en `processor0..5`), dejando el caso listo en `t = 0` para iniciar desde cero.
