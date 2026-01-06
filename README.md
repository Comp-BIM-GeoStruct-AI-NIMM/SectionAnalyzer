# SectionAnalyzer - Advanced Structural Cross-Section Calculator

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![PyQt5](https://img.shields.io/badge/UI-PyQt5-green.svg)
![Mathematics](https://img.shields.io/badge/Engine-NumPy_/_SciPy-red.svg)

**SectionAnalyzer** is a specialized engineering tool designed to calculate the geometric and mechanical properties of complex structural cross-sections. It allows for the analysis of compound shapes, including holes, circular sectors, and areas defined by custom mathematical functions.

## 🚀 Key Features

### 🛠️ Geometry Input Modules
* **Compound Polygonal Areas**: Support for both positive (mass) and negative (voids/holes) polygonal coordinates.
* **Circular Elements**: Intelligent generation of arc and circle points with support for custom orientations and angular limits.
* **Mathematical Functions $f(x)$**: Numerical integration of custom curves using the `SciPy` engine for areas under a function.

### 🧮 Comprehensive Mechanical Properties
The engine calculates the following properties relative to both the global origin and the centroid:
* **Area and Centroids** ($x_c, y_c$).
* **Moments of Inertia** ($I_{xx}, I_{yy}$) and **Product of Inertia** ($I_{xy}$).
* **Centroidal Moments of Inertia** calculated via Steiner's Theorem (Parallel Axis Theorem).
* **Radii of Gyration** ($k_x, k_y$) and **Polar Moments** ($J_o, J_c$).
![1767673574918](image/README/1767673574918.png)
### 📊 Professional Visualization & Management
* **Live Plotting**: Interactive preview using `Matplotlib` to verify geometry, global centroids, and void distributions before analysis.
* **Data Persistence**: Full "Clean Data" functionality to reset the workspace and reset all tables and graphs instantly.
* **Excel Integration**: Import vertex data directly from `.xlsx` files to handle complex profiles efficiently.

---

## 🛠️ Technical Implementation

### Mathematical Algorithms

The core engine (`Propiedades.py`) utilizes the following engineering principles:
1. **Green's Theorem**: Used for calculating the area and moments of inertia for polygons.
2. **Steiner's Theorem**: Employed for the global consolidation of compound sections from multiple sub-parts.
3. **Adaptive Quadrature (quad)**: Implements high-precision numerical integration for areas defined by functions.

### Interface (GUI)

Built with **PyQt5**, the interface features a dual-tab system:
* **Input Values**: Management of coordinate tables, unit selection (mm, cm, m, in, ft, yd), and function parameters.
![1767675440554](image/README/1767675440554.png)
* **Results**: Comprehensive tabulated comparison of properties for each sub-part and the consolidated global total.
![1767675467123](image/README/1767675467123.png)
---

## 📦 Requirements & Installation

1. **Python**: Version 3.9+ is recommended.
2. **Dependencies**: Install the required libraries via pip:
   ```bash
   pip install PyQt5 numpy scipy matplotlib pandas openpyxl
   ```
---

## 📐 Calculation Methodology

This module implements geometric analysis algorithms to determine the mechanical properties of cross-sections, based on fundamental principles of mechanics of materials and integral calculus.

---

### 1. Area Calculation ($A$)

The software supports two methods for area determination depending on the geometry type:

* **Functional Approach (Continuous):** For geometries defined by boundary functions $f(x)$, the area is calculated as the definite integral:
    $$A = \int_{a}^{b} [f(x)] \, dx$$

* **Coordinate Approach (Discrete):** For complex polygons defined by $n$ vertices.
    $$A = \frac{1}{2} \cdot \left| \sum_{i=1}^{n-1} (-y_j+y_i) \cdot (x_j+x_i)\right|$$

### 2. Centroid Determination (Center of Gravity)

The position of the centroid $(\bar{x}, \bar{y})$ represents the geometric center of the section:

* **Using Functional Integration:**
    $$\bar{x} = \frac{1}{A} \int_{a}^{b} [f(x)\cdot x] \, dx$$
    $$\bar{y} = \frac{1}{2 \cdot A} \int_{a}^{b} [f(x)\cdot x] \, dx$$

* **Using Composite Areas (Discrete):**
    $$x_c=\frac{1}{A} \cdot \left| \sum_{i=1}^{n-1} \frac{y_j-y_i}{8} \cdot \frac{(x_j+x_i)^2+(x_i-x_j)^2}{3} \right|$$
    $$y_c=\frac{1}{A} \cdot \left| \sum_{i=1}^{n-1} \frac{x_j-x_i}{8} \cdot \frac{(y_j+y_i)^2+(y_i-y_j)^2}{3} \right|$$

---

### 3. Moments of Inertia ($I$)

The second moment of area is calculated to determine the section's resistance to bending.

* **Functional Integration:**
    $$I_x = \frac{1}{3} \cdot \int_{a}^{b} [f(x)^3] \, dx$$
    $$I_y = \int_{a}^{b} [x^2 \cdot f(x)] \, dx$$
    $$I_{xy} = \frac{1}{2} \cdot \int_{a}^{b} [x \cdot f(x)^2] \, dx$$


* **Using Composite Areas (Discrete):**
    $$ I_{xx}= \frac{1}{24} \cdot \sum_{i=1}^{n-1} \left|(x_j-x_i) \cdot ((y_j+y_i)^2+(y_i-y_j)^2)\right| $$
    $$ I_{yy}= \frac{1}{24} \cdot \sum_{i=1}^{n-1} \left|(y_j-y_i) \cdot ((x_j+x_i)^2+(x_i-x_j)^2)\right| $$
    When $x_i-x_j \neq 0$
    $$
    \begin{aligned}
    I_{xy} = \frac{1}{x_i - x_j} \sum_{i=1}^{n-1} \Bigg| & \frac{(y_j - y_i)^2 (x_j + x_i) (y_i - y_j)^2 (x_j^2 - x_i^2)}{8} \\
    & + \frac{(y_j - y_i)(x_j y_i - x_i y_j)(x_j^2 + x_i x_j + x_i^2)}{3} \\
    & + \frac{(x_j y_i - x_i y_j)^2 (x_i + x_j)}{4} \Bigg|
    \end{aligned}
    $$
    

* **Parallel Axis Theorem (Steiner’s Theorem):**
    For sections composed of multiple shapes, the total inertia relative to the global centroidal axes is:
    $$I_{X} = \sum_{i=1}^{n} (I_{x,i} + A_i d_{y,i}^2) \quad ; \quad I_{Y} = \sum_{i=1}^{n} (I_{y,i} + A_i d_{x,i}^2)$$

# 4. Calculus of Radius of Gyration ($k$) and Polar Moments ($J$)

The dynamic response and torsional resistance are calculated as:

$$
k_x=\sqrt{ \frac{I_{xx}}{A}}
$$

$$
k_y=\sqrt{ \frac{I_{yy}}{A}}
$$

$$
j_0=I_{xx}+I_{yy}
$$

$$
j_c=j_0-A\cdot (\bar{x}^2+ \bar{y}^2)
$$

---

### 💻 Computational Implementation

The logic is implemented in **Python** leveraging **NumPy** for vectorized operations. For irregular shapes, the algorithm discretizes the boundary functions into high-density coordinate arrays, ensuring that numerical integration (via Simpson's rule) converges with high precision.

## ✅ Validation & Example Case

To ensure the accuracy of the `SectionAnalyzer` engine, a benchmark test was performed using a composite section (Mass + Void + Curved Geometry) defined in the provided `Test.xlsx`.

### 1. Input Geometry Summary
| Component | Type | Dimensions / Coordinates | Area ($u^2$) |
| :--- | :--- | :--- | :--- |
| **Main Body** | Positive | Rectangular $(0,0)$ to $(10,10)$ | $100.00$ |
| **Internal Hole** | Negative | Rectangular $(3,3)$ to $(7,7)$ | $-16.00$ |
| **Top Cap** | Positive | Semicircle $r=2$ at $(5,10)$ | $6.28$ |

### 2. Comparative Results
The following table compares the theoretical manual calculations (using Steiner's Theorem) against the results generated by the software:

| Property | Symbol | Theoretical Value | **SectionAnalyzer** | Error (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Total Area** | $A$ | $90.2832$ | $90.2832$ | $0.00\%$ |
| **Centroid X** | $\bar{x}$ | $5.0000$ | $5.0000$ | $0.00\%$ |
| **Centroid Y** | $\bar{y}$ | $5.4070$ | $5.4070$ | $< 0.01\%$ |
| **Inertia X (Centroid)** | $I_{xc}$ | $1013.7376$ | $1013.7376$ | $0.00\%$ |
| **Inertia Y (Centroid)** | $I_{yc}$ | $818.2832$ | $818.2832$ | $0.00\%$ |

> **Note:** The high precision in the curved section is achieved by the software's adaptive discretization of the circumference, converting the arc into high-density vertex arrays before processing.

---

### 📂 Using the Excel Import Feature
You can replicate this test by importing the `Test.xlsx` file. The software automatically detects the sheets:
* `Positive Coordinates`: Defined boundary of the mass.
* `Negative Coordinates`: Defined boundaries for holes.
* `Circumference`: Parameters for arc-based additions/subtractions.