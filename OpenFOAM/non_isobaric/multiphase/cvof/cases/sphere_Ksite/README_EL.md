![alt text](<CR2 (1).png>)
## Tecnología e impacto en la transición energética
##### Proyecciones globales estiman que la temperatura global se alzará 2,5 grados celsius al final del siglo si se mantiene la producción actual, donde las emisiones de quema de combustibles fósiles representan la emisión de 31,5 giga toneladas de CO2. Esta problemática ha impulsado la búsqueda de nuevas fuentes de energía sustentable, dentro de las potenciales alternativas, el hidrógeno verde destaca por minimizar la liberación de $CO_2$ durante su producción, gran abundancia en la tierra, bajo peso químico y elevada densidad energética. 
##### Enfocándose en la relevancia de esta fuente energética en Chile, el 20 de diciembre de 2024 se lanzó el Plan de Desarrollo Logístico (PDL), el cual busca colocar a Chile como líder global en la industria, con proyecciones de hasta 52 GW de capacidad instalada y exportaciones anuales superiores a 23 millones de toneladas.
##### Actualmente, uno de los principales desafíos que enfrenta los Magallanes para volverse agente clave mundial es su gran aislamiento geográfico, donde producto de la gran volatilidad del hidrógeno, el transporte de este por largas distancias requiere un almacenamiento en condiciones criogénicas (-253°C) para que el hidrógeno se encuentre en estado líquido. Dentro de los estanques de almacenamiento se producen diversos fenómenos como la estratificación térmica y la auto presurización, esto lleva a que se vuelva crucial el modelamiento del sistema para así poder comprender, analizar y optimizar el transporte de LH2 para minimizar pérdidas de hidrógeno líquido.
##### referencias bibliográficas:
[referencia 1](https://www.mdpi.com/2673-4141/6/4/122)
[referencia 2](https://www.sciencedirect.com/science/article/pii/S0360319923061268)
[referencia 3](https://www.sciencedirect.com/science/article/pii/S0017931025014024#b23)
[prensa](https://planeamiento.mop.gob.cl/magallanes-lanza-plan-de-desarrollo-logistico-para-impulsar-el-hidrogeno-verde-y-la-conectividad-regional/)


## Brecha, modificación y resultado principal
##### Analizando un paper en que se recompilaron 80 investigaciones relacionadas al modelamiento del almacenamiento de LH2, se identificaron 7 fenómenos principales en los diversos estudios, siendo estos: transferencia de calor, transferencia de masa, estratificación térmica y auto presurización, venteo y despresurización, "sloshing"; operaciones de transferencia de LH2 y "Flash boiling" y recuperación de presión.
##### A pesar de que todos los fenómenos han sido analizados en distintos papers, una cantidad limitada de estos terminan siendo validados, esto se debe a un conjunto de factores, dentro de los cuales uno de los más relevantes es que la mayoría de las investigaciones analizan uno de los fenómenos de manera aislada, lo cual es muy alejado de la realidad ya que la mayoría de los fenómenos que ocurren en el sistema son interdependientes entre sí, siendo un claro ejemplo la transferencia de energía desde el exterior hacia las paredes internas del estanque, que lleva al calentamiento del líquido en contacto directo con la pared y su posterior elevación mediante fuerzas boyantes (transferencia de momentum) que lleva a la posterior evaporación en la interfase líquido-vapor. 
##### Esta clara brecha lleva a la propuesta del repositorio, generar un modelo CFD (siendo este el modelo más utilizado entre los 80 papers, siendo utilizado en 29 de estos) que sea capaz de capturar la transferencia de energía, la transferencia de masa y la estratificación térmica y auto presurización simultáneamente en un tanque esférico en 2D. Donde se logró simular con éxito, con la ayuda de algunas herramientas del repositorio cryo-foam que serán explicadas en métodos numéricos, el comportamiento de un estanque de almacenamiento de LH2 durante 600 segundos.

## Reproducibilidad y verificación
##### Primero se declara el entorno en el que se trabajó: Sistema operativo (Linux / WSL2 o clúster NLHPC Leftraru), OpenFOAM v2512 (o v2506 en Leftraru), gcc, OpenMPI (mpirun -np 6), binario compilado chtMultiRegionCompressibleInterFoam (wmake desde OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam), Python 3 (numpy, matplotlib) y ParaView 5.11+ (Case Type = Decomposed Case o tras reconstructPar -allRegions)
##### Con respecto a como visualizar los resultados, la simulación en sí ya fue corrida en el directorio entregado, por lo que si solo se quieren revisar los resultados de la simulación por 600 segundos, solo hay que seguir los siguientes comandos en el terminal:
##### cd ~/cryo-foam/OpenFOAM/non_isobaric/multiphase/cvof/cases/sphere_Ksite
##### paraview sphere_Ksite.foam &
##### Posterior a esos comandos se encontrará en paraview, donde solo necesita apretar en apply y podrá observar los diversos perfiles termodinámicos obtenidos de la simulación
##### En caso de que se quiera realizar la simulación desde cero, tendría que seguir los siguientes pasos:

##### 1. Activar el entorno de OpenFOAM y compilar el solver personalizado (solo se realiza la primera vez):

##### source /usr/lib/openfoam/openfoam2512/etc/bashrc
##### cd ~/cryo-foam/OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam
##### wmake

##### 2. Limpiar corridas previas, generar la malla 2-D completa e inicializar los campos de sphere_Ksite:

##### cd ~/cryo-foam/OpenFOAM/non_isobaric/multiphase/cvof/cases/sphere_Ksite
##### ./prepare_local.sh
##### tail -n 3 log.checkMesh                     
##### El último comando es para verificar que salga "Mesh OK" en ambas regiones

##### 3. Descomponer el dominio en 6 subdominios para ejecución paralela (MPI):

##### decomposePar -allRegions -force > log.decomposePar 2>&1
##### habría que modificar esta etapa en caso de que el computador utilizado no pueda operar con 6 procesadores

##### 4. Lanzar la simulación transitoria hasta $t = 600\;\text{s}$:

##### nohup ./run_local.sh > log.run 2>&1 &

##### 5. Reconstruir los tiempos paralelos (opcional si se prefiere abrir como `Reconstructed Case` en lugar de `Decomposed Case`) y abrir las figuras en ParaView:

##### reconstructPar -allRegions
##### paraview sphere_Ksite.foam &


## Análisis e interpretación de resultados
##### Tal como se mencionó previamente, este proyecto no presentaba un código/modelo base en cual basarse, debido a esto, se realizará la comparación de los resultados con un paper del 2024 (utilizado en las referencias del comienzo del README) que también simuló el mismo estanque esférico K_site que se simuló en este proyecto, con la principal diferencia siendo que el modelo del paper es un modelo termodinámico 0-D de no equilibrio con datos experimentales. Este caso fue escogido ya que los datos del estanque K_Site fueron extraídos de este paper en específico, por lo que compararlos es válido, y además para demostrar el potencial que tiene una simulación CFD 2D-3D con respecto a la complejidad de fenómenos que puede capturar en comparación a modelos de menor dimensión, cabe destacar que solo se compararon datos que se podía determinar/extraer de ambos proyectos.

| Métrica de rendimiento | Caso Base: Wang & Mérida (2024) / Exp. K-Site (Fig. 6) | Caso Nuevo: CFD 2-D `sphere_Ksite` (directo, 0–600 s) |
|---|---|---|
| **Tasa de autopresurización $dP/dt$** | $1{,}68\;\text{Pa/s}$ ($6{,}05\;\text{kPa/h}$, $0\text{--}400\;\text{min}$)<br>$1{,}61\;\text{Pa/s}$ ($5{,}78\;\text{kPa/h}$, global) | $0{,}292\;\text{Pa/s}$ (media $0\text{--}600\;\text{s}$)<br>**$0{,}428\;\text{Pa/s}$** ($450\text{--}600\;\text{s}$) |
| **Calentamiento del vapor $dT_v/dt$** | $1{,}65\;\text{K/h}$ ($0\text{--}400\;\text{min}$) | $0{,}289\;\text{K/h}$ (media vapor)<br>$0{,}605\;\text{K/h}$ (ápice domo) |
| **Calentamiento del líquido $dT_l/dt$** | $0{,}114\;\text{K/h}$ ($0\text{--}1000\;\text{min}$) | $0{,}026\;\text{K/h}$ |
| **Razón de calentamiento $\Delta T_v / \Delta T_l$** | **$14{,}5$** | **$11{,}2$** (media) / $23{,}5$ (ápice) |
| **Calor absorbido por pared sólida** | $0\,\%$ (pared no modelada) | **$69{,}6\,\%$** acumulado ($0\text{--}600\;\text{s}$)<br>**$50{,}0\,\%$** instantáneo en $t = 600\;\text{s}$ |
| **Estratificación espacial en vapor** | No resuelta (modelo 0-D homogéneo) | **Resuelta:** $+0{,}0566\;\text{K}$ (domo vs interfaz en $600\;\text{s}$) |
| **Parámetros empíricos ajustados** | 3 coeficientes ajustados ($f_l=4$, $f_v=1$, $h_i=0{,}5$) | **0** ($C_{\text{int}} = 1{,}0$ geométrico) |

##### Observando los resultados, lo primero que se puede apreciar es cómo el modelo CFD diseñado es capaz de capturar el fenómeno de estratificación espacial en vapor (cima del estanque en comparación con la interfaz del estanque) y el calor absorbido por la pared sólida, mientras que el modelo 0D no, esto es consistente con la brecha que se había identificado de que muchas investigaciones de la literatura limitan su alcance de capturar diversos fenómenos que ocurren en un estanque de almacenamiento de LH2 mientras que el modelo diseñado muestra potencial de capturar diversos fenómenos simultáneamente. Observando el calentamiento del vapor y el calentamiento del líquido se aprecia que estos presentan un valor mucho más alto que el de la esfera modelada en este proyecto, esto también es consistente con lo que se esperaría de los dos modelos, al no considerar la pared sólida, por ende llevando a que el calentamiento externo hacia el fluido sea inmediato, el sistema presenta un calentamiento mucho más rápido que el modelo CFD, donde el calentamiento del fluido 'cryogen' ocurre gradualmente mediante la conducción del sólido desde la pared externa hacia la interna, cabe destacar que el comportamiento del modelo CFD es más acercado a la realidad que el comportamiento de calentamiento instantáneo del paper. Otro detalle clave a mencionar es cómo la razón de calentamiento es constante en el caso base (14,5) mientras que el CFD 2-D presenta de manera bien pronunciada la razón calculada con la temperatura media del vapor y la razón en la cima del estanque, confirmando nuevamente que el modelo propuesto sí es capaz de capturar el comportamiento estratificado a lo largo de la simulación. Por último, cabe destacar que la tasa de autopresurización (que es relevante como una métrica de rendimiento, ya que se relaciona directamente con el tiempo que puede pasar antes de necesitar ventear el sistema) es significativamente menor en el estanque simulado en este proyecto en comparación al de la literatura, debiéndose esto nuevamente a que como el calentamiento es más lento en este primero, este también presenta incrementos de presión producto de estos calentamientos (expansiones) más graduales.
## Conclusiones y trabajo futuro
##### Se puede concluir que se logró modelar un estanque de almacenamiento de LH2 en 2D de manera exitosa, cumpliendo con los criterios de consistencia termodinámica (test de conservación de masa total y balance global de energía con error significativamente menor al 1%) y siendo capaz de capturar perfiles termohidrodinámicos de interés como se logró observar en la imagen de resultados principales, siendo un modelo capaz de simular el comportamiento multifásico con calor conjugado en 2-D, capturando fenómenos como la autopresurización y la estratificación térmica. Actualmente el trabajo a futuro sería resolver las limitaciones computacionales que no permitieron modelar un modelo 3-D y lograr realizar esa modelación, para capturar la completa complejidad espacial del sistema real. También sería de interés complejizar más el sistema para incluir fenómenos que no fueron incluidos en la simulación pero podrían ser de interés como el sloshing o el transporte de LH2, permitiendo obtener un modelo más complejo, sin comprometer la estabilidad actual.

## Declaración de uso de IA
##### Antigravity fue utilizado para asistir en la creación del modelo, esto fue realizado principalmente mediante dos prompts documentados (bitacora_prompt_LH2_7_NOV.md y bitacora_prompt_explain_all.md) y un prompt que fue realizado por el profesor en la primera reunión del proyecto que no fue documentada.
##### Con respecto al uso de AI para la creación de los documentos evaluados o el esquema, solo se genero un prompt para agregar tildes/corregir errores ortograficos, ya que debido al limitado tiempo de la entrega (menos de una semana para entregarlo) no alcanzo el tiempo para agregarlas manualmente. La IA es una muy buena herramienta que hay que saber usar con criterio, para labores tediosas que no requieren mucho analisis (como corregir faltas ortograficas o tildes) es muy util para asi poder dedicarle el tiempo personal a escribir los parrafos y analizar los resultados, se adjunta el prompt entregado a Antigravity GEMINI 4 Hydrogen:Puedes leer modelo.md, metodos_numericos.md y README_EL.md del directorio k_site y agregar tildes y arreglar cualquier falta ortografica que veas pls? NO MODIFIQUES NADA EN RELACIÓN A CONTENIDO O ESTRUCTURA/REDACCIÓN, solo las dos cosas que te solicite