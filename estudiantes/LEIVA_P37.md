# LEIVA: P37, modelamiento CFD de la carga y descarga de un tanque de LH₂ en un aeropuerto

Proyecto individual IIQ3843. Antes de empezar, termina `../INSTALACION_IIQ3843.md` hasta que
`tutorial_check.py` diga `ALL CHECKS PASSED`.

Branch personal: `iiq3843/leiva`.

---

## 1. La pregunta (propuesta; ajústala con el profesor en la primera reunión)

En un aeropuerto, el tanque de almacenamiento de LH₂:
- **se carga** desde un camión cisterna;
- **se descarga** hacia los aviones o hacia la red de hidrantes.

En ambas operaciones cambian la presión del tanque, la estratificación térmica y las pérdidas por
evaporación (boil-off y venteo).

Pregunta sugerida: *¿Cómo dependen la presión del tanque y la masa perdida por venteo del caudal y
de la temperatura del LH₂ que entra (subenfriado, saturado o más caliente) durante la carga por
el fondo? ¿Qué pasa con la presión al descargar?*

Entregables mínimos:
- p(t);
- la masa venteada, o la presión si el tanque está cerrado;
- perfiles T(z) del líquido y del vapor;
- campos de T y U cerca de la entrada y de la interfase;
- tasa neta de evaporación o condensación.

Todo comparado entre **2–3 condiciones de operación**.

## 2. Caso base recomendado

Usa el tanque industrial del repositorio, `Kang/tank_h2/LF_30_n3_fine_H2`:
- cilindro de R 1.194 m y H 13.96 m;
- 21 mm de acero;
- 30 % lleno, así que queda espacio para cargar;
- malla con núcleo uniforme, mejor que la del caso LF 0.95 cuando la interfase sube.

```bash
cd ~/cryo-foam/OpenFOAM/non_isobaric/multiphase/cvof
python3 build_cvof_from_ee.py ../Kang/tank_h2/LF_30_n3_fine_H2 cases/P37_base --mesh-scale 0.5 --vent 0.1 --end 30 --write 5 --hours 4 --np 8
```

- **Malla:** usa `--mesh-scale 0.5` (~16k celdas) para desarrollar y 1.0 (~65k) para los
  resultados finales. Compara ambas: ese es tu estudio de malla.
- **`--vent 0.1`:** abre un venteo de 0.1 m de radio en el techo, a presión constante. Sin
  `--vent`, el tanque queda cerrado ("no-vent fill") y la presión sube. Ambos casos son
  interesantes; elige uno como principal.
- Corre primero el caso tal cual, 30 s y sin entrada. Revísalo con `../tools/tutorial_check.py`.
  Es tu referencia antes de agregar la carga.

## 3. Agregar la línea de carga o descarga (puerto en el fondo)

El tanque base no tiene entradas. El convertidor ya sabe abrir un venteo en el techo (`--vent`).
La idea es repetir lo mismo en el **fondo**. Un cambio a la vez, cada uno con una corrida corta:

1. **Abrir el puerto en la malla.** En `system/topoSetDict` del caso, el conjunto
   `botwallCellSet` es la pared del fondo:
   `box (0 -0.01 0) (1.215 0.01 0.021)`. Cambia el primer 0 por el radio del puerto, por ejemplo
   `0.05` para una línea de 0.1 m. Las celdas con r < R_p del fondo pasan a ser fluido, y las caras
   del parche `bottom` en esa zona quedan en la región `cryogen`.
2. **Cambiar el tipo del parche.** En `submit.sh`, después de `splitMeshRegions`, copia la línea
   `sed` que el convertidor usa para el venteo y cambia `top` por `bottom`. Así el parche queda
   como `patch` y deja de ser `wall`.
3. **Condiciones de borde del puerto** en cada archivo de `0.orig/cryogen/`, con una entrada
   `bottom`:

   | campo | carga (entra líquido) | descarga (sale líquido) |
   |---|---|---|
   | U | `flowRateInletVelocity; massFlowRate constant <ṁ_cuña>; rho rho;` | `flowRateOutletVelocity; massFlowRate constant <ṁ_cuña>; rho rho;` |
   | alpha.liquid | `fixedValue; value uniform 1;` | `zeroGradient;` |
   | T | `fixedValue; value uniform <T_entrada>;` | `zeroGradient;` |
   | p_rgh | `fixedFluxPressure; value uniform <p0>;` | `fixedFluxPressure; value uniform <p0>;` |
   | p | `calculated; value uniform <p0>;` | igual |
   | k, omega | `inletOutlet` con un valor de entrada pequeño (como en el venteo) | `zeroGradient;` |
   | nut, alphat | `calculated; value uniform 0;` | igual |

   Verifica los nombres exactos de las condiciones con
   `foamSearch $FOAM_SRC "*.C" typeName | grep -i flowRate`, o pídeselos a Claude, antes de usarlos.
4. **El caudal es el de la cuña, no el del tanque.** La malla es una cuña de **0.41°**: fracción
   0.00115 del tanque completo. Si quieres 1 kg/s de carga, en el parche va
   `massFlowRate 1.15e-3`. Calcula la fracción exacta con
   `python3 -c "import sys; sys.path.insert(0,'../paper'); import foamio as f; print(f.wedge_fraction(f.geometry('cases/P37_base','cryogen')))"`.
5. **Registrar los flujos.** Agrega a `system/controlDict` un `surfaceFieldValue` sobre el parche
   `bottom` con `operation sum; fields (rhoPhi);`. Copia el bloque `ventFlux` que el convertidor
   escribe para el techo y cambia el parche.

## 4. Lo que hay que vigilar (trampas específicas de este proyecto)

- **Balance de masa con flujos abiertos.** `mass_check.py` supone un tanque cerrado. Aquí
  verifica m(t) − m(0) = ∫(ṁ_entrada − ṁ_venteo) dt. Usa el inventario
  (`postProcessing/cryogen/inventory`) y los dos `surfaceFieldValue`. El error debe ser < 0.1 %
  de la masa cargada.
- **El paso de tiempo lo fija el chorro, no la interfase.** Con una velocidad de entrada u y celdas
  de tamaño Δx cerca del puerto, dt ≈ 0.5 Δx/u. Ejemplo: 1 kg/s de LH₂ (~52 kg/m³) por una línea
  de 0.1 m da u ≈ 2.4 m/s, y con celdas de 15 mm resulta dt ≈ 3 ms. Un puerto más ancho (difusor)
  baja u y el costo. Estima esto **antes** de pedir horas.
- **La interfase sube durante la carga.** El refinamiento que trae la malla queda en la altura
  inicial (4.2 m). Cuando la interfase sale de esa zona, queda en celdas de ~18–36 mm. Para el
  balance global sirve, pero no esperes resolver capas límite de la interfase.
- **Escala de tiempo.** El tanque tiene 62.5 m³. Cargar de 30 % a 90 % son ~2000 kg, unos 35 min a
  1 kg/s. Simula una **ventana representativa** (por ejemplo 2–5 min) y extrapola tasas. Una
  alternativa es un caudal mayor justificado por números adimensionales (Froude del chorro,
  Jakob del subenfriamiento).
- **Propiedades del H₂.** El caso base está a 882 kPa y 30.5 K, y su vapor es gas ideal. Ese gas
  subestima la densidad del vapor en un 41 % a 882 kPa, en un 19 % a 300 kPa y en un 12 % a
  150 kPa (comparado con CoolProp). Para un proyecto sobre presión y venteo:
  1. Cambia el vapor a **Peng–Robinson** (error < 3 % a 882 kPa y < 0.3 % a 1.5–3 bar). OpenFOAM
     v2506 solo compila Peng–Robinson con `polynomial` + `hPolynomial`, o con `sutherland` +
     `hConst`. **No** lo compila con `const` + `hConst`, que es lo que trae el caso E-E. En
     `constant/cryogen/thermophysicalProperties.gas`:
     ```
     thermoType { type heRhoThermo; mixture pureMixture; transport polynomial;
                  thermo hPolynomial; equationOfState PengRobinsonGas; specie specie;
                  energy sensibleEnthalpy; }
     mixture
     {
         specie          { molWeight 2.01588; }
         equationOfState { Tc 33.144; Pc 1.2964e6; Vc 0.06451; omega -0.219; }   // H2 (CoolProp)
         thermodynamics  { Hf 0; Sf 0; CpCoeffs<8> (10311 0 0 0 0 0 0 0);       // cp de GAS IDEAL
                           Tref 30.53712; Href 266841.7; }                     // revisar Href
         transport       { muCoeffs<8> (1.795e-6 0 0 0 0 0 0 0); kappaCoeffs<8> (0.0408 0 0 0 0 0 0 0); }
     }
     ```
     Peng–Robinson agrega la entalpía de desviación. Por eso el cp va **de gas ideal** (CoolProp
     `CP0MASS`, 10.3 kJ/kg K), no el cp real (36 kJ/kg K a 882 kPa). Si pones el real, el calor se
     cuenta dos veces. μ y k corresponden al vapor saturado a 882 kPa; cámbialos si cambias la
     presión.
  2. Si quieres operar a 1–3 bar, como un tanque de aeropuerto, regenera las propiedades del
     líquido y la curva de Antoine a esa presión. La función `props()` de
     `../verification/Aydelott_1967/build_aydelott.py` lo hace con CoolProp. Actualiza `T0` y
     `p0` en `setExprFieldsDict`.
  3. Comprueba en el log (`h_fg min/max`) que el calor latente coincide con CoolProp: 279 kJ/kg a
     882 kPa y 413 kJ/kg a 300 kPa. Si no coincide, ajusta `Href` del vapor. Haz una corrida de
     10 s después de cada cambio de propiedades.
- **Calor externo.** El caso base usa U_ext de 0.21 / 3.12 W/m²K, unos 10 kW hacia el acero: alto
  para un tanque de LH₂ bien aislado. Decide (y justifica) si lo mantienes o lo bajas. Las líneas
  `scalar U_ext = ...` están en `0.orig/solid/T`.

## 5. Plan sugerido

| semana | hito | chequeo |
|---|---|---|
| 1 | instalación y tutorial | `tutorial_check.py` PASS |
| 2 | caso base P37 (×0.5, ventilado, sin entrada), 30 s | tutorial_check PASS; anota el costo |
| 3 | puerto en el fondo + carga corta (30 s) | balance de masa < 0.1 %; el chorro se ve en U |
| 4 | propiedades (Peng–Robinson, presión de operación) | h_fg y ρ_V contra CoolProp |
| 5–6 | corridas de carga: 2–3 condiciones (T_entrada o caudal), ventana de 2–5 min | p(t), masa venteada, T(z) |
| 7 | descarga (opcional): una corrida | p(t) cerrado, o venteo inverso |
| 8 | malla ×1 en la condición principal; figuras y reporte | diferencia entre mallas < 5 % en p(t) |

Costo orientativo, con ~0.05 h-núcleo por s simulado sin chorro en ×0.25: ×0.5 con chorro puede
llegar a 0.5–2 h-núcleo por s simulado. Una ventana de 5 min costaría entonces ~150–600
h-núcleo. **Mide el costo en la corrida de 30 s antes de planificar.**

## 6. Lecturas sugeridas (búscalas y verifícalas; no cites sin leer)

- Pérdidas por boil-off a lo largo de la cadena del LH₂ (incluye la transferencia camión–tanque):
  G. Petitpas, LLNL, informe técnico de 2018 sobre *boil-off losses along the LH₂ pathway*.
  Verifica el título y el número exacto.
- *No-vent fill* de tanques criogénicos (programas de NASA): carga por el fondo frente a spray
  superior.
- Para el modelo: `../OpenFOAM/non_isobaric/multiphase/cvof/README.md` y la skill
  `parfit_cryotank` (trampas 24, 35 y 36).

## 7. Bitácora

Una entrada fechada por sesión: qué se corrió, job id, chequeos, decisiones y por qué. La más
nueva, abajo.

- **(fecha)**: instalación; hash del solver: ...; tutorial: ...
