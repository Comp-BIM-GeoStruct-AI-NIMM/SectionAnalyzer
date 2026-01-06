import sys
import os
import numpy as np
import pandas as pd
from PyQt5 import QtWidgets, uic, QtCore
from PyQt5.QtWidgets import QTableWidgetItem, QMessageBox, QFileDialog, QApplication, QVBoxLayout

# =======================
# MATPLOTLIB INTEGRATION
# =======================
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# =======================
# IMPORTAR TUS FUNCIONES
# =======================
from Propiedades import calculate_section_properties, integrated_functions, generate_arc_points

class SectionCalculatorApp(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        # Carga tu archivo XML/UI
        if hasattr(sys, '_MEIPASS'):
            carpeta_actual = sys._MEIPASS
        else:
            carpeta_actual = os.path.dirname(os.path.abspath(__file__))

        ARCHIVO_UI = os.path.join(carpeta_actual, 'GUI_coordenadas.ui')
        uic.loadUi(ARCHIVO_UI, self)
        # Initial setup 
        self.inicializar_grafico()
        self.configurar_ui_inicial()

        # Run Analysis button 
        self.pushButton.clicked.connect(self.run_analysis) # Botón RUN ANALYSIS
        
        # Button to add rows and delete rows 
        self.btn_add_row_pos.clicked.connect(lambda: self.add_row(self.Tab_pos))
        self.btn_add_row_pos_2.clicked.connect(lambda: self.remove_row(self.Tab_pos))
        
        self.btn_add_row_neg.clicked.connect(lambda: self.add_row(self.Tab_neg))
        self.btn_add_row_neg_2.clicked.connect(lambda: self.remove_row(self.Tab_neg))

        self.btn_add_row_cir.clicked.connect(lambda: self.add_row(self.Tab_cir))
        self.btn_add_row_cir_2.clicked.connect(lambda: self.remove_row(self.Tab_cir))
        
        # Excel buttons 
        self.btn_importar_excel_pos.clicked.connect(lambda: self.importar_excel(self.Tab_pos))
        self.btn_importar_excel_neg.clicked.connect(lambda: self.importar_excel(self.Tab_neg))
        self.btn_importar_excel_cir.clicked.connect(lambda: self.importar_excel(self.Tab_cir))

        # Clean data 
        self.btn_clean.clicked.connect(self.clean_data)

        self.lower.setLocale(QtCore.QLocale(QtCore.QLocale.C))
        self.upper.setLocale(QtCore.QLocale(QtCore.QLocale.C))

        
    # Loading Excel Files 
    def importar_excel(self, table_widget):
            """
            Generic Fucntion to import data from Excel to any QTableWidget.
            Allows users to select an Excel file and select a sheet.
            """
            archivo, _ = QFileDialog.getOpenFileName(
                self, "Import Excel File", "", "Excel Files (*.xlsx *.xls)"
            )
            if not archivo:
                return

            try:
                # 1. Obtainig available sheets
                excel_file = pd.ExcelFile(archivo)
                hojas = excel_file.sheet_names

                # 2. Show a dialog to select a sheet
                hoja_seleccionada, ok = QtWidgets.QInputDialog.getItem(
                    self, "Select Excel Sheet", 
                    "Available Sheets:", hojas, 0, False
                )

                if ok and hoja_seleccionada:
                    # 3. Read the selected sheet
                    df = pd.read_excel(archivo, sheet_name=hoja_seleccionada)
                    
                    # Clean and adjust table
                    table_widget.setRowCount(0)
                    table_widget.setRowCount(len(df))

                    # 4. Dynamic fill 
                    num_columnas_tabla = table_widget.columnCount()
                    
                    for row_idx in range(len(df)):
                        for col_idx in range(min(df.shape[1], num_columnas_tabla)):
                            valor = df.iat[row_idx, col_idx]
                           
                            if pd.isna(valor):
                                valor = ""
                            table_widget.setItem(row_idx, col_idx, QTableWidgetItem(str(valor)))
                    
                    QMessageBox.information(self, "Success", f"Data imported to the Table!")

            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to import Excel: {str(e)}")



    def configurar_ui_inicial(self):
        """Load the UI and configure it."""
        self.comboBox.addItems(["mm", "cm", "m", "in","ft", "yd"])
        # Make sure the table information is correct.
        self.Tab_pos.setColumnCount(2)
        self.Tab_pos.setHorizontalHeaderLabels(["X", "Y"])
        self.Tab_neg.setColumnCount(2)
        self.Tab_neg.setHorizontalHeaderLabels(["X", "Y"])

    def inicializar_grafico(self):
        """Prepare the plot for drawing."""
        layout = QVBoxLayout(self.plot_widget)
        self.fig = Figure()
        self.canvas = FigureCanvas(self.fig)
        self.ax = self.fig.add_subplot(111)
        layout.addWidget(self.canvas)

    def add_row(self, table):
        table.insertRow(table.rowCount())

    def remove_row(self, table):
        row = table.currentRow()
        if row >= 0: table.removeRow(row)
        else: table.removeRow(table.rowCount() - 1)

    def get_table_data(self, table):
        """Extrae coordenadas de las tablas de polígonos."""
        data = []
        for i in range(table.rowCount()):
            try:
                item_x = table.item(i, 0)
                item_y = table.item(i, 1)
                if item_x and item_y:
                    data.append([float(item_x.text()), float(item_y.text())])
            except ValueError: continue
        
        if len(data) > 2:
            # Close the polygon if the user didn't
            if not np.allclose(data[0], data[-1]):
                data.append(data[0])
            return np.array(data)
        return None

    def run_analysis(self):
        """Main orchestrator: calculates sub-parts, consolidates results, and plots the section."""
        # Summary container for individual results (for the comparison table)
        summary_data = {"Pos": None, "Neg": None, "Cir": None, "Fun": None}
        all_parts = []  # Components for global Steiner consolidation
        self.ax.clear()

        # 1. POSITIVE POLYGONS
        pos_coords = self.get_table_data(self.Tab_pos)
        if pos_coords is not None:
            summary_data["Pos"] = calculate_section_properties(pos_coords)
            all_parts.append(summary_data["Pos"])
            self.ax.fill(pos_coords[:,0], pos_coords[:,1], color='#2196F3', alpha=0.3, label='Positive Area')
            self.ax.plot(pos_coords[:,0], pos_coords[:,1], color='#0D47A1', linewidth=2)

        # 2. NEGATIVE POLYGONS (HOLES)
        neg_coords = self.get_table_data(self.Tab_neg)
        if neg_coords is not None:
            summary_data["Neg"] = calculate_section_properties(neg_coords)
            # Create a mathematical copy for global subtraction
            res_neg = summary_data["Neg"].copy()
            for key in ['Area', 'Ixx', 'Iyy', 'Ixy']:
                res_neg[key] *= -1
            all_parts.append(res_neg)
            self.ax.fill(neg_coords[:,0], neg_coords[:,1], color='white', alpha=1.0) # Void mask
            self.ax.plot(neg_coords[:,0], neg_coords[:,1], color='#D32F2F', linestyle='--', label='Void')

        # 3. OTHER ELEMENTS (CIRCUMFERENCES)
        cir_subparts = []
        for i in range(self.Tab_cir.rowCount()):
            try:
                # xc[1], yc[2], r[3], start[4], end[5]
                orientation = str(self.Tab_cir.item(i, 0).text())
                xc, yc = float(self.Tab_cir.item(i, 1).text()), float(self.Tab_cir.item(i, 2).text())
                r, a, b = float(self.Tab_cir.item(i, 3).text()), float(self.Tab_cir.item(i, 4).text()), float(self.Tab_cir.item(i, 5).text())
                det_area=int(self.Tab_cir.item(i, 6).text())
                arc_pts = generate_arc_points(orientation, xc, yc, r, a, b)
                # Reverse arc if det_area == 1
                if det_area == 1 and orientation == "Horizontal":
                    arc_pts = arc_pts[::-1]
                elif det_area == 0 and orientation != "Horizontal":
                    arc_pts = arc_pts[::-1]
                # Close sector toward center for property calculation
                sector_pts = np.vstack([arc_pts, [xc, yc], arc_pts[0]])
                cir_subparts.append(calculate_section_properties(sector_pts))
                if det_area == 0:
                    self.ax.plot(sector_pts[:,0], sector_pts[:,1], color='#FF9800', alpha=0.7)
                else:
                    self.ax.fill(sector_pts[:,0], sector_pts[:,1], color='#FF9800', alpha=0.3)
                    self.ax.plot(sector_pts[:,0], sector_pts[:,1], color='#FF9800', alpha=0.7)
            except: continue
        
        if cir_subparts:
            summary_data["Cir"] = self.consolidate_subparts(cir_subparts)
            all_parts.append(summary_data["Cir"])

        # 4. MATHEMATICAL FUNCTIONS f(x)
        f_str = self.Tab_fun.text()
        if f_str:
            try:
                summary_data["Fun"] = integrated_functions(f_str, self.lower.value(), self.upper.value())
                all_parts.append(summary_data["Fun"])
                x_f = np.linspace(self.lower.value(), self.upper.value(), 100)
                y_f = [eval(f_str.replace('^', '**'), {"x": val, "np": np}) for val in x_f]
                self.ax.plot(x_f, y_f, color='#4CAF50', linewidth=2, label='f(x)')
            except: pass

        # 5. GLOBAL TOTAL CONSOLIDATION (Steiner's Theorem)
        if not all_parts:
            QMessageBox.warning(self, "Input Error", "No geometric data found to analyze.")
            return

        final_res = self.consolidate_subparts(all_parts)

        # 6. POPULATE RESULTS UI (Individual columns + FINAL TOTAL)
        self.populate_comparison_table(summary_data, final_res)
        
        # Professional Plotting: Centroid and axes
        self.ax.scatter(final_res['Centroid x'], final_res['centroid y'], 
                        color='#E91E63', marker='X', s=150, label='Global Centroid', edgecolors='white')
        self.ax.set_aspect('equal')
        self.ax.grid(True, linestyle='--', alpha=0.5)
        self.ax.set_title("Structural Cross-Section Analysis Results", fontweight='bold')
        self.ax.legend(loc='upper right', fontsize='small', frameon=True)
        
        self.canvas.draw()
        self.tabWidget.setCurrentIndex(1) # Switch to Results tab

    def consolidate_subparts(self, parts):
        """Applies Parallel Axis Theorem to a list of section properties."""
        total_area = sum(p['Area'] for p in parts)
        # Corrected syntax for centroid summation
        sum_ax = sum(p['Area'] * (p['Centroid x'] if 'Centroid x' in p else p['Centroid X']) for p in parts)
        sum_ay = sum(p['Area'] * (p['centroid y'] if 'centroid y' in p else p['Centroid Y']) for p in parts)
        
        xc, yc = sum_ax / total_area, sum_ay / total_area
        ixx_o = sum(p['Ixx'] for p in parts)
        iyy_o = sum(p['Iyy'] for p in parts)
        ixy_o = sum(p['Ixy'] for p in parts)
        
        # Steiner inversion for centroidal properties
        ixxc = ixx_o - total_area * (yc**2)
        iyyc = iyy_o - total_area * (xc**2)
        ixyc = ixy_o - total_area * xc * yc
        
        return {
            'Area': total_area, 'Centroid x': xc, 'centroid y': yc,
            'Ixx': ixx_o, 'Iyy': iyy_o, 'Ixy': ixy_o,
            'Ixxc': ixxc, 'Iyyc': iyyc, 'Ixyc': ixyc,
            'kx': np.sqrt(abs(ixxc/total_area)), 'ky': np.sqrt(abs(iyyc/total_area)),
            'Polar origin': ixx_o + iyy_o, 'Polar centroid': ixxc + iyyc
        }

    def populate_comparison_table(self, summary_data, final_res):
        """Fills the Results table and handles case-sensitivity errors safely."""
        unit = self.comboBox.currentText()
        
        # Display labels
        rows = [f"Area ({unit}²)", f"Centroid x ({unit}) ", f"Centroid y ({unit}) ", f"Ixx ({unit}⁴)", f"Iyy ({unit}⁴)", f"Ixxc ({unit}⁴)", f"Iyyc ({unit}⁴)", f"Ixy ({unit}⁴)", f"Ixyc ({unit}⁴)", f"kx ({unit})", f"ky ({unit})", f"Jo ({unit}⁴)", f"Jc ({unit}⁴)"]
        
        # Keys to look for in your dictionaries (must match Propiedades.py)
        keys = ["Area", "Centroid x", "centroid y", "Ixx", "Iyy", "Ixxc", "Iyyc", "Ixy", "Ixyc", "kx", "ky", "Polar origin", "Polar centroid"]
        cols = ["Pos", "Neg", "Cir", "Fun"]

        self.tableWidget.setRowCount(len(rows))
        self.tableWidget.setColumnCount(6)
        self.tableWidget.setHorizontalHeaderLabels(["Property", "Positive Area", "Negative Area", "Circumference.", " Function f(x)", "GLOBAL TOTAL"])

        for i, (label, key) in enumerate(zip(rows, keys)):
            self.tableWidget.setItem(i, 0, QTableWidgetItem(label))
            
            for j, col_key in enumerate(cols):
                res_dict = summary_data[col_key]
                val = 0.0
                
                if res_dict:
                    # SAFE GET: Tries the exact key, then common case variations
                    val = res_dict.get(key, 
                          res_dict.get(key.lower(), 
                          res_dict.get(key.capitalize(), 0.0)))
                
                self.tableWidget.setItem(i, j + 1, QTableWidgetItem(f"{val:.3f}"))
            
            # Global Total Column (using the same safe lookup)
            global_val = final_res.get(key, 0.0)
            self.tableWidget.setItem(i, 5, QTableWidgetItem(f"{global_val:.4f}"))
        
        self.tableWidget.resizeColumnsToContents()

    def clean_data(self):
            """
            Limpia todas las entradas, tablas y gráficos de la aplicación.
            """
            # 1. Limpiar Tablas de Entrada (Polígonos y Circunferencias)
            self.Tab_pos.setRowCount(0)
            self.Tab_neg.setRowCount(0)
            self.Tab_cir.setRowCount(0)

            # 2. Limpiar Entradas de Funciones y SpinBoxes
            self.Tab_fun.clear()
            self.lower.setValue(0.0)
            self.upper.setValue(0.0)

            # 3. Limpiar Tabla de Resultados
            self.tableWidget.setRowCount(0)

            # 4. Resetear ComboBox de Unidades (Opcional, vuelve al primero)
            self.comboBox.setCurrentIndex(0)

            # 5. Limpiar el Gráfico
            self.ax.clear()
            self.ax.grid(True, linestyle=':', alpha=0.6)
            self.ax.set_title("Preview Area")
            self.ax.set_xlabel("X")
            self.ax.set_ylabel("Y")
            self.canvas.draw()

            # 6. Mensaje en la barra de estado (si tienes una configurada)
            if hasattr(self, 'statusbar'):
                self.statusbar.showMessage("All data has been cleared.", 3000)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SectionCalculatorApp()
    window.show()
    sys.exit(app.exec_())