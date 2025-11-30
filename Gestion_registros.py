import cv2
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
import pandas as pd
from datetime import datetime
import sqlite3
import subprocess
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors

class GestionRegistros:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión de Registros")
        self.root.geometry("1400x800")  # Aumentado para más columnas
        self.root.configure(bg='#2c3e50')
        
        # Configuración de base de datos
        self.db_path = 'registros_asistencia.db'
        self.crear_tabla_bd()
        
        self.crear_interfaz()
        self.cargar_registros()

    def crear_tabla_bd(self):
        """Crea la tabla con los nuevos campos si no existe"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS registros_asistencia (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cedula TEXT NOT NULL,
                    nombre TEXT NOT NULL,
                    cargo TEXT NOT NULL,
                    correo TEXT,
                    fecha_entrada TEXT NOT NULL,
                    fecha_salida TEXT,
                    duracion TEXT,
                    estado TEXT DEFAULT 'Activo'
                )
            ''')
            
            conn.commit()
            conn.close()
            print("Tabla creada/existe con los nuevos campos")
        except Exception as e:
            messagebox.showerror("Error BD", f"Error creando tabla: {str(e)}")

    def crear_interfaz(self):
        # Marco principal
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Título
        titulo = tk.Label(main_frame, text="GESTIÓN DE REGISTROS DE ASISTENCIA", 
                         font=('Arial', 18, 'bold'), 
                         fg='white', bg='#2c3e50')
        titulo.pack(pady=20)
        
        # Frame de controles
        controles_frame = tk.Frame(main_frame, bg='#2c3e50')
        controles_frame.pack(fill='x', pady=10)
        
        # Botones de control
        btn_frame = tk.Frame(controles_frame, bg='#2c3e50')
        btn_frame.pack(pady=10)
        
        # Botones de acciones
        btn_editar = tk.Button(btn_frame, text="✏️ EDITAR REGISTRO", 
                              font=('Arial', 10, 'bold'),
                              bg='#f39c12', fg='white',
                              width=18, height=1,
                              command=self.editar_registro)
        btn_editar.grid(row=0, column=0, padx=5)
        
        btn_eliminar = tk.Button(btn_frame, text="🗑️ ELIMINAR REGISTRO", 
                               font=('Arial', 10, 'bold'),
                               bg='#e74c3c', fg='white',
                               width=18, height=1,
                               command=self.eliminar_registro)
        btn_eliminar.grid(row=0, column=1, padx=5)
        
        btn_exportar_excel = tk.Button(btn_frame, text="📊 EXPORTAR EXCEL", 
                                     font=('Arial', 10, 'bold'),
                                     bg='#27ae60', fg='white',
                                     width=18, height=1,
                                     command=self.exportar_excel)
        btn_exportar_excel.grid(row=0, column=2, padx=5)
        
        btn_exportar_pdf = tk.Button(btn_frame, text="📄 EXPORTAR PDF", 
                                   font=('Arial', 10, 'bold'),
                                   bg='#2980b9', fg='white',
                                   width=18, height=1,
                                   command=self.exportar_pdf)
        btn_exportar_pdf.grid(row=0, column=3, padx=5)
        
        btn_actualizar = tk.Button(btn_frame, text="🔄 ACTUALIZAR", 
                                 font=('Arial', 10, 'bold'),
                                 bg='#3498db', fg='white',
                                 width=18, height=1,
                                 command=self.cargar_registros)
        btn_actualizar.grid(row=0, column=4, padx=5)
        
        btn_volver = tk.Button(btn_frame, text="← VOLVER", 
                             font=('Arial', 10, 'bold'),
                             bg='#7f8c8d', fg='white',
                             width=18, height=1,
                             command=self.volver_panel)
        btn_volver.grid(row=0, column=5, padx=5)
        
        # Botón para agregar registro manual (NUEVO)
        btn_agregar = tk.Button(btn_frame, text="➕ AGREGAR REGISTRO", justify='center', 
                              font=('Arial', 10, 'bold'),
                              bg='#9b59b6', fg='white',
                              width=18, height=1,
                              command=self.agregar_registro_manual)
        btn_agregar.grid(row=0, column=6, padx=5)
        
        # Frame de búsqueda
        busqueda_frame = tk.Frame(controles_frame, bg='#2c3e50')
        busqueda_frame.pack(pady=10)
        
        tk.Label(busqueda_frame, text="Buscar:", 
                font=('Arial', 10), 
                fg='white', bg='#2c3e50').grid(row=0, column=0, padx=5)
        
        self.entry_busqueda = tk.Entry(busqueda_frame, font=('Arial', 10), width=30)
        self.entry_busqueda.grid(row=0, column=1, padx=5)
        self.entry_busqueda.bind('<KeyRelease>', self.buscar_registros)
        
        # Frame de la tabla
        tabla_frame = tk.Frame(main_frame, bg='#34495e')
        tabla_frame.pack(expand=True, fill='both', pady=10)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tabla_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        h_scrollbar = ttk.Scrollbar(tabla_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Tabla con nuevas columnas
        self.tree = ttk.Treeview(tabla_frame, 
                                columns=('ID', 'Cédula', 'Nombre', 'Cargo', 'Correo', 
                                        'Fecha Entrada', 'Fecha Salida', 'Duración', 'Estado'),
                                show='headings',
                                yscrollcommand=v_scrollbar.set,
                                xscrollcommand=h_scrollbar.set)
        
        # Configurar columnas (ajustadas para nuevos campos)
        columnas = [
            ('ID', 60),
            ('Cédula', 100),
            ('Nombre', 150),
            ('Cargo', 120),
            ('Correo', 180),
            ('Fecha Entrada', 150),
            ('Fecha Salida', 150),
            ('Duración', 100),
            ('Estado', 80)
        ]
        
        for col, width in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor=tk.CENTER)
        
        self.tree.pack(expand=True, fill='both')
        
        v_scrollbar.config(command=self.tree.yview)
        h_scrollbar.config(command=self.tree.xview)
        
        # Doble click para editar
        self.tree.bind('<Double-1>', lambda e: self.editar_registro())

    def cargar_registros(self, filtro=None):
        """Carga registros desde la base de datos"""
        try:
            # Limpiar tabla
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if filtro:
                cursor.execute('''
                    SELECT * FROM registros_asistencia 
                    WHERE cedula LIKE ? OR nombre LIKE ? OR cargo LIKE ? OR correo LIKE ?
                    ORDER BY fecha_entrada DESC
                ''', (f'%{filtro}%', f'%{filtro}%', f'%{filtro}%', f'%{filtro}%'))
            else:
                cursor.execute('''
                    SELECT * FROM registros_asistencia 
                    ORDER BY fecha_entrada DESC
                ''')
            
            registros = cursor.fetchall()
            conn.close()
            
            # Insertar algunos datos de ejemplo si la tabla está vacía (para pruebas)
            if not registros:
                self.insertar_datos_ejemplo()
                self.cargar_registros(filtro)
                return
            
            for registro in registros:
                self.tree.insert('', tk.END, values=registro)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando registros: {str(e)}")

    def insertar_datos_ejemplo(self):
        """Inserta datos de ejemplo para probar los nuevos campos"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            datos_ejemplo = [
                ('123456789', 'Juan Pérez', 'Gerente', 'juan@empresa.com', 
                 '2024-01-15 08:00:00', '2024-01-15 17:00:00', '9 horas', 'Activo'),
                ('987654321', 'María García', 'Analista', 'maria@empresa.com', 
                 '2024-01-15 08:15:00', '2024-01-15 17:30:00', '9 horas 15 min', 'Activo'),
                ('456789123', 'Carlos López', 'Desarrollador', 'carlos@empresa.com', 
                 '2024-01-15 07:45:00', None, 'En curso', 'Activo')
            ]
            
            cursor.executemany('''
                INSERT INTO registros_asistencia 
                (cedula, nombre, cargo, correo, fecha_entrada, fecha_salida, duracion, estado)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', datos_ejemplo)
            
            conn.commit()
            conn.close()
            print("Datos de ejemplo insertados")
            
        except Exception as e:
            print(f"Error insertando datos ejemplo: {str(e)}")

    def agregar_registro_manual(self):
        """Agrega un nuevo registro manualmente"""
        ventana_agregar = tk.Toplevel(self.root)
        ventana_agregar.title("Agregar Nuevo Registro")
        ventana_agregar.geometry("500x600")
        ventana_agregar.configure(bg='#34495e')
        
        tk.Label(ventana_agregar, text="AGREGAR NUEVO REGISTRO", 
                font=('Arial', 14, 'bold'), 
                fg='white', bg='#34495e').pack(pady=20)
        
        frame_campos = tk.Frame(ventana_agregar, bg='#34495e')
        frame_campos.pack(pady=10, padx=20, fill='both', expand=True)
        
        # Campos para nuevo registro
        campos = [
            ("Cédula*:", ""),
            ("Nombre*:", ""),
            ("Cargo*:", ""),
            ("Correo:", ""),
            ("Fecha Entrada*:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Fecha Salida:", ""),
            ("Duración:", ""),
            ("Estado:", "Activo")
        ]
        
        entries = {}
        for i, (label, valor_default) in enumerate(campos):
            tk.Label(frame_campos, text=label, font=('Arial', 10), 
                    fg='white', bg='#34495e').grid(row=i, column=0, sticky='w', pady=8)
            
            entry = tk.Entry(frame_campos, font=('Arial', 10), width=30)
            entry.insert(0, valor_default)
            entry.grid(row=i, column=1, padx=10, pady=8)
            entries[label] = entry
        
        def guardar_nuevo_registro():
            try:
                # Validar campos obligatorios
                if not entries["Cédula*:"].get() or not entries["Nombre*:"].get() or not entries["Cargo*:"].get() or not entries["Fecha Entrada*:"].get():
                    messagebox.showerror("Error", "Por favor complete los campos obligatorios (*)")
                    return
                
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO registros_asistencia 
                    (cedula, nombre, cargo, correo, fecha_entrada, fecha_salida, duracion, estado)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    entries["Cédula*:"].get(),
                    entries["Nombre*:"].get(),
                    entries["Cargo*:"].get(),
                    entries["Correo:"].get(),
                    entries["Fecha Entrada*:"].get(),
                    entries["Fecha Salida:"].get(),
                    entries["Duración:"].get(),
                    entries["Estado:"].get()
                ))
                
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Éxito", "Registro agregado correctamente")
                ventana_agregar.destroy()
                self.cargar_registros()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error agregando registro: {str(e)}")
        
        btn_guardar = tk.Button(ventana_agregar, text="💾 GUARDAR REGISTRO", 
                               font=('Arial', 12, 'bold'),
                               bg='#27ae60', fg='white',
                               command=guardar_nuevo_registro)
        btn_guardar.pack(pady=20)
        
        # Info campos obligatorios
        tk.Label(ventana_agregar, text="* Campos obligatorios", 
                font=('Arial', 8), 
                fg='#e74c3c', bg='#34495e').pack(pady=5)

    def buscar_registros(self, event=None):
        """Filtra registros según la búsqueda"""
        filtro = self.entry_busqueda.get()
        self.cargar_registros(filtro)

    def editar_registro(self):
        """Edita el registro seleccionado"""
        seleccionado = self.tree.selection()
        if not seleccionado:
            messagebox.showwarning("Advertencia", "Por favor, seleccione un registro para editar")
            return
        
        item = seleccionado[0]
        valores = self.tree.item(item, 'values')
        
        # Ventana de edición
        ventana_edicion = tk.Toplevel(self.root)
        ventana_edicion.title("Editar Registro")
        ventana_edicion.geometry("500x600")
        ventana_edicion.configure(bg='#34495e')
        
        tk.Label(ventana_edicion, text="EDITAR REGISTRO", 
                font=('Arial', 14, 'bold'), 
                fg='white', bg='#34495e').pack(pady=20)
        
        frame_campos = tk.Frame(ventana_edicion, bg='#34495e')
        frame_campos.pack(pady=10, padx=20, fill='both', expand=True)
        
        # Campos editables con nuevos campos
        campos = [
            ("Cédula*:", valores[1]),
            ("Nombre*:", valores[2]),
            ("Cargo*:", valores[3]),
            ("Correo:", valores[4]),
            ("Fecha Entrada*:", valores[5]),
            ("Fecha Salida:", valores[6]),
            ("Duración:", valores[7]),
            ("Estado:", valores[8])
        ]
        
        entries = {}
        for i, (label, valor) in enumerate(campos):
            tk.Label(frame_campos, text=label, font=('Arial', 10), 
                    fg='white', bg='#34495e').grid(row=i, column=0, sticky='w', pady=8)
            
            entry = tk.Entry(frame_campos, font=('Arial', 10), width=30)
            entry.insert(0, valor)
            entry.grid(row=i, column=1, padx=10, pady=8)
            entries[label] = entry
        
        def guardar_cambios():
            try:
                # Validar campos obligatorios
                if not entries["Cédula*:"].get() or not entries["Nombre*:"].get() or not entries["Cargo*:"].get() or not entries["Fecha Entrada*:"].get():
                    messagebox.showerror("Error", "Por favor complete los campos obligatorios (*)")
                    return
                
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    UPDATE registros_asistencia 
                    SET cedula=?, nombre=?, cargo=?, correo=?, 
                        fecha_entrada=?, fecha_salida=?, duracion=?, estado=?
                    WHERE id=?
                ''', (
                    entries["Cédula*:"].get(),
                    entries["Nombre*:"].get(),
                    entries["Cargo*:"].get(),
                    entries["Correo:"].get(),
                    entries["Fecha Entrada*:"].get(),
                    entries["Fecha Salida:"].get(),
                    entries["Duración:"].get(),
                    entries["Estado:"].get(),
                    valores[0]
                ))
                
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Éxito", "Registro actualizado correctamente")
                ventana_edicion.destroy()
                self.cargar_registros()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error actualizando registro: {str(e)}")
        
        btn_guardar = tk.Button(ventana_edicion, text="💾 GUARDAR CAMBIOS", 
                               font=('Arial', 12, 'bold'),
                               bg='#27ae60', fg='white',
                               command=guardar_cambios)
        btn_guardar.pack(pady=20)

    # Los métodos eliminar_registro, exportar_excel, exportar_pdf y volver_panel 
    # se mantienen igual que en el código anterior (pero adaptados a los nuevos campos)

    def eliminar_registro(self):
        """Elimina el registro seleccionado"""
        seleccionado = self.tree.selection()
        if not seleccionado:
            messagebox.showwarning("Advertencia", "Por favor, seleccione un registro para eliminar")
            return
        
        if messagebox.askyesno("Confirmar", "¿Está seguro de que desea eliminar este registro?"):
            item = seleccionado[0]
            valores = self.tree.item(item, 'values')
            
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute('DELETE FROM registros_asistencia WHERE id=?', (valores[0],))
                conn.commit()
                conn.close()
                
                self.tree.delete(item)
                messagebox.showinfo("Éxito", "Registro eliminado correctamente")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error eliminando registro: {str(e)}")

    def exportar_excel(self):
        """Exporta los registros a Excel"""
        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query('SELECT * FROM registros_asistencia', conn)
            conn.close()
            
            if df.empty:
                messagebox.showwarning("Advertencia", "No hay registros para exportar")
                return
            
            fecha_actual = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            nombre_archivo = f"registros_asistencia_{fecha_actual}.xlsx"
            
            df.to_excel(nombre_archivo, index=False, engine='openpyxl')
            messagebox.showinfo("Éxito", f"Registros exportados a {nombre_archivo}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando a Excel: {str(e)}")

    def exportar_pdf(self):
        """Exporta los registros a PDF"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM registros_asistencia')
            registros = cursor.fetchall()
            conn.close()
            
            if not registros:
                messagebox.showwarning("Advertencia", "No hay registros para exportar")
                return
            
            fecha_actual = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            nombre_archivo = f"registros_asistencia_{fecha_actual}.pdf"
            
            c = canvas.Canvas(nombre_archivo, pagesize=letter)
            width, height = letter
            
            # Título
            c.setFont("Helvetica-Bold", 16)
            c.drawString(100, height - 100, "REPORTE DE REGISTROS DE ASISTENCIA")
            c.setFont("Helvetica", 10)
            c.drawString(100, height - 120, f"Generado el: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Preparar datos de la tabla con nuevos campos
            datos = [['ID', 'Cédula', 'Nombre', 'Cargo', 'Correo', 'Fecha Entrada', 'Fecha Salida', 'Duración', 'Estado']]
            for registro in registros:
                datos.append(list(registro))
            
            # Crear tabla
            tabla = Table(datos, colWidths=[30, 70, 100, 80, 120, 100, 100, 60, 50])
            tabla.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 7)
            ]))
            
            tabla.wrapOn(c, width, height)
            tabla.drawOn(c, 30, height - 450)
            
            c.save()
            messagebox.showinfo("Éxito", f"Registros exportados a {nombre_archivo}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando a PDF: {str(e)}")

    def volver_panel(self):
        """Regresa al panel de administración"""
        self.root.destroy()
        # subprocess.Popen(['python', 'panel_administrador.py'])

def iniciar_gestion_registros():
    root = tk.Tk()
    app = GestionRegistros(root)
    root.mainloop()

if __name__ == "__main__":
    iniciar_gestion_registros()