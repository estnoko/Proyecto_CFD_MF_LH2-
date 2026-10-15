# Validación: Aydelott (1967), esfera de LH₂ de 23 cm (NASA TN D-4171)

J.C. Aydelott, *Normal gravity self-pressurization of 9-inch (23 cm) diameter spherical liquid
hydrogen tankage*, NASA TN D-4171, 1967. El PDF está en OneDrive:
`MSc/Antonia Camilo/referencias/LH2_Lan/Aydelott 1967.pdf`. No está en el clúster.

Son 21 ensayos de autopresurización **sin venteo**, con distintos llenados, flujos de calor y
calentamiento superior, inferior o uniforme. Duran minutos, no horas, y con calentamiento superior
y uniforme hay transferencia apreciable de energía del vapor al líquido. Por eso sirven para el
fenómeno interfacial de la tesis (reunión 15-10-2026, sección 6).

## Qué hay en esta carpeta

| archivo | qué es |
|---|---|
| `tests/TEMPLATE.json` | ficha de un ensayo; copiar a `tests/<ensayo>.json` y completar **todos** los `TO-FILL` desde el PDF |
| `Aydelott_1967_TEMPLATE.csv` | formato de los datos digitalizados (`t_s,p_Pa`), igual que los CSV de Kang |
| `make_sphere_wedge.py` | genera el `blockMeshDict` de la cuña 2-D axisimétrica de la esfera con su pared: 7 bloques en O-grid, zonas `cryogen` y `solid`, parches de calefactor `wallNorth`, `wallEquator` y `wallSouth` |
| `build_aydelott.py` | arma el caso desde `cvof/template` con la malla, las propiedades de H₂ de CoolProp en saturación y un ajuste de Antoine (error ~1 mK). **Se niega a construir mientras quede un TO-FILL** |
| `mesh_test/` | prueba de la malla (blockMesh + checkMesh por sbatch). El espesor de 1.6 mm es solo un marcador de posición |

## Pasos (orden de la reunión)

1. **Leer el reporte y elegir 2–3 ensayos:** uno con calentamiento superior, uno inferior y uno
   uniforme. Anotar en `tests/<ensayo>.json`, con la tabla o figura de origen en `source`:
   - número del ensayo, llenado y presión inicial;
   - flujo de calor por zona, límite de los calefactores (latitud) y duración;
   - espesor, material y propiedades de la pared;
   - para-H₂ o H₂ normal;
   - el estado inicial.

   **No estimar nada.** Si el reporte no da un valor, el supuesto va escrito en `assumptions`.
2. **Digitalizar p(t)** (y T si existe) en `../Aydelott_1967_<ensayo>.csv`, por ejemplo con
   WebPlotDigitizer. Guardar también la imagen y los puntos de calibración, para que se pueda
   repetir.
3. **Construir tres mallas:**
   ```bash
   for m in coarse medium fine; do
     python3 build_aydelott.py tests/<ensayo>.json cases/<ensayo>_$m --mesh $m
   done
   ```
   El primer caso se termina a mano según su `README.md`, revisándolo con Felipe:
   - diccionarios de propiedades a partir de `properties.json`;
   - condiciones de borde de la pared con flujo fijo por calefactor;
   - setFields en z_int y sondas.

   Después se automatiza para los demás.
4. **Correr por sbatch,** nunca en el nodo de login. Verificar la masa con
   `../../cvof/tools/mass_check.py` y comparar dp/dt con el experimento.
5. **Estudio de malla** con las 3 mallas y GCI, o semirrango si la convergencia es oscilatoria
   (Celik 2008). Va al material suplementario SM2.
6. Registrar los casos en `cvof/paper/cases.json`, bloque `aydelott.tests`, con la ruta del CSV y
   las rutas de las 3 mallas. La figura `aydelott.pdf` se genera sola.

## Decisiones abiertas (para la reunión)

- Estado inicial: el ensayo parte saturado (isotérmico a p0) o con un perfil medido. Si el reporte
  da T(z), se usa ese perfil.
- Calefactores: flujo impuesto en la cara externa de la pared (`externalWallHeatFluxTemperature`,
  modo `flux`), o pared delgada sin resolver. Se recomienda la pared resuelta, por consistencia con
  el tanque de LH₂.
- Malla: el O-grid tiene líneas horizontales solo en el bloque central. Si la interfaz queda en los
  bloques laterales, evaluar un refinamiento local (refineMesh con un cellSet en z_int ± 5 mm).
