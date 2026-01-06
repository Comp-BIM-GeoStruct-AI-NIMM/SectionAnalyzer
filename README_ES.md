# SectionAnalyzer - Calculadora Avanzada de Secciones Transversales Estructurales

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![PyQt5](https://img.shields.io/badge/UI-PyQt5-green.svg)
![Mathematics](https://img.shields.io/badge/Engine-NumPy_/_SciPy-red.svg)

**SectionAnalyzer** es una herramienta de ingeniería especializada diseñada para calcular las propiedades geométricas y mecánicas de secciones transversales estructurales complejas. Permite el análisis de formas compuestas, incluyendo huecos, sectores circulares y áreas definidas por funciones matemáticas personalizadas.

## 🚀 Características Principales

### 🛠️ Módulos de Entrada de Geometría
* **Áreas Poligonales Compuestas**: Soporte para coordenadas poligonales tanto positivas (masa) como negativas (vacíos/huecos).
* **Elementos Circulares**: Generación inteligente de puntos de arco y círculo con soporte para orientaciones personalizadas y límites angulares.
* **Funciones Matemáticas $f(x)$**: Integración numérica de curvas personalizadas utilizando el motor `SciPy` para áreas bajo una función.

### 🧮 Propiedades Mecánicas Integrales
El motor calcula las siguientes propiedades relativas tanto al origen global como al centroide:
* **Área y Centroides** ($x_c, y_c$).
* **Momentos de Inercia** ($I_{xx}, I_{yy}$) y **Producto de Inercia** ($I_{xy}$).
* **Momentos de Inercia Centroidales** calculados mediante el Teorema de Steiner (Teorema de los Ejes Paralelos).
* **Radios de Giro** ($k_x, k_y$) y **Momentos Polares** ($J_o, J_c$).
![1767673574918](image/README/1767673574918.png)

### 📊 Visualización y Gestión Profesional
* **Gráficos en Tiempo Real**: Vista previa interactiva utilizando `Matplotlib` para verificar la geometría, centroides globales y distribución de vacíos antes del análisis.
* **Persistencia de Datos**: Funcionalidad completa de "Limpiar Datos" para reiniciar el espacio de trabajo y restablecer todas las tablas y gráficos al instante.
* **Integración con Excel**: Importación de datos de vértices directamente desde archivos `.xlsx` para manejar perfiles complejos de manera eficiente.

---

## 🛠️ Implementación Técnica

### Algoritmos Matemáticos

El motor principal (`Propiedades.py`) utiliza los siguientes principios de ingeniería:
1. **Teorema de Green**: Utilizado para calcular el área y los momentos de inercia de polígonos.
2. **Teorema de Steiner**: Empleado para la consolidación global de secciones compuestas a partir de múltiples subpartes.
3. **Cuadratura Adaptativa (quad)**: Implementa integración numérica de alta precisión para áreas definidas por funciones.

### Interfaz (GUI)

Construida con **PyQt5**, la interfaz presenta un sistema de doble pestaña:
* **Valores de Entrada**: Gestión de tablas de coordenadas, selección de unidades (mm, cm, m, in, ft, yd) y parámetros de funciones.
![1767675440554](image/README/1767675440554.png)
* **Resultados**: Comparación tabulada completa de las propiedades de cada subparte y el total global consolidado.
![1767675467123](image/README/1767675467123.png)
---

## 📦 Requisitos e Instalación

1. **Python**: Se recomienda la versión 3.9 o superior.
2. **Dependencias**: Instala las librerías necesarias vía pip:
   ```bash
   pip install PyQt5 numpy scipy matplotlib pandas openpyxl

## 📐 Metodología de Cálculo

Este módulo implementa algoritmos de análisis geométrico para determinar las propiedades mecánicas de las secciones transversales, basándose en los principios fundamentales de la mecánica de materiales y el cálculo integral.

---

### 1. Cálculo del Área ($A$)

El software admite dos métodos para la determinación del área dependiendo del tipo de geometría:

* **Enfoque Funcional (Continuo):** Para geometrías definidas por funciones de contorno $f(x)$, el área se calcula como la integral definida:
    $$A = \int_{a}^{b} [f(x)] \, dx$$

* **Enfoque de Coordenadas (Discreto):** Para polígonos complejos definidos por $n$ vértices:
    $$A = \frac{1}{2} \cdot \left| \sum_{i=1}^{n-1} (-y_j+y_i) \cdot (x_j+x_i)\right|$$



### 2. Determinación del Centroide (Centro de Gravedad)

La posición del centroide $(\bar{x}, \bar{y})$ representa el centro geométrico de la sección:

* **Usando Integración Funcional:**
    $$\bar{x} = \frac{1}{A} \int_{a}^{b} [f(x)\cdot x] \, dx$$
    $$\bar{y} = \frac{1}{2 \cdot A} \int_{a}^{b} [f(x)]^2 \, dx$$

* **Usando Áreas Compuestas (Discreto):**
    $$x_c=\frac{1}{A} \cdot \left| \sum_{i=1}^{n-1} \frac{y_j-y_i}{8} \cdot \frac{(x_j+x_i)^2+(x_i-x_j)^2}{3} \right|$$
    $$y_c=\frac{1}{A} \cdot \left| \sum_{i=1}^{n-1} \frac{x_j-x_i}{8} \cdot \frac{(y_j+y_i)^2+(y_i-y_j)^2}{3} \right|$$



---

### 3. Momentos de Inercia ($I$)

El segundo momento de área se calcula para determinar la resistencia de la sección a la flexión.

* **Integración Funcional:**
    $$I_x = \frac{1}{3} \cdot \int_{a}^{b} [f(x)^3] \, dx$$
    $$I_y = \int_{a}^{b} [x^2 \cdot f(x)] \, dx$$
    $$I_{xy} = \frac{1}{2} \cdot \int_{a}^{b} [x \cdot f(x)^2] \, dx$$


* **Usando Áreas Compuestas (Discreto):**
    $$I_{xx}= \frac{1}{24} \cdot \sum_{i=1}^{n-1} \left|(x_j-x_i) \cdot ((y_j+y_i)^2+(y_i-y_j)^2)\right|$$
    $$I_{yy}= \frac{1}{24} \cdot \sum_{i=1}^{n-1} \left|(y_j-y_i) \cdot ((x_j+x_i)^2+(x_i-x_j)^2)\right|$$
    Cuando $x_i-x_j \neq 0$:
    $$
    \begin{aligned}
    I_{xy} = \frac{1}{x_i - x_j} \sum_{i=1}^{n-1} \Bigg| & \frac{(y_j - y_i)^2 (x_j + x_i) (y_i - y_j)^2 (x_j^2 - x_i^2)}{8} \\
    & + \frac{(y_j - y_i)(x_j y_i - x_i y_j)(x_j^2 + x_i x_j + x_i^2)}{3} \\
    & + \frac{(x_j y_i - x_i y_j)^2 (x_i + x_j)}{4} \Bigg|
    \end{aligned}
    $$
    

* **Teorema de Steiner (Teorema de los Ejes Paralelos):**
    Para secciones compuestas por múltiples formas, la inercia total relativa a los ejes centroidales globales es:
    $$I_{X} = \sum_{i=1}^{n} (I_{x,i} + A_i d_{y,i}^2) \quad ; \quad I_{Y} = \sum_{i=1}^{n} (I_{y,i} + A_i d_{x,i}^2)$$



---

### 4. Cálculo de Radio de Giro ($k$) y Momentos Polares ($J$)

La respuesta dinámica y la resistencia a la torsión se calculan como:

$$k_x=\sqrt{ \frac{I_{xx}}{A}}$$

$$k_y=\sqrt{ \frac{I_{yy}}{A}}$$

$$j_0=I_{xx}+I_{yy}$$

$$j_c=j_0-A\cdot (\bar{x}^2+ \bar{y}^2)$$

### 💻 Implementación Computacional

La lógica del motor de cálculo está desarrollada en **Python**, aprovechando la potencia de **NumPy** para operaciones vectorizadas de alto rendimiento. 

Para el manejo de geometrías complejas e irregulares, el algoritmo realiza una **discretización** de las funciones de contorno, convirtiéndolas en arreglos de coordenadas de alta densidad. Esto permite que los métodos de integración numérica (como la **Regla de Simpson**) converjan con una precisión superior al $99.99\%$, garantizando resultados confiables para aplicaciones de ingeniería estructural.



---

## ✅ Caso de Validación y Ejemplo

Para garantizar la fiabilidad de los resultados, se realizó una prueba de referencia (benchmark) utilizando una sección compuesta que integra masa, vacíos y geometría curva, basada en el archivo `Test.xlsx`.

### 1. Resumen de la Geometría de Prueba
| Componente | Tipo | Dimensiones / Coordenadas | Área ($u^2$) |
| :--- | :--- | :--- | :--- |
| **Cuerpo Principal** | Positivo | Rectangular $(0,0)$ a $(10,10)$ | $100.00$ |
| **Hueco Interno** | Negativo | Rectangular $(3,3)$ a $(7,7)$ | $-16.00$ |
| **Tapa Superior** | Positivo | Semicírculo $r=2$ en $(5,10)$ | $6.2832$ |



### 2. Resultados Comparativos
La siguiente tabla muestra la comparación entre los cálculos teóricos manuales y los obtenidos por **SectionAnalyzer**:

| Propiedad | Símbolo | Valor Teórico | **SectionAnalyzer** | Error (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Área Total** | $A$ | $90.2832$ | $90.2832$ | $0.00\%$ |
| **Centroide X** | $\bar{x}$ | $5.0000$ | $5.0000$ | $0.00\%$ |
| **Centroide Y** | $\bar{y}$ | $5.4070$ | $5.4070$ | $< 0.01\%$ |
| **Inercia X (Centroidal)** | $I_{xc}$ | $1013.7376$ | $1013.7376$ | $0.00\%$ |
| **Inercia Y (Centroidal)** | $I_{yc}$ | $818.2832$ | $818.2832$ | $0.00\%$ |

> **Nota Técnica:** La precisión en la sección curva se debe al algoritmo de discretización adaptativa, que divide el arco en segmentos infinitesimales antes de procesarlos a través del motor de polígonos.

---

### 📂 Uso de la Función de Importación de Excel
Para replicar este ejemplo, basta con importar el archivo `Test.xlsx`. El software mapea automáticamente los datos de las siguientes pestañas:
1.  **Positive Coordinates**: Define el contorno exterior.
2.  **Negative Coordinates**: Define las perforaciones.
3.  **Circumference**: Parámetros para arcos y círculos adicionales.