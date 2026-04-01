/create_agent

We would like to validate the model against experimental results for pressure (at the interface), vapour temperature profile and liquid temperature profiles. 

Your object is to create function objects that will allow a quick comparison between the model results, experimental data and previous model results.

In the figure attached  you will find the temperature profiles for LF=0.30 and LF=0.80 (0.50 is also displayed but not configured in the scenarios). Consider the time-steps displayed in each scenario for selecting the sample times of the temperature profiles, although it would be ok to sample the profiles every 60 seconds. The profiles should be sampled at the tank centreline (r=0). 

You will also find the pressure (P vs time) for each scenario.

Consider also creating .py files to plot intermediate results as the simulation progresses in order to diagnose the evolution of each scenario.

Expected result:
- Modification of system/controlDict for all scenarios including the functionObjects to perform the desired comparison.
- .py files to facilitate postprocessing

Context (in spanish):
Validación modelo
Como el modelo multifásico es diferente al modelo CFD de una fase y el 1-D al tener la acumulación de calor en las paredes del tanque, se requerirá calibrar parámetros una vez más. Esto lo haremos en paralelo a las tareas de la tesis, porque es automatizable. Hay que calibrar U_L, y definiremos U_b a partir de U_L y la razón de fluxes de calor. En el paper incluiremos los dos niveles de llenado que converjan mejor. Inicialmente LF = 0.30 y LF = 0.80. 
Viendo la Tabla de la p.8, hay distintos valores de U_L y U_V. Como solución inicial, probaremos el promedio
LF = 0.80, K1, U_0 = 0.8 * 0.21 + 0.2 * 0.42 = 0.252 W m^(-2)  K^(-1) 
(solución inicial para la calibración de parámetros). Luego, la razón U_bot/U_L  = 12.4 → U_bot=12.4 U_L. 
Tarea: construir la superficie de respuesta de T_L, T_V y P para un rango de valores de U_L:

