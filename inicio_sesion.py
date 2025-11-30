import cv2
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import hashlib
import json
import os
from datetime import datetime

class loginAdministrador:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Administracion - Login")
        self.root.geometry("400x300")
        self.root.configure(bg='#2c3e50')

        # se colocan las credenciales del administrador
        self.admin_credentials = {
            "usuario":"admin",
            "contraseña": self.hash_password("admin123") #ponemos la contrasena por defecto, se puede cambiar despues
        }

        self.crear_interfaz()

    def hash_password(self, password):
        """Encriptamos contrasena usando SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def crear_interfaz(self):
        #Mraco Pirncipal de la interfaz
        main_frame = tk.Frame(self.root, bg="#2c3e50")
        main_frame.pack(expand=True, fill='both', padx=20, pady=20)

        #titulo 
        titulo = tk.Label(main_frame, text="INICIO SESION AMINISTRADOR", font=('Arial', 16, 'bold'), fg='white', bg='#2c3e50')
        titulo.pack(pady=20)

        #Marco para los comps de entrada
        input_frame = tk.Frame(main_frame, bg='#2c3e50')
        input_frame.pack(pady=20)

        #capo de usuario
        tk.Label(input_frame, text='👤Usuario:', font=('Arial', 12), fg='white', bg='#2c3e50').grid(row=0, column=0, sticky='w', pady=10)

        self.entry_usuario = tk.Entry(input_frame, font=('Arial', 12), width=20)
        self.entry_usuario.grid(row=0, column=1, padx=10, pady=10)

        #el campo para la contrasena
        tk.Label(input_frame, text="🔒Contraseña:", font=('Arial', 12), fg='white', bg='#2c3e50').grid(row=1, column=0, sticky='w', pady=10)

        self.entry_contrasena = tk.Entry(input_frame, font=('Arial', 12), width=20, show='*')
        self.entry_contrasena.grid(row=1, column=1, padx=10, pady=10)

        #El marco para los botones
        button_frame = tk.Frame(main_frame, bg='#2c3e50')
        button_frame.pack(pady=20)

        # el botoin de inciio de sesion
        btn_login = tk.Button(button_frame, text="INICIAR SESION", font=('Arial', 12, 'bold'), bg='#27ae60', fg='white', width=15, height=2, command=self.verificar_login)
        btn_login.pack(pady=10)

        #El boton para salir
        btn_salir = tk.Button(button_frame, text='SALIR', font=('Arial', 10), bg='#e74c3c', fg='white', command=self.root.quit)
        btn_salir.pack(pady=5)

        # bind enter key para iniciar sesion - CORREGIDO
        self.entry_contrasena.bind('<Return>', lambda event: self.verificar_login())  # Cambiado a 'Return' con R mayúscula
        self.entry_usuario.bind('<Return>', lambda event: self.verificar_login())     # Agregado para campo usuario también

    def verificar_login(self):
        usuario = self.entry_usuario.get()
        contrasena = self.entry_contrasena.get()

        if not usuario or not contrasena:
            messagebox.showerror("Error", "Por favor, complete todos los campos")
            return
        
        contrasena_hash = self.hash_password(contrasena)

        # CORRECCIÓN: Cambiar "contrasena" por "contraseña" para que coincida con el diccionario
        if (usuario == self.admin_credentials["usuario"] and 
            contrasena_hash == self.admin_credentials["contraseña"]):  # Cambiado aquí
            messagebox.showinfo("Exito", "Inicio de sesion exitoso")
            self.abrir_panel_administrador()
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")

    def abrir_panel_administrador(self):
        #cerrar ventan del login
        self.root.destroy()

        #abrir panel de administrador
        panel_admin = PanelAdministrador()
        panel_admin.iniciar()

class PanelAdministrador:
    def __init__(self):
        self.root = None
        self.tree = None  # Agregado para evitar errores

    def iniciar(self):
        self.root = tk.Tk()
        self.root.title("Panel de Administracion")
        self.root.geometry("600x400")
        self.root.configure(bg='#34495e')

        self.crear_interfaz_admin()
        self.root.mainloop()
    
    def crear_interfaz_admin(self):
        #marco principal
        main_frame = tk.Frame(self.root, bg='#34495e')
        main_frame.pack(expand=True, fill='both', padx=20, pady=20)

        #titulo
        titulo = tk.Label(main_frame, text="PANEL DE ADMINISTRACION", font=('Arial', 18, 'bold'), fg='white', bg='#34495e')
        titulo.pack(pady=30)

        #marco para los botones
        button_frame = tk.Frame(main_frame, bg='#34495e')
        button_frame.pack(pady=20)

        #Boton del modulo de registro facial
        btn_registro = tk.Button(button_frame, text="MODULO DE REGISTRO FACIAL", font=('Arial', 12, 'bold'), bg='#2980b9', fg='white', width=25, height=2, command=self.abrir_modulo_registro)
        btn_registro.pack(pady=15)
        
        # Boton consulat de los registros creados por el sistema
        btn_consulta = tk.Button(button_frame, text="CONSULTA DE REGISTROS", font=('Arial', 12, 'bold'), bg='#8e44ad', fg='white', width=25, height=2, command=self.consultar_registros)
        btn_consulta.pack(pady=15)

        # boton para cerrra la sesion
        btn_logout = tk.Button(button_frame, text="CERRAR SESION", font=('Arial', 10), bg='#e74c3c', fg='white', width=15, height=1, command=self.cerrar_sesion)
        btn_logout.pack(pady=20)

    def abrir_modulo_registro(self):
        #abrimos el modulo del sistema de registro facial
        try:
            subprocess.Popen(['python', 'sistema_registro_facial.py'])
            messagebox.showinfo("Modulo registro", "Abriendo Modulo de registro facial...")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el modulo: {str(e)}")
    
    def consultar_registros(self):
        """Mostramos los registros guardados en el sistema"""
        try:
            ventana_consulta = tk.Toplevel(self.root)
            ventana_consulta.title("Consulta de registros")
            ventana_consulta.geometry("800x500")
            ventana_consulta.configure(bg='#2c3e50')

            #Titulo
            tk.Label(ventana_consulta, text="REGISTROS GUARDADOS", font=('Arial',16, 'bold',), fg='white', bg='#2c3e50').pack(pady=20)
            
            #crear un treeview para mostrar los registros 
            frame_table = tk.Frame(ventana_consulta, bg='#2c3e50')
            frame_table.pack(expand=True, fill='both', padx=20, pady=10)

            #Scrollbar
            scrollbar = ttk.Scrollbar(frame_table)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

            #Tabla
            self.tree = ttk.Treeview(frame_table, columns=('ID', 'Nombre', 'Fecha'), show="headings", yscrollcommand=scrollbar.set)
            self.tree.heading('ID', text='ID')
            self.tree.heading("Nombre", text="Nombre")
            self.tree.heading('Fecha', text='Fecha de registro')

            self.tree.column('ID', width=100)
            self.tree.column('Nombre', width=200)
            self.tree.column('Fecha', width=200)

            self.tree.pack(expand=True, fill='both')
            scrollbar.config(command=self.tree.yview)

            # Botón Actualizar - AGREGADO
            btn_actualizar = tk.Button(ventana_consulta, text="🔄 Actualizar", 
                                     font=('Arial', 10), bg='#3498db', fg='white',
                                     command=self.cargar_registros)
            btn_actualizar.pack(pady=10)

            #cargar datos
            self.cargar_registros()

        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los registros: {str(e)}")
    
    def cargar_registros(self):
        """Cargar los registros de tu base de datos"""
        try:
            # Verificar si self.tree existe
            if not hasattr(self, 'tree') or self.tree is None:
                return
                
            #limpiamos la tabla primero
            for item in self.tree.get_children():
                self.tree.delete(item)

            registros = []

            # cargar los datos de rostros
            if os.path.exists('datos_rostros.json'):
                with open('datos_rostros.json', 'r', encoding='utf-8') as f:
                    datos_rostros = json.load(f)
                
                for nombre, datos in datos_rostros.items():
                    fecha_registro = datos.get('fecha_registro', 'No disponible')
                    id_persona = datos.get('id', 'N/A')
                    registros.append((id_persona, nombre, fecha_registro))
            
            elif os.path.exists('usuarios_registrados.json'):
                with open('usuarios_registrados.json', 'r', encoding='utf-8') as f:
                    usuarios = json.load(f)

                for usuario in usuarios:
                    id_persona = usuario.get('id', 'N/A')
                    nombre = usuario.get('nombre', 'Desconocido')
                    fecha = usuario.get('fecha_registro', 'No disponible')
                    registros.append((id_persona, nombre, fecha))

            if not registros:
                self.tree.insert('', tk.END, values=("No hay", "registros", "guardados"))
            else:
                for registro in registros:
                    self.tree.insert('', tk.END, values=registro)

        except json.JSONDecodeError as e:
            messagebox.showerror("Error", f"Error al leer archivo JSON: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar registros: {str(e)}")

    def cerrar_sesion(self):
        """Método para cerrar sesión - AGREGADO"""
        if messagebox.askyesno("Cerrar Sesión", "¿Está seguro de que desea cerrar sesión?"):
            self.root.destroy()
            # Volver al login
            root = tk.Tk()
            app = loginAdministrador(root)
            root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    app = loginAdministrador(root)
    root.mainloop()