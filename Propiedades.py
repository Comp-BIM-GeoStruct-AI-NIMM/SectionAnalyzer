import numpy as np
from scipy.integrate import quad


def calculate_section_properties(coords: np.ndarray):
    """
    Calculates the geometric properties of a cross-section defined by coordinates.
    
    :param coords: A numpy array of shape (n, 2) containing [x, y] points.
                   Points should be ordered (clockwise or counter-clockwise).
    :return: A dictionary containing area, centroids, moments of inertia, etc.
    """
    # Initialize variables
    n = len(coords)
    s = 0.
    x = 0
    y = 0
    Ixx = 0
    Iyy = 0
    Ixy= 0

    # Extract x and y columns for clarity
    
    x_pts = coords[:, 0]
    y_pts = coords[:, 1]

    # 1. Calculating the Area and Centroids and Moments of Inertia relative to Origin (0, 0)
   
    for i in range(n - 1):

        xi, yi = x_pts[i], y_pts[i]
        xj, yj = x_pts[i+1], y_pts[i+1]
        # Area accumulation
        s += (-yj + yi) * (xi+ xj)
        # Centroid accumulation
        x -= ((yj - yi) / 8) * ((xi + xj)**2 + ((xi - xj)**2) / 3)
        y += ((xj - xi) / 8) * ((yi + yj)**2 + ((yi - yj)**2) / 3)
        # Moments of Inertia  accumulation
        Iyy -= (yj - yi) * (xi + xj) * ((xi + xj)**2 + (xi - xj)**2)
        Ixx += (xj - xi) * (yi + yj) * ((yi + yj)**2 + (yi - yj)**2)
        # Product of Inertia calculation
        dx = xi - xj
        if dx != 0:
            Ixy += (1.0 / dx) * (
                (1/8) * (yj - yi)**2 * (xj + xi) * (xj**2 - xi**2) +
                (1/3) * (yj - yi) * (xj*yi - xi*yj) * (xj**2 + xi*xj + xi**2) +
                (1/4) * (xj*yi - xi*yj)**2 * (xi + xj)
            )
        # Note: if dx == 0, the contribution to Ixy for this segment is 0

    area = 0.5 * s

    # 2. Normalizing and Optimizing results
    x_c = x/ area
    y_c = y / area
    Ixx = Ixx / 24
    Iyy = Iyy / 24
    
    # 3. Centroidal Moments of Inertia (Steiner's Theorem) 
    Ixxc = Ixx - area * (y_c**2)
    Iyyc = Iyy - area * (x_c**2)
    Ixyc = Ixy - area * x_c * y_c

    # 5. Radius of Gyration and Polar Moments 
    # Using abs() to prevent issues with very small negative numbers due to precision
    kx = np.sqrt(abs(Ixx / area))
    ky = np.sqrt(abs(Iyy / area))
    
    jo = Ixx + Iyy          # Polar moment relative to Origin
    jc = jo - area * (x_c**2 + y_c**2) # Polar moment relative to Centroid

    return {
        "Area": area,
        "Centroid x": x_c,
        "centroid y": y_c,
        "Ixx": Ixx,
        "Iyy": Iyy,
        "Ixy": Ixy,
        "Ixxc": Ixxc,
        "Iyyc": Iyyc,
        "Ixyc": Ixyc,
        "kx": kx,
        "ky": ky,
        "Polar origin": jo,
        "Polar centroid": jc
    }

# Integral functions



def integrated_functions(fx_str: str, li: float, ls: float):
    """
    Calculates geometric properties of the area under a curve f(x).
    
    :param fx_str: Function as a string (e.g., "x**2 + 3")
    :param li: Lower limit
    :param ls: Upper limit
    """
    # 1. Clean the string for Python syntax (MATLAB ^ to Python **)
    safe_fx = fx_str.replace('^', '**')
    
    # 2. Create a lambda function that Python can evaluate
    # We use np for math functions so the user can use 'sin', 'cos', 'exp', etc.
    f = lambda x: eval(safe_fx, {"__builtins__": None}, {"x": x, "np": np, "sin": np.sin, "cos": np.cos, "exp": np.exp, "sqrt": np.sqrt})

    # 3. Numerical Integration (quad returns [result, error_estimate])
    # Area = integral(f(x) dx)
    area, _ = quad(f, li, ls)
    
    # xc = integral(x * f(x) dx) / area
    xc_moment, _ = quad(lambda x: x * f(x), li, ls)
    x_c = xc_moment / area
    
    # yc = integral(0.5 * f(x)^2 dx) / area
    yc_moment, _ = quad(lambda x: 0.5 * f(x)**2, li, ls)
    y_c = yc_moment / area

    # 4. Moments of Inertia relative to Origin (0,0)
    # Ixx = integral(1/3 * f(x)^3 dx) -> based on vertical strips dIxx = 1/3 * y^3 * dx
    Ixx, _ = quad(lambda x: (1/3) * f(x)**3, li, ls)
    
    # Iyy = integral(x^2 * f(x) dx)
    Iyy, _ = quad(lambda x: (x**2) * f(x), li, ls)
    
    # Ixy = integral(x * (f(x)/2) * f(x) dx) -> x * yc_local * dA
    Ixy, _ = quad(lambda x: 0.5 * x * f(x)**2, li, ls)

    # 5. Centroidal Moments of Inertia (Steiner's Theorem)
    Ixxc = Ixx - area * y_c**2
    Iyyc = Iyy - area * x_c**2
    Ixyc = Ixy - area * x_c * y_c

    # 6. Radius of Gyration
    kx = np.sqrt(abs(Ixx / area))
    ky = np.sqrt(abs(Iyy / area))
    jo = Ixx + Iyy          # Polar moment relative to Origin
    jc = jo - area * (x_c**2 + y_c**2) # Polar moment relative to Centroid

    return {
        "Area": area,
        "Centroid x": x_c,
        "centroid y": y_c,
        "Ixx": Ixx,
        "Iyy": Iyy,
        "Ixy": Ixy,
        "Ixxc": Ixxc,
        "Iyyc": Iyyc,
        "Ixyc": Ixyc,
        "kx": kx,
        "ky": ky,
        "Polar origin": jo,
        "Polar centroid": jc
    }



import numpy as np

def generate_arc_points(orientation: str, xc: float, yc: float, r: float, a: float, b: float):
    """
    Generates a set of points (x, y) for a circular arc.
    
    :param orientation: "Horizontal" or "Vertical" (from your original logic)
    :param xc, yc: Center coordinates
    :param r: Radius
    :param a: Initial angle in degrees
    :param b: Final angle in degrees
    :return: Numpy array of shape (n, 2)
    """
    # Determination of the number of points (resolution)
    # Following your original MATLAB logic
    
    if a > 180 or b > 180:
        n_points = 1000
    else:
        n_points = 500
        
    # Create the theta range in radians
    # In Python, numpy uses radians (a_deg * pi / 180)
    theta = np.linspace(np.radians(a), np.radians(b), n_points)
    if orientation == "Horizontal":
        # Calculate coordinates
        x = r * np.cos(theta) + xc
        y = r * np.sin(theta) + yc
    else:
        # Calculate coordinates
        x = r * np.sin(theta) + xc
        y = r * np.cos(theta) + yc
    # Combine into a (n, 2) matrix [x, y]
    # np.column_stack is like [x' y'] in MATLAB
    xy = np.column_stack((x, y))
    
    return xy
