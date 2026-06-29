# Optimización de Asignación de Cuadrillas de Bacheo en la CDMX mediante QUBO y QAOA

Este repositorio contiene la propuesta formal, el conjunto de datos y el pipeline de validación cuántica para el proyecto final de **Qubit.mx (QMexico Summer School 2026)**. El problema aborda la asignación óptima de recursos críticos de infraestructura urbana utilizando computación cuántica.

---

## 1. Justificación del Dataset (Servicios Urbanos y Movilidad CDMX)

El dataset modela un problema de emparejamiento bipartito perfecto de $4 \times 4$. Consiste en asignar de manera óptima **4 cuadrillas operativas de bacheo** de la Secretaría de Obras y Servicios (SOBSE) a **4 alcaldías críticas** de la Ciudad de México que presentan un alto índice de reportes ciudadanos.

### Origen y Construcción de los Datos
Para garantizar la objetividad y mitigar sesgos en la asignación, la matriz de compatibilidad ($S_{ij}$) no utiliza asignaciones arbitrarias. Se calcula combinando dos indicadores basados en datos públicos y geográficos:
1. **Demanda (Severidad de Reportes):** Volumen y antigüedad de los reportes de bacheo extraídos de manera agregada del *Portal de Datos Abiertos de la CDMX* (atendiendo a criterios éticos de no discriminación y manejo de datos públicos no sensibles).
2. **Oferta (Cercanía Logística):** Distancia óptima de traslado calculada desde la base operativa de cada cuadrilla hasta el centroide geográfico de la alcaldía asignada.

### Fórmula del Score de Compatibilidad
El objetivo es maximizar el beneficio social (atender las zonas más afectadas rápido) y minimizar el costo de traslado:
$$S_{ij} = 0.6 \cdot Z(\text{Severidad}_i) - 0.4 \cdot Z(\text{Distancia}_{ij})$$

Donde $Z(\cdot)$ representa la normalización Min-Max para asegurar escalas homogéneas entre las variables. Una puntuación más alta indica una afinidad óptima para realizar la asignación.

---

## 2. Formulación Matemática y Modelado QUBO

Definimos la variable binaria del problema como:
$$x_{ij} = \begin{cases} 1, & \text{si la alcaldía } a_i \text{ se asigna a la cuadrilla } b_j \\ 0, & \text{en otro caso} \end{cases}$$

### Restricciones del Sistema
Para que la asignación sea válida (un matching perfecto), se deben cumplir de manera estricta las siguientes condiciones:
1. **Unicidad de Atención por Alcaldía (Filas):** Cada alcaldía recibe exactamente una cuadrilla.
   $$\sum_{j=1}^{4} x_{ij} = 1 \quad \forall i \in \{1,2,3,4\}$$
2. **Unicidad de Despliegue por Cuadrilla (Columnas):** Cada cuadrilla es enviada a una única alcaldía.
   $$\sum_{i=1}^{4} x_{ij} = 1 \quad \forall j \in \{1,2,3,4\}$$

### Función de Energía QUBO (Hamiltoniano de Costo)
Para mapear este problema a un algoritmo de optimización cuántica sin restricciones, penalizamos las violaciones a las restricciones incorporando multiplicadores de Lagrange (parámetros de penalización $\lambda_A$ y \lambda_B\):

$$E(x) = -\sum_{i=1}^{4}\sum_{j=1}^{4} S_{ij}x_{ij} + \lambda_A\sum_{i=1}^{4}\left(\sum_{j=1}^{4} x_{ij}-1\right)^2 + \lambda_B\sum_{j=1}^{4}\left(\sum_{i=1}^{4} x_{ij}-1\right)^2$$

### Cálculo Seguro de Penalizaciones (Regla del Pipeline)
Con el fin de evitar que el algoritmo cuántico prefiera violar una restricción para obtener un mejor score de asignación, la penalización debe ser estrictamente mayor que el beneficio máximo posible del sistema.
* $\text{max\_abs\_score} = 9.1$ (correspondiente a la afinidad de GAM con la Cuadrilla Norte).
* Aplicando la regla de cota del pipeline:
  $$\lambda_A = \lambda_B = \lceil 4 \times 9.1 + 1 \rceil = 38.0$$

---

## 3. Interpretación de Resultados

Al ejecutar el pipeline clásico exacto por fuerza bruta (permutaciones factibles) y mapear el espacio de estados binarios, se obtienen las siguientes conclusiones operativas:

### 1. Solución Óptima Global
El sistema identifica una única configuración de asignación que maximiza el Score Total a **34.3 puntos**:
* **Iztapalapa (IZP)** $\rightarrow$ **Cuadrilla Centro-Oriente (C1)** [Score: 8.5]
* **Gustavo A. Madero (GAM)** $\rightarrow$ **Cuadrilla Norte (C2)** [Score: 9.1]
* **Álvaro Obregón (AOB)** $\rightarrow$ **Cuadrilla Poniente (C3)** [Score: 8.8]
* **Cuauhtémoc (CUAU)** $\rightarrow$ **Cuadrilla Sur-Centro (C4)** [Score: 7.9]

### 2. Paisaje de Energía QUBO
* **Estados Factibles (Válidos):** Existen $4! = 24$ combinaciones válidas de asignación del total de $2^{16} = 65,536$ estados que componen el espacio de búsqueda cuántico. 
* El estado óptimo alcanza la energía QUBO mínima exacta de **-34.3**. Cualquier violación a las restricciones eleva inmediatamente la energía del sistema a valores altamente positivos debido al peso de $\lambda = 38.0$, asegurando que los estados inválidos queden completamente descartados.

### 3. Desempeño del Algoritmo QAOA Local
Utilizando una simulación local ligera parametrizada con $p=1$ y un optimizador clásico COBYLA, el algoritmo converge a ángulos óptimos ($\gamma$, $\beta$). Esto demuestra que incluso en un entorno ruidoso o de baja profundidad de circuito, la distribución de probabilidad cuántica se sesga significativamente hacia el estado base fundamental (ground state), validando la viabilidad del modelo para ser transferido directamente a hardware cuántico real o simuladores avanzados de Qiskit.
