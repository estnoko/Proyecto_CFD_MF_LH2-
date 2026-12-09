## Descripción del modelo físico
##### El estanque esférico de almacenamiento de LH2 fue simulado en base al caso experimental real de la NASA, siendo este el estanque K-site. La principal razón por la que se escogió este sistema como referencia es que fue el experimento utilizado en todas las investigaciones de estanques esféricos LH2 encontrados durante la etapa de búsqueda bibliográfica, por lo que este sistema no solo permite basar la simulación en un estanque real para validar resultados, sino que además permite comparar directamente los resultados con diversos papers presentes en la literatura. 
##### El estanque K-site es un estanque esférico cerrado con un diámetro interior de 2,2 metros y una pared de espesor de 2,08 milímetros, también presenta un llenado de líquido (alpha) igual al 49%. También se utilizaron las condiciones iniciales de este experimento, siendo la presión inicial de 103,7 kilopascales, una temperatura inicial de 24,4 K y un flujo de calor externo de 3,5 Watts por metro cuadrado.
##### Entrando ya en la física del sistema de interés, en la simulación se trabajó con 3 de los 7 fenómenos principales al trabajar en almacenamiento de LH2. El primero es la transferencia de calor conjugado entre la pared sólida y el fluido. La transferencia inicia con el calentamiento de la pared externa del estanque (que en esta simulación se modeló como una condición de borde), donde posteriormente mediante conducción se calienta la pared interna, lo cual lleva al calentamiento del líquido en contacto directo con la pared interna. Este calentamiento del líquido lleva a la transferencia de energía mediante convección natural, donde las fuerzas boyantes impulsadas por el cambio de densidad del líquido calentado impulsa el líquido caliente hacia la interface líquido-gas.
##### Otro fenómeno principal que se modela es la transferencia de masa, el cual se presencia mediante la condensación y evaporación en la interface líquido-vapor del sistema producto principalmente del ingreso de calor hacia el tanque, donde los coeficientes de transferencia de masa se vuelven crucial para el modelado de este fenómeno.
##### El último fenómeno relevante simulado corresponde a la estratificación térmica y la auto presurización, los cuales también son fenómenos directamente causados por la transferencia de energía y masa dentro del estanque de almacenamiento.Donde la estratificación térmica corresponde a la creación y posterior aumento gradual de espesor de una zona diferenciada de líquido caliente en la parte superior del líquido principal isotérmico, lo cual conduce a un gradiente vertical de temperatura en el líquido, mientras que la presurización de debe al calentamiento y posterior expansión de los fluidos dentro del estanque.
##### Con respecto a los supuestos, el más relevante es que se trabajó con una esfera 2D en lugar de una esfera en 3D, este supuesto fue realizado principalmente para reducir el costo computacional, ya que inicialmente se realizó una simulación en 3D, pero incluso la simulación de 5 segundos tardó horas, aunque cabe destacar que ese tiempo de corrida excesivo se debía principalmente a un error en los archivos, aun así se optó trabajar en 2D para presentar corridas más rápidas y así errores en el código no implicaban pérdidas de horas de trabajo. Otro supuesto principal fue ignorar los aportes de radiación a la transferencia de energía, lo cual se realizó principalmente debido a que la mayoría de la literatura analizada también la ignoraba y también debido a que el aporte de este era despreciable frente al aporte de convección y conducción del sistema, llevando a que a la hora de realizar el código con asistencia AI, se concluya que el aporte numérico de esta es despreciable.
##### Los últimos supuestos principales están relacionados a tratar el vapor como gas ideal compresible y suponer que algunas propiedades de transporte son constantes. Lo primero se realiza para simplificar los cálculos y debido a la presión de operación encontrándose muy alejado de la condición crítica (P/Pc=0,08) y un factor de compresibilidad cercano a 0,96. Lo segundo se realiza debido al bajo rango de temperatura en el que se opera (entre 24,4 y 24,6 K).
##### Referencias
[referencia 1](https://www.mdpi.com/2673-4141/6/4/122)
[referencia 2](https://www.researchgate.net/publication/24326918_Self-pressurization_of_a_flightweight_liquid_hydrogen_storage_tank_subjected_to_low_heat_flux#:~:text=The%20LH2%20test%20tank%20is%20constructed%20of,the%20wall%20is%202.08%20mm%20thick%20except)
[referencia 3](https://www.sciencedirect.com/science/article/pii/S0360319925000382)


## Esquema Físico
![alt text](esquema_fisico.png)

## Descripción del modelo matemático



### 1. Formulación multifásica VoF y propiedades de mezcla
##### En el enfoque VoF, una parte crucial del sistema es que cada celda computacional presenta una fracción de vapor y líquido, dependiendo del punto del sistema en que se encuentre. Lo relevante de esta aplicación es que permite resolver el sistema en conjunto (no resolver el vapor y el líquido por separado), siendo esto crucial para acoplar los fenómenos en la simulación. Producto de esta metodología, se presentan a continuación propiedades termofísicas relevantes del sistema ponderadas por la fracción de vapor y líquido correspondiente:

$$\rho = \alpha_l \rho_l + \alpha_v \rho_v, \qquad \rho c_p = \alpha_l \rho_l c_{p,l} + \alpha_v \rho_v c_{p,v}$$

$$\mu = \alpha_l \mu_l + \alpha_v \mu_v, \qquad k = \alpha_l k_l + \alpha_v k_v$$
##### Donde las propiedades calculadas son la densidad, capacidad calorífica volumétrica, viscosidad dinámica y conductividad térmica, respectivamente.

### 2. Ecuaciones de conservación

#### 2.1. Conservación de masa y transporte de fase ($\alpha_l$)
##### Una parte crucial que se debe calcular durante la simulación es cómo va variando el alpha del sistema (evolución de la altura de la interface líquido-vapor del sistema, que inicia con un alpha=0,49 como se indicó en anteriormente). Para este sistema se considera la ecuación de transporte de la fracción volumétrica líquida que considera la compresibilidad y cambios de fase para ir actualizando el avance de la interfaz líquido-vapor.

$$\frac{\partial \alpha_l}{\partial t} + \nabla \cdot (\alpha_l \mathbf{U}) + \nabla \cdot \left[\alpha_l (1 - \alpha_l)\mathbf{U}_r\right] = -\frac{\alpha_l}{\rho_l}\frac{D\rho_l}{Dt} - \frac{\dot{m}_{lv} - \dot{m}_{vl}}{\rho_l}$$
##### Esta ecuación rastrea en el tiempo dónde está el líquido y cómo se mueve el nivel de la interfaz, donde el primer término mide cómo va cambiando la fracción de líquido en una celda a lo largo del tiempo, el segundo término indica cómo se va movilizando el líquido dentro de la celda producto del movimiento del fluido ($\mathbf{U}$), el tercer término representa la compresión artificial insertada para poder generar la interfaz nítida para una simple interpretación y visualización de la simulación en ParaView. Finalmente, el cuarto término representa la dilatación térmica del líquido y el último el cambio de volumen por cambio de fase (evaporación y condensación afectarán este término).
##### Luego también se diseñó una ecuación que indica la continuidad global del fluido (tanto la fase líquida como la fase gaseosa) considerando los fenómenos compresibles que ocurren en el sistema:

$$\nabla \cdot \mathbf{U} = -\left(\frac{\alpha_l}{\rho_l}\frac{D\rho_l}{Dt} + \frac{\alpha_v}{\rho_v}\frac{D\rho_v}{Dt}\right) + (\dot{m}_{lv} - \dot{m}_{vl})\left(\frac{1}{\rho_v} - \frac{1}{\rho_l}\right)$$
##### El término izquierdo representa la tasa de expansión volumétrica local del flujo, mientras que en la derecha se encuentran dos conjuntos de términos principales, el primer conjunto representa la expansión/compresión de cada fase al cambiar su densidad por temperatura o presión y el segundo conjunto corresponde a la expansión producto de cambio de fase.

#### 2.2. Conservación de momentum
##### Tal como se observó en los resultados presentados en el comienzo del README, el fluido del sistema presenta claros perfiles de velocidad, tanto en la fase vapor como en la fase líquida, el perfil hidrodinámico es descrito mediante la ecuación de momentum de Navier-Stokes multifásica compresible en su formulación de presión modificada:

$$\frac{\partial (\rho \mathbf{U})}{\partial t} + \nabla \cdot (\rho \mathbf{U}\mathbf{U}) - \nabla \cdot \left[\mu_{\text{eff}}\left(\nabla \mathbf{U} + (\nabla \mathbf{U})^T - \frac{2}{3}(\nabla \cdot \mathbf{U})\mathbf{I}\right)\right] = -\nabla p_{\text{rgh}} - (\mathbf{g}\cdot\mathbf{x})\nabla \rho$$

##### El primer término corresponde a la tasa de acumulación de la cantidad de movimiento, el segundo término corresponde al transporte convectivo natural presente en el sistema (directamente conectado con la transferencia de energía y de masa que ocurre en el sistema) y el tercer término presente en la parte izquierda de la ecuación corresponde a los esfuerzos viscosos, donde los términos adicionales presente en este tercer conjunto está relacionado a la compresibilidad del fluido ($\mathbf{U}$). Luego el primer término de la derecha corresponde a la fuerza ejercida por los gradientes de presión modificada ($p_{\text{rgh}} = p - \rho(\mathbf{g}\cdot\mathbf{x})$), la cual corresponde a la presión total menos el peso hidrostático de la columna y finalmente el último término corresponde a las fuerzas boyantes (diferencias de densidad producto al calentamiento del fluido en contacto con las paredes internas).

#### 2.3. Conservación de energía en el fluido (`cryogen`)
##### Aquí es importante destacar que en el directorio se trabaja con dos sub carpetas principales, una carpeta 'cryogen', donde se presenta la configuración completa del fluido (estado líquido y vapor) y una carpeta 'solid' donde se trabaja con la pared sólida del sistema, con esto aclarado, a continuación se presenta la ecuación de conservación de energía en el fluido y en la pared sólida.


$$\rho c_p \left(\frac{\partial T}{\partial t} + \mathbf{U} \cdot \nabla T\right) = \nabla \cdot \left(k_{\text{eff}} \nabla T\right) + \alpha_v \frac{Dp}{Dt} - h_{fg}\left(\dot{m}_{lv} - \dot{m}_{vl}\right)$$
##### Esta ecuación corresponde a la primera ley de la termodinámica para el líquido y vapor, donde esta ecuación es crucial para la posterior visualización del perfil de temperatura del fluido en ParaView. El primer gran conjunto de términos a la izquierda corresponde a la tasa de cambio de la energía sensible y el calor transportado por convección natural, luego el primer término de la derecha corresponde a la difusión de calor por conducción molecular y mezcla turbulenta, el cuarto término corresponde al trabajo de compresión (producto al supuesto de que el líquido es incompresible, este término se multiplica por la fracción de vapor exclusivamente) y el último término corresponde al calor latente en la interfaz.

#### 2.4. Conservación de energía en la pared sólida (`solid`)
##### Es importante recordar que el calor exterior que ingresa a la pared externa del estanque de almacenamiento de LH2 es modelado mediante la condición de Robin en condiciones de borde, por lo que la ecuación de transporte de energía del sólido corresponde a la conducción a lo largo del grosor de este.

$$\rho_s c_{p,s} \frac{\partial T_s}{\partial t} = \nabla \cdot \left(k_s \nabla T_s\right)$$
##### En esta ecuación que modela cómo se va calentando la pared metálica, el término de la izquierda representa la energía térmica almacenada en la inercia térmica de la pared (calor que el propio acero absorbe para subir su temperatura $T_s$), y el término derecho corresponde a la conducción térmica desde la superficie externa de la pared hacia la interna.


### 3. Ecuaciones constitutivas
##### A continuación se presentan las ecuaciones constitutivas más relevantes del sistema que asisten en la solución del sistema

#### 3.1. Transferencia de masa interfacial (cierre de Fourier / *Modified Energy Jump*)
##### Esta ecuación se utiliza para calcular cuánta masa se evapora/condensa por unidad de volumen y tiempo, esta ecuación se aplica específicamente en las celdas que se encuentren en la interfaz.

$$\dot{m}_{lv} - \dot{m}_{vl} = C_{\text{int}}\frac{2\,k_{\text{eff}}\,a_i^2\,\left(T - T_{\text{sat}}(p)\right)}{h_{fg}}, \qquad a_i = \frac{A_{\text{iso},\,\alpha_l=0{,}5}}{V_{\text{celda}}}$$

##### Enfocándose en los términos de la derecha (el término de la izquierda es la transferencia de masa interfacial), $T - T_{\text{sat}}(p)$ corresponde a la fuerza impulsora térmica, donde si la celda interfacial está más caliente que su temperatura de saturación, ocurrirá evaporación, mientras que si la temperatura es menor, ocurrirá condensación. $k_{eff}a_i^2$ corresponde a la conductancia térmica hacia la interfaz, donde $a_i^2$ se calcula directamente con información del sistema, en lugar de usar datos empíricos. $C_{int}$ está fijado en 1 (sin ajuste empírico) y $h_{fg}$ corresponde a la entalpía latente de vaporización.

#### 3.2. Curva de equilibrio líquido-vapor (ecuación de Antoine)
##### La ecuación clásica con parámetros empíricos que permite obtener presiones de saturación a partir de la presión local.

$$\ln\!\left(p_{\text{sat}}\;[\text{Pa}]\right) = A + \frac{B}{T_{\text{sat}} + C}$$

##### con coeficientes $A = 18{,}6732445$, $B = -228{,}86545\;\text{K}$ y $C = 7{,}726\;\text{K}$.

#### 3.3. Ecuaciones de estado y propiedades termofísicas
##### Ecuaciones para determinar cómo cambia la densidad del fluido a medida que cambia la presión y la temperatura del sistema (clave para la flotabilidad y autopresurización del sistema).

- **Fase líquida ($\text{LH}_2$):**
$$\rho_l(T) = 92{,}378 - 1{,}0547\,T \quad [\text{kg/m}^3]$$
##### Donde $c_{p,l} = 9702\;\text{J/(kg}\cdot\text{K)}$, $\mu_l = 1{,}32\times 10^{-5}\;\text{Pa}\cdot\text{s}$ y $k_l = 0{,}101\;\text{W/(m}\cdot\text{K)}$ ($\rho_l(24{,}4\;\text{K}) = 66{,}643\;\text{kg/m}^3$).

- **Fase vapor ($\text{H}_2$, gas ideal compresible):**
$$\rho_v(p, T) = \frac{p\,M}{R_u\,T}$$
##### Donde $M = 2{,}01588\;\text{g/mol}$ es la masa molar del $\text{H}_2$ y $R_u = 8{,}31446\;\text{J/(mol}\cdot\text{K)}$ es la constante universal de los gases ($\rho_v(103{,}7\;\text{kPa}, 24{,}4\;\text{K}) = 1{,}0304\;\text{kg/m}^3$), con $c_{p,v} = 12\,010\;\text{J/(kg}\cdot\text{K)}$, $c_{v,v} = 7885{,}5\;\text{J/(kg}\cdot\text{K)}$, $\mu_v = 1{,}408\times 10^{-6}\;\text{Pa}\cdot\text{s}$ y $\text{Pr}_v = 0{,}7909$ ($k_v = 0{,}02138\;\text{W/(m}\cdot\text{K)}$).

- **Pared sólida (acero inoxidable):** propiedades constantes $\rho_s = 7930\;\text{kg/m}^3$, $c_{p,s} = 500\;\text{J/(kg}\cdot\text{K)}$ y $k_s = 15{,}0\;\text{W/(m}\cdot\text{K)}$.

#### 3.4. Modelo de turbulencia ($k\text{-}\omega\text{ SST}$ con amortiguamiento por flotabilidad)
##### Esta ecuación se utiliza para cuantificar cuánta mezcla adicional genera mezcla en el flujo, permitiendo obtener la viscosidad turbulenta y la conductividad térmica efectiva.

$$\frac{\partial (\rho k_t)}{\partial t} + \nabla \cdot (\rho \mathbf{U} k_t) = \tilde{P}_k - \beta^* \rho k_t \omega + \nabla \cdot \left[(\mu + \sigma_k \rho \nu_t)\nabla k_t\right] + G_b$$

$$\frac{\partial (\rho \omega)}{\partial t} + \nabla \cdot (\rho \mathbf{U} \omega) = \frac{\gamma}{\nu_t}\tilde{P}_k - \beta \rho \omega^2 + \nabla \cdot \left[(\mu + \sigma_\omega \rho \nu_t)\nabla \omega\right] + 2(1 - F_1)\rho \sigma_{\omega 2}\frac{1}{\omega}\nabla k_t \cdot \nabla \omega$$

$$G_b = -\frac{\nu_t}{\text{Pr}_t}\left(\nabla \rho \cdot \mathbf{g}\right), \qquad \alpha_t = \frac{\rho \nu_t}{\text{Pr}_t}, \qquad k_{\text{eff}} = k + c_p \alpha_t$$
##### Estas ecuaciones corresponden a la ecuación de la energía cinética turbulenta, la ecuación de la tasa específica de disipación respectivamente, y las últimas tres ecuaciones son para obtener el término de flotabilidad, el coeficiente de la difusividad térmica turbulenta dinámica y la conductividad térmica efectiva, respectivamente.







