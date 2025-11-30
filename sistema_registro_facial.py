import tkinter as tk
from tkinter import ttk, messagebox
import cv2
import os
import numpy as np
from PIL import Image, ImageTk
import threading
import time
import pickle
import json
from datetime import datetime

class SistemaRegistroFacial:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Registro y Reconocimiento Facial")
        self.root.geometry("1000x700")
        self.root.configure(bg='#2c3e50')
        
        # Variables de control
        self.capturando = False
        self.reconociendo = False
        self.cap = None
        
        # Cargar clasificador de rostros
        try:
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        except:
            # Si no encuentra el archivo, intentar cargarlo manualmente
            self.face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
            
        self.font = cv2.FONT_HERSHEY_SIMPLEX
        
        # Directorios y archivos de datos
        self.data_dir = "data_faces"
        self.usuarios_file = "usuarios.json"
        self.registros_file = "registros.json"
        
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
        # Inicializar datos
        self.usuarios = self.cargar_usuarios()
        self.registros = self.cargar_registros()
        
        # Modelo de reconocimiento
        self.modelo_entrenado = False
        self.etiquetas = []
        self.rostros = []
        self.nombres = {}
        
        # Crear interfaz
        self.crear_interfaz()

    def cargar_usuarios(self):
        """Cargar usuarios desde archivo JSON"""
        if os.path.exists(self.usuarios_file):
            try:
                with open(self.usuarios_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error cargando usuarios: {e}")
                return {}
        return {}

    def cargar_registros(self):
        """Cargar registros desde archivo JSON"""
        if os.path.exists(self.registros_file):
            try:
                with open(self.registros_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error cargando registros: {e}")
                return []
        return []

    def guardar_usuarios(self):
        """Guardar usuarios en archivo JSON"""
        try:
            with open(self.usuarios_file, 'w', encoding='utf-8') as f:
                json.dump(self.usuarios, f, indent=2, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron guardar los usuarios: {e}")

    def guardar_registros(self):
        """Guardar registros en archivo JSON"""
        try:
            with open(self.registros_file, 'w', encoding='utf-8') as f:
                json.dump(self.registros, f, indent=2, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron guardar los registros: {e}")

    def crear_interfaz(self):
        """Crear la interfaz gráfica con pestañas"""
        # Notebook (pestañas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Pestaña de Registro
        self.frame_registro = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.frame_registro, text="📝 Registro de Usuarios")
        
        # Pestaña de Reconocimiento
        self.frame_reconocimiento = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.frame_reconocimiento, text="👤 Reconocimiento Facial")
        
        # Pestaña de Reportes
        self.frame_reportes = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.frame_reportes, text="📊 Reportes y Estadísticas")
        
        # Configurar cada pestaña
        self.crear_pestaña_registro()
        self.crear_pestaña_reconocimiento()
        self.crear_pestaña_reportes()

    def crear_pestaña_registro(self):
        """Crear la pestaña de registro de usuarios"""
        # Frame principal de registro
        main_frame = ttk.Frame(self.frame_registro)
        main_frame.pack(fill='both', expand=True)
        
        # Left frame - Formulario de registro
        left_frame = ttk.LabelFrame(main_frame, text="Formulario de Registro", padding="10")
        left_frame.grid(row=0, column=0, padx=5, pady=5, sticky='nsew')
        
        # Right frame - Vista de cámara
        right_frame = ttk.LabelFrame(main_frame, text="Vista de Cámara", padding="10")
        right_frame.grid(row=0, column=1, padx=5, pady=5, sticky='nsew')
        
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Formulario de registro
        ttk.Label(left_frame, text="ID de Usuario:").grid(row=0, column=0, sticky='w', pady=5)
        self.entry_id = ttk.Entry(left_frame, width=20)
        self.entry_id.grid(row=0, column=1, pady=5, padx=5)
        
        ttk.Label(left_frame, text="Nombre Completo:").grid(row=1, column=0, sticky='w', pady=5)
        self.entry_nombre = ttk.Entry(left_frame, width=20)
        self.entry_nombre.grid(row=1, column=1, pady=5, padx=5)
        
        ttk.Label(left_frame, text="Departamento:").grid(row=2, column=0, sticky='w', pady=5)
        self.entry_departamento = ttk.Entry(left_frame, width=20)
        self.entry_departamento.grid(row=2, column=1, pady=5, padx=5)
        
        ttk.Label(left_frame, text="Cargo:").grid(row=3, column=0, sticky='w', pady=5)
        self.entry_cargo = ttk.Entry(left_frame, width=20)
        self.entry_cargo.grid(row=3, column=1, pady=5, padx=5)
        
        # Botones de registro
        btn_frame = ttk.Frame(left_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="📸 Capturar Rostro", 
                  command=self.iniciar_captura_registro).pack(pady=5)
        ttk.Button(btn_frame, text="💾 Guardar Usuario", 
                  command=self.guardar_usuario).pack(pady=5)
        ttk.Button(btn_frame, text="🔄 Reiniciar", 
                  command=self.limpiar_formulario).pack(pady=5)
        
        # Vista de cámara para registro
        self.lbl_video_registro = ttk.Label(right_frame, text="Cámara no iniciada", 
                                          background="#34495e", foreground="#ecf0f1", 
                                          anchor="center", font=("Arial", 12))
        self.lbl_video_registro.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Contador de capturas
        self.contador_var = tk.StringVar(value="Capturas: 0/30")
        ttk.Label(right_frame, textvariable=self.contador_var, font=("Arial", 10)).pack(pady=5)

    def crear_pestaña_reconocimiento(self):
        """Crear la pestaña de reconocimiento facial"""
        main_frame = ttk.Frame(self.frame_reconocimiento)
        main_frame.pack(fill='both', expand=True)
        
        # Video frame
        video_frame = ttk.LabelFrame(main_frame, text="Reconocimiento en Tiempo Real", padding="10")
        video_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.lbl_video_reconocimiento = ttk.Label(video_frame, text="Cámara no iniciada", 
                                                background="#34495e", foreground="#ecf0f1", 
                                                anchor="center", font=("Arial", 12))
        self.lbl_video_reconocimiento.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Controles
        controls_frame = ttk.Frame(main_frame)
        controls_frame.pack(pady=10)
        
        ttk.Button(controls_frame, text="🎯 Iniciar Reconocimiento", 
                  command=self.iniciar_reconocimiento).pack(side='left', padx=5)
        ttk.Button(controls_frame, text="⏹️ Detener", 
                  command=self.detener_todo).pack(side='left', padx=5)
        ttk.Button(controls_frame, text="🔧 Entrenar Modelo", 
                  command=self.entrenar_modelo).pack(side='left', padx=5)
        
        # Información de reconocimiento
        info_frame = ttk.LabelFrame(main_frame, text="Último Reconocimiento", padding="10")
        info_frame.pack(fill='x', padx=5, pady=5)
        
        self.info_reconocimiento = tk.Text(info_frame, height=4, width=50, state=tk.DISABLED)
        scrollbar_info = ttk.Scrollbar(info_frame, orient=tk.VERTICAL, command=self.info_reconocimiento.yview)
        self.info_reconocimiento.configure(yscrollcommand=scrollbar_info.set)
        
        self.info_reconocimiento.pack(side='left', fill='both', expand=True)
        scrollbar_info.pack(side='right', fill='y')

    def crear_pestaña_reportes(self):
        """Crear la pestaña de reportes y estadísticas"""
        main_frame = ttk.Frame(self.frame_reportes)
        main_frame.pack(fill='both', expand=True)
        
        # Lista de usuarios registrados
        users_frame = ttk.LabelFrame(main_frame, text="Usuarios Registrados", padding="10")
        users_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Treeview para usuarios
        columns = ('id', 'nombre', 'departamento', 'cargo', 'fecha_registro')
        self.tree_usuarios = ttk.Treeview(users_frame, columns=columns, show='headings', height=10)
        
        # Definir columnas
        self.tree_usuarios.heading('id', text='ID')
        self.tree_usuarios.heading('nombre', text='Nombre')
        self.tree_usuarios.heading('departamento', text='Departamento')
        self.tree_usuarios.heading('cargo', text='Cargo')
        self.tree_usuarios.heading('fecha_registro', text='Fecha Registro')
        
        self.tree_usuarios.column('id', width=80)
        self.tree_usuarios.column('nombre', width=150)
        self.tree_usuarios.column('departamento', width=120)
        self.tree_usuarios.column('cargo', width=120)
        self.tree_usuarios.column('fecha_registro', width=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(users_frame, orient=tk.VERTICAL, command=self.tree_usuarios.yview)
        self.tree_usuarios.configure(yscrollcommand=scrollbar.set)
        
        self.tree_usuarios.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Botones de reportes
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="🔄 Actualizar Lista", 
                  command=self.actualizar_lista_usuarios).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="📊 Ver Registros", 
                  command=self.mostrar_registros).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="📝 Exportar Reporte", 
                  command=self.exportar_reporte).pack(side='left', padx=5)
        
        # Actualizar lista de usuarios
        self.actualizar_lista_usuarios()

    def validar_formulario(self):
        """Validar que el formulario esté completo"""
        campos = [
            self.entry_id.get().strip(),
            self.entry_nombre.get().strip(),
            self.entry_departamento.get().strip(),
            self.entry_cargo.get().strip()
        ]
        
        if not all(campos):
            messagebox.showerror("Error", "Por favor, complete todos los campos")
            return False
            
        user_id = self.entry_id.get().strip()
        if user_id in self.usuarios:
            messagebox.showerror("Error", "El ID de usuario ya existe")
            return False
            
        return True

    def iniciar_captura_registro(self):
        """Iniciar captura de rostros para registro"""
        if not self.validar_formulario():
            return
            
        user_id = self.entry_id.get().strip()
        self.capturando = True
        self.cap = cv2.VideoCapture(0)
        
        if not self.cap.isOpened():
            messagebox.showerror("Error", "No se puede acceder a la cámara")
            self.capturando = False
            return
            
        user_dir = os.path.join(self.data_dir, user_id)
        if not os.path.exists(user_dir):
            os.makedirs(user_dir)
            
        # Iniciar captura en hilo separado
        thread = threading.Thread(target=self.capturar_rostros_registro, args=(user_dir,))
        thread.daemon = True
        thread.start()

    def capturar_rostros_registro(self, user_dir):
        """Capturar rostros para un usuario específico"""
        count = 0
        max_capturas = 30
        
        while self.capturando and count < max_capturas:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                rostro = gray[y:y+h, x:x+w]
                
                if count < max_capturas:
                    img_path = os.path.join(user_dir, f"{count}.jpg")
                    cv2.imwrite(img_path, rostro)
                    count += 1
                    self.contador_var.set(f"Capturas: {count}/{max_capturas}")
                    
                cv2.putText(frame, f"Capturando: {count}/{max_capturas}", (10, 30), 
                           self.font, 1, (255, 255, 255), 2, cv2.LINE_AA)
            
            self.mostrar_frame_registro(frame)
            time.sleep(0.1)
            
        self.cap.release()
        self.capturando = False
        
        # Actualizar interfaz en el hilo principal
        self.root.after(0, lambda: messagebox.showinfo("Éxito", f"Captura completada. {count} imágenes guardadas."))

    def guardar_usuario(self):
        """Guardar usuario en el sistema"""
        if not self.validar_formulario():
            return
            
        user_id = self.entry_id.get().strip()
        user_dir = os.path.join(self.data_dir, user_id)
        
        # Verificar que se hayan capturado imágenes
        if not os.path.exists(user_dir) or len(os.listdir(user_dir)) == 0:
            messagebox.showerror("Error", "Primero debe capturar imágenes del rostro")
            return
        
        user_data = {
            'id': user_id,
            'nombre': self.entry_nombre.get().strip(),
            'departamento': self.entry_departamento.get().strip(),
            'cargo': self.entry_cargo.get().strip(),
            'fecha_registro': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'imagenes': len(os.listdir(user_dir))
        }
        
        self.usuarios[user_id] = user_data
        self.guardar_usuarios()
        self.actualizar_lista_usuarios()
        self.limpiar_formulario()
        
        messagebox.showinfo("Éxito", f"Usuario {user_data['nombre']} registrado correctamente.")

    def limpiar_formulario(self):
        """Limpiar el formulario de registro"""
        self.entry_id.delete(0, tk.END)
        self.entry_nombre.delete(0, tk.END)
        self.entry_departamento.delete(0, tk.END)
        self.entry_cargo.delete(0, tk.END)
        self.contador_var.set("Capturas: 0/30")

    def mostrar_frame_registro(self, frame):
        """Mostrar frame en la pestaña de registro"""
        frame = cv2.resize(frame, (400, 300))
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)
        imgtk = ImageTk.PhotoImage(image=img)
        self.lbl_video_registro.configure(image=imgtk)
        self.lbl_video_registro.image = imgtk

    def mostrar_frame_reconocimiento(self, frame):
        """Mostrar frame en la pestaña de reconocimiento"""
        frame = cv2.resize(frame, (640, 480))
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)
        imgtk = ImageTk.PhotoImage(image=img)
        self.lbl_video_reconocimiento.configure(image=imgtk)
        self.lbl_video_reconocimiento.image = imgtk

    def actualizar_lista_usuarios(self):
        """Actualizar la lista de usuarios en la pestaña de reportes"""
        # Limpiar treeview
        for item in self.tree_usuarios.get_children():
            self.tree_usuarios.delete(item)
            
        # Agregar usuarios
        for user_id, user_data in self.usuarios.items():
            self.tree_usuarios.insert('', 'end', values=(
                user_data['id'],
                user_data['nombre'],
                user_data['departamento'],
                user_data['cargo'],
                user_data['fecha_registro']
            ))

    def entrenar_modelo(self):
        """Entrenar el modelo de reconocimiento facial"""
        if len(self.usuarios) == 0:
            messagebox.showerror("Error", "No hay usuarios registrados para entrenar")
            return
            
        self.agregar_mensaje_reconocimiento("Iniciando entrenamiento del modelo...")
        
        # Ejecutar en hilo separado
        thread = threading.Thread(target=self.proceso_entrenamiento)
        thread.daemon = True
        thread.start()

    def proceso_entrenamiento(self):
        """Proceso de entrenamiento del modelo"""
        self.rostros = []
        self.etiquetas = []
        self.nombres = {}
        id_count = 0
        
        # Recorrer usuarios registrados
        for user_id, user_data in self.usuarios.items():
            user_dir = os.path.join(self.data_dir, user_id)
            if os.path.isdir(user_dir):
                self.nombres[id_count] = user_data['nombre']
                for img_name in os.listdir(user_dir):
                    if img_name.endswith('.jpg'):
                        img_path = os.path.join(user_dir, img_name)
                        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                        if img is not None:
                            img = cv2.resize(img, (100, 100))
                            self.rostros.append(img)
                            self.etiquetas.append(id_count)
                id_count += 1
                
        if len(self.rostros) == 0:
            self.root.after(0, lambda: messagebox.showerror("Error", "No hay imágenes para entrenar"))
            return
            
        # Guardar modelo
        datos_modelo = {
            'rostros': self.rostros,
            'etiquetas': self.etiquetas,
            'nombres': self.nombres
        }
        
        with open("modelo_entrenado.pkl", "wb") as f:
            pickle.dump(datos_modelo, f)
            
        self.modelo_entrenado = True
        mensaje = f"Modelo entrenado con {len(self.rostros)} imágenes de {id_count} personas"
        self.root.after(0, lambda: self.agregar_mensaje_reconocimiento(mensaje))

    def agregar_mensaje_reconocimiento(self, mensaje):
        """Agregar mensaje al área de texto de reconocimiento"""
        self.info_reconocimiento.configure(state=tk.NORMAL)
        self.info_reconocimiento.insert(tk.END, f"{datetime.now().strftime('%H:%M:%S')} - {mensaje}\n")
        self.info_reconocimiento.see(tk.END)
        self.info_reconocimiento.configure(state=tk.DISABLED)

    def iniciar_reconocimiento(self):
        """Iniciar reconocimiento facial"""
        if not self.modelo_entrenado:
            messagebox.showerror("Error", "Primero debe entrenar el modelo")
            return
            
        self.reconociendo = True
        self.cap = cv2.VideoCapture(0)
        
        if not self.cap.isOpened():
            messagebox.showerror("Error", "No se puede acceder a la cámara")
            self.reconociendo = False
            return
            
        self.agregar_mensaje_reconocimiento("Iniciando reconocimiento facial...")
        
        # Iniciar en hilo separado
        thread = threading.Thread(target=self.proceso_reconocimiento)
        thread.daemon = True
        thread.start()

    def proceso_reconocimiento(self):
        """Proceso de reconocimiento facial en tiempo real"""
        while self.reconociendo:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                rostro = gray[y:y+h, x:x+w]
                
                # Realizar reconocimiento
                nombre, confianza = self.reconocer_rostro(rostro)
                
                if nombre != "Desconocido":
                    text = f"{nombre} ({int(confianza)}%)"
                    color = (0, 255, 0)
                    
                    # Registrar reconocimiento
                    if confianza > 70:  # Umbral de confianza
                        self.registrar_reconocimiento(nombre, confianza)
                else:
                    text = "Desconocido"
                    color = (0, 0, 255)
                    
                cv2.putText(frame, text, (x, y-10), self.font, 0.9, color, 2, cv2.LINE_AA)
            
            self.mostrar_frame_reconocimiento(frame)
            
        self.cap.release()

    def reconocer_rostro(self, rostro):
        """Reconocer un rostro usando el modelo entrenado"""
        if not self.modelo_entrenado:
            return "Desconocido", 0
            
        rostro = cv2.resize(rostro, (100, 100))
        mejor_distancia = float('inf')
        mejor_id = -1
        
        for i, rostro_entrenado in enumerate(self.rostros):
            diferencia = cv2.absdiff(rostro, rostro_entrenado)
            distancia = np.mean(diferencia)
            
            if distancia < mejor_distancia:
                mejor_distancia = distancia
                mejor_id = self.etiquetas[i]
        
        if mejor_distancia < 50:
            confianza = max(0, 100 - mejor_distancia)
            nombre = self.nombres.get(mejor_id, "Desconocido")
            return nombre, confianza
        else:
            return "Desconocido", 0

    def registrar_reconocimiento(self, nombre, confianza):
        """Registrar un reconocimiento exitoso"""
        registro = {
            'nombre': nombre,
            'fecha_hora': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'confianza': confianza
        }
        
        self.registros.append(registro)
        self.guardar_registros()
        
        mensaje = f"Reconocido: {nombre} ({confianza:.1f}%)"
        self.root.after(0, lambda: self.agregar_mensaje_reconocimiento(mensaje))

    def mostrar_registros(self):
        """Mostrar ventana con registros de reconocimientos"""
        if not self.registros:
            messagebox.showinfo("Registros", "No hay registros de reconocimientos")
            return
            
        # Crear ventana emergente
        ventana_registros = tk.Toplevel(self.root)
        ventana_registros.title("Registros de Reconocimiento")
        ventana_registros.geometry("600x400")
        
        # Treeview para registros
        columns = ('nombre', 'fecha_hora', 'confianza')
        tree_registros = ttk.Treeview(ventana_registros, columns=columns, show='headings', height=15)
        
        tree_registros.heading('nombre', text='Nombre')
        tree_registros.heading('fecha_hora', text='Fecha y Hora')
        tree_registros.heading('confianza', text='Confianza (%)')
        
        tree_registros.column('nombre', width=150)
        tree_registros.column('fecha_hora', width=200)
        tree_registros.column('confianza', width=100)
        
        # Agregar registros
        for registro in reversed(self.registros):  # Más recientes primero
            tree_registros.insert('', 'end', values=(
                registro['nombre'],
                registro['fecha_hora'],
                f"{registro['confianza']:.1f}%"
            ))
        
        scrollbar = ttk.Scrollbar(ventana_registros, orient=tk.VERTICAL, command=tree_registros.yview)
        tree_registros.configure(yscrollcommand=scrollbar.set)
        
        tree_registros.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

    def exportar_reporte(self):
        """Exportar reporte a archivo de texto"""
        if not self.usuarios:
            messagebox.showerror("Error", "No hay datos para exportar")
            return
            
        try:
            with open("reporte_usuarios.txt", "w", encoding='utf-8') as f:
                f.write("REPORTE DE USUARIOS REGISTRADOS\n")
                f.write("=" * 50 + "\n\n")
                
                for user_id, user_data in self.usuarios.items():
                    f.write(f"ID: {user_data['id']}\n")
                    f.write(f"Nombre: {user_data['nombre']}\n")
                    f.write(f"Departamento: {user_data['departamento']}\n")
                    f.write(f"Cargo: {user_data['cargo']}\n")
                    f.write(f"Fecha Registro: {user_data['fecha_registro']}\n")
                    f.write(f"Imágenes: {user_data.get('imagenes', 0)}\n")
                    f.write("-" * 30 + "\n")
                
                f.write(f"\nTotal de usuarios: {len(self.usuarios)}\n")
                f.write(f"Total de reconocimientos: {len(self.registros)}\n")
                
            messagebox.showinfo("Éxito", "Reporte exportado como 'reporte_usuarios.txt'")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar el reporte: {e}")

    def detener_todo(self):
        """Detener todos los procesos"""
        self.capturando = False
        self.reconociendo = False
        if self.cap is not None:
            self.cap.release()
        self.agregar_mensaje_reconocimiento("Proceso detenido")

# CÓDIGO PRINCIPAL - FUERA DE LA CLASE
if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaRegistroFacial(root)
    root.mainloop()

    