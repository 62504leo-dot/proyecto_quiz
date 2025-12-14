import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os

# Importamos TU motor
try:
    from lc_9_generador_examen import motor_generar_examen
except ImportError:
    # Por si acaso no encuentra el archivo al probar
    motor_generar_examen = None

class AppExamen:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Evaluación IA")
        
        # 1. MAXIMIZAR VENTANA (Funciona en Windows)
        try:
            self.root.state('zoomed') 
        except:
            self.root.attributes('-fullscreen', True) # Opción B para Linux/Mac

        # Configuración de estilo general
        self.bg_color = "#f0f2f5"  # Gris muy suave para el fondo
        self.root.configure(bg=self.bg_color)
        
        # Variables
        self.preguntas = []
        self.ruta_pdf = ""
        self.font_titulo = ("Segoe UI", 24, "bold")
        self.font_texto = ("Segoe UI", 12)
        self.font_boton = ("Segoe UI", 12, "bold")

        # --- CONTENEDOR PRINCIPAL ---
        # Usamos un frame principal que ocupe todo
        self.frame_principal = tk.Frame(root, bg=self.bg_color)
        self.frame_principal.pack(fill="both", expand=True)

        # Iniciamos en Pantalla 1
        self.mostrar_pantalla_carga()

    # ========================================================
    # UTILERÍAS DE DISEÑO
    # ========================================================
    def limpiar_pantalla(self):
        for widget in self.frame_principal.winfo_children():
            widget.destroy()

    def crear_boton(self, padre, texto, comando, color_bg="#1877f2", color_fg="white"):
        # Función para crear botones bonitos estandarizados
        btn = tk.Button(padre, text=texto, command=comando,
                        font=self.font_boton, bg=color_bg, fg=color_fg,
                        activebackground="#145dbf", activeforeground="white",
                        bd=0, padx=20, pady=10, cursor="hand2")
        return btn

    # ========================================================
    # PANTALLA 1: SUBIR PDF
    # ========================================================
    def mostrar_pantalla_carga(self):
        self.limpiar_pantalla()
        
        # Contenedor centrado
        panel_centro = tk.Frame(self.frame_principal, bg="white", padx=40, pady=40, bd=1, relief="solid")
        panel_centro.place(relx=0.5, rely=0.5, anchor="center") # Esto centra el cuadro en la pantalla

        tk.Label(panel_centro, text="📝 Generador de Examenes IA", 
                 font=self.font_titulo, bg="white", fg="#333").pack(pady=(0, 20))

        tk.Label(panel_centro, text="Paso 1: Selecciona tu archivo PDF", 
                 font=("Segoe UI", 14), bg="white", fg="#666").pack(pady=10)

        # Botón Seleccionar
        self.crear_boton(panel_centro, "📂 Buscar PDF...", self.seleccionar_pdf, "#42b72a").pack(pady=10)

        self.lbl_archivo = tk.Label(panel_centro, text="Ningún archivo seleccionado", bg="white", fg="#999", font=("Segoe UI", 10, "italic"))
        self.lbl_archivo.pack(pady=5)

        # Separador
        tk.Frame(panel_centro, height=2, bd=1, relief="sunken").pack(fill="x", pady=20)

        # Botón Generar (Desactivado al inicio)
        self.btn_generar = self.crear_boton(panel_centro, "✨ GENERAR PREGUNTAS ✨", self.hilo_generar, "#cccccc")
        self.btn_generar.config(state="disabled")
        self.btn_generar.pack(pady=10)

    def seleccionar_pdf(self):
        filename = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if filename:
            self.ruta_pdf = filename
            nombre_archivo = os.path.basename(filename)
            self.lbl_archivo.config(text=f"✅ Archivo: {nombre_archivo}", fg="green")
            # Activar botón generar con color azul
            self.btn_generar.config(state="normal", bg="#1877f2", fg="white")

    def hilo_generar(self):
        self.btn_generar.config(text="🔄 Procesando... Espere", state="disabled", bg="#cccccc")
        threading.Thread(target=self.llamar_motor).start()

    def llamar_motor(self):
        if motor_generar_examen:
            datos = motor_generar_examen(self.ruta_pdf)
        else:
            # Mock por si fallan las importaciones
            datos = [] 
            
        if datos and len(datos) > 0:
            self.preguntas = datos
            self.root.after(0, self.mostrar_pantalla_examen)
        else:
            self.root.after(0, lambda: messagebox.showerror("Error", "No se pudo leer el PDF o la IA falló."))
            self.root.after(0, lambda: self.btn_generar.config(text="Reintentar", state="normal", bg="#1877f2"))

    # ========================================================
    # PANTALLA 2: EXAMEN (Scrollable y Centrado)
    # ========================================================
    def mostrar_pantalla_examen(self):
        self.limpiar_pantalla()
        
        # Título superior fijo
        header = tk.Frame(self.frame_principal, bg="white", pady=15)
        header.pack(fill="x")
        tk.Label(header, text="⏱️ Evaluación en Curso", font=self.font_titulo, bg="white", fg="#333").pack()

        # --- ÁREA SCROLLABLE ---
        canvas = tk.Canvas(self.frame_principal, bg=self.bg_color, highlightthickness=0)
        scrollbar = tk.Scrollbar(self.frame_principal, orient="vertical", command=canvas.yview)
        
        # Frame interior que contendrá las preguntas
        self.scrollable_frame = tk.Frame(canvas, bg=self.bg_color)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        # Truco para centrar el frame dentro del canvas
        canvas.create_window((self.root.winfo_screenwidth() // 2, 0), window=self.scrollable_frame, anchor="n")

        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- GENERAR PREGUNTAS ---
        self.variables_radios = [] 

        for i, item in enumerate(self.preguntas):
            # Tarjeta blanca para cada pregunta
            tarjeta = tk.Frame(self.scrollable_frame, bg="white", bd=1, relief="solid", padx=20, pady=20)
            tarjeta.pack(pady=15, ipadx=10, ipady=5) # Padding externo
            
            # Pregunta
            tk.Label(tarjeta, text=f"{i+1}. {item['pregunta']}", 
                     font=("Segoe UI", 14, "bold"), bg="white", wraplength=700, justify="center").pack(pady=(0, 15))

            # Opciones
            var = tk.StringVar(value="Sin responder")
            self.variables_radios.append(var)

            for opcion in item["opciones"]:
                # Radiobutton estilizado (dentro de lo posible en tk)
                r = tk.Radiobutton(tarjeta, text=opcion, variable=var, value=opcion,
                                   font=("Segoe UI", 12), bg="white", activebackground="white",
                                   cursor="hand2", wraplength=600)
                r.pack(anchor="w", pady=2, padx=20)

        # Botón Finalizar al final del scroll
        frame_btn = tk.Frame(self.scrollable_frame, bg=self.bg_color, pady=30)
        frame_btn.pack()
        self.crear_boton(frame_btn, "🏁 Terminar y Calificar", self.calificar, "#e63946").pack()

    # ========================================================
    # PANTALLA 3: RESULTADOS DETALLADOS
    # ========================================================
    def calificar(self):
        aciertos = 0
        total = len(self.preguntas)
        
        self.resultados_ui = []

        for i, item in enumerate(self.preguntas):
            usuario = self.variables_radios[i].get()
            
            # --- AQUÍ ESTÁ EL ARREGLO ---
            # Buscamos la respuesta correcta sin importar cómo la llamó la IA
            correcta = item.get("respuesta_correcta", item.get("correcta", "N/A"))
            # ----------------------------
            
            es_correcta = (usuario == correcta)
            if es_correcta:
                aciertos += 1
            
            self.resultados_ui.append({
                "pregunta": item.get("pregunta", "Pregunta sin texto"), # También protegemos esto por si acaso
                "usuario": usuario,
                "correcta": correcta,
                "es_correcta": es_correcta,
                "num": i + 1
            })

        nota = (aciertos / total) * 10
        self.mostrar_pantalla_resultados(nota)

    def mostrar_pantalla_resultados(self, nota):
        self.limpiar_pantalla()

        # Header fijo
        header = tk.Frame(self.frame_principal, bg="white", pady=20)
        header.pack(fill="x")
        
        color_nota = "#28a745" if nota >= 6 else "#dc3545"
        tk.Label(header, text="📊 Resultados Finales", font=self.font_titulo, bg="white", fg="#333").pack()
        tk.Label(header, text=f"Calificación: {nota:.1f} / 10", font=("Segoe UI", 36, "bold"), bg="white", fg=color_nota).pack()

        # --- ÁREA SCROLLABLE PARA EL REPORTE ---
        canvas = tk.Canvas(self.frame_principal, bg=self.bg_color, highlightthickness=0)
        scrollbar = tk.Scrollbar(self.frame_principal, orient="vertical", command=canvas.yview)
        
        scrollable_frame = tk.Frame(canvas, bg=self.bg_color)
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        # Centrar contenido
        canvas.create_window((self.root.winfo_screenwidth() // 2, 0), window=scrollable_frame, anchor="n")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- PINTAR DETALLES ---
        for res in self.resultados_ui:
            # Color de borde según acierto/error
            color_borde = "#28a745" if res["es_correcta"] else "#dc3545"
            bg_tarjeta = "#d4edda" if res["es_correcta"] else "#f8d7da" # Verde claro o Rojo claro
            
            tarjeta = tk.Frame(scrollable_frame, bg="white", bd=2, relief="flat", padx=20, pady=15)
            # Truco para borde de color: Frame dentro de Frame con padding
            borde = tk.Frame(scrollable_frame, bg=color_borde, padx=2, pady=2)
            borde.pack(pady=10)
            
            tarjeta = tk.Frame(borde, bg="white", padx=20, pady=15, width=700)
            tarjeta.pack()

            # Texto Pregunta
            tk.Label(tarjeta, text=f"Pregunta {res['num']}", font=("Segoe UI", 10, "bold"), bg="white", fg="#666").pack(anchor="w")
            tk.Label(tarjeta, text=res['pregunta'], font=("Segoe UI", 12, "bold"), bg="white", wraplength=650).pack(anchor="w", pady=(0, 10))

            if res["es_correcta"]:
                tk.Label(tarjeta, text="✅ ¡Correcta!", font=("Segoe UI", 12, "bold"), bg="white", fg="#28a745").pack(anchor="w")
            else:
                tk.Label(tarjeta, text="❌ Incorrecta", font=("Segoe UI", 12, "bold"), bg="white", fg="#dc3545").pack(anchor="w")
                tk.Label(tarjeta, text=f"Tu respuesta: {res['usuario']}", font=("Segoe UI", 11), bg="white", fg="red").pack(anchor="w")
                tk.Label(tarjeta, text=f"Respuesta correcta: {res['correcta']}", font=("Segoe UI", 11, "bold"), bg="white", fg="green").pack(anchor="w")

        # Botón Salir
        frame_fin = tk.Frame(scrollable_frame, bg=self.bg_color, pady=30)
        frame_fin.pack()
        self.crear_boton(frame_fin, "🏠 Volver al Inicio", self.mostrar_pantalla_carga, "#555").pack()


if __name__ == "__main__":
    ventana = tk.Tk()
    app = AppExamen(ventana)
    ventana.mainloop()