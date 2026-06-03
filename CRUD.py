import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
from datetime import datetime

# --- CONEXIÓN A BASE DE DATOS ---
def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="proyecto_finalu6"
    )

class SistemaCIA:
    def __init__(self, root):
        self.root = root
        self.root.title("SGE CIA - Control Académico")
        self.root.geometry("1200x800")
        self.root.configure(bg="#f4f4f4")
        
        self.color_rojo = "#d32f2f"
        self.color_oscuro = "#333333"
        self.es_registro = False
        
        self.pantalla_login()

    def limpiar_pantalla(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # --- SISTEMA DE ACCESO (LOGIN Y REGISTRO) ---
    def pantalla_login(self):
        self.limpiar_pantalla()
        bg = tk.Frame(self.root, bg=self.color_oscuro)
        bg.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        self.caja = tk.Frame(bg, bg="white", padx=40, pady=40, highlightthickness=4)
        self.caja.config(highlightbackground=self.color_rojo)
        self.caja.place(relx=0.5, rely=0.5, anchor="center", width=380)
        
        self.lbl_log = tk.Label(self.caja, text="SGE CIA", font=("Segoe UI", 22, "bold"), bg="white")
        self.lbl_log.pack()
        
        tk.Label(self.caja, text="Usuario", bg="white").pack(anchor="w", pady=(10,0))
        self.ent_u = tk.Entry(self.caja, font=("Arial", 12), bg="#f1f1f1", bd=0)
        self.ent_u.pack(fill="x", pady=5, ipady=8)

        tk.Label(self.caja, text="Contraseña", bg="white").pack(anchor="w")
        self.ent_p = tk.Entry(self.caja, font=("Arial", 12), bg="#f1f1f1", bd=0, show="*")
        self.ent_p.pack(fill="x", pady=5, ipady=8)

        self.btn_acc = tk.Button(self.caja, text="ENTRAR", bg=self.color_rojo, fg="white", 
                                font=("bold"), bd=0, command=self.validar_acceso)
        self.btn_acc.pack(fill="x", pady=20, ipady=10)

        self.lbl_swap = tk.Label(self.caja, text="Registrar nueva cuenta", fg=self.color_rojo, bg="white", cursor="hand2")
        self.lbl_swap.pack()
        self.lbl_swap.bind("<Button-1>", lambda e: self.toggle_registro())

    def toggle_registro(self):
        self.es_registro = not self.es_registro
        self.lbl_log.config(text="REGISTRO" if self.es_registro else "SGE CIA")
        self.btn_acc.config(text="CREAR CUENTA" if self.es_registro else "ENTRAR", 
                            command=self.registrar_usuario if self.es_registro else self.validar_acceso)
        self.lbl_swap.config(text="Volver al Login" if self.es_registro else "Registrar nueva cuenta")

    def registrar_usuario(self):
        u, p = self.ent_u.get(), self.ent_p.get()
        if not u or not p: return messagebox.showwarning("Error", "Complete los campos")
        db = conectar(); cur = db.cursor()
        cur.execute("INSERT INTO perfil (Usuario, Contraseña) VALUES (%s, %s)", (u, p))
        db.commit(); db.close()
        messagebox.showinfo("Éxito", "Usuario creado"); self.toggle_registro()

    def validar_acceso(self):
        u, p = self.ent_u.get(), self.ent_p.get()
        db = conectar(); cur = db.cursor()
        cur.execute("SELECT * FROM perfil WHERE Usuario=%s AND Contraseña=%s", (u, p))
        if cur.fetchone(): self.main_app()
        else: messagebox.showerror("Error", "Datos incorrectos")
        db.close()

    # --- INTERFAZ PRINCIPAL ---
    def main_app(self):
        self.limpiar_pantalla()
        sidebar = tk.Frame(self.root, bg=self.color_oscuro, width=100)
        sidebar.pack(side="left", fill="y")
        
        btns = [("📝", "Asistencia", self.view_asistencia), ("🎓", "Carreras", self.view_carreras),
                ("👥", "Grupos", self.view_grupos), ("📚", "Materias", self.view_materias), 
                ("🔍", "Consultas", self.view_consultas)]
        
        for icon, txt, cmd in btns:
            tk.Button(sidebar, text=f"{icon}\n{txt}", bg=self.color_oscuro, fg="white", bd=0, pady=20, command=cmd).pack(fill="x")

        tk.Button(sidebar, text="🚪\nSalir", bg="#1a1a1a", fg="#ff4444", bd=0, pady=20, 
                  command=self.pantalla_login).pack(side="bottom", fill="x")

        self.container = tk.Frame(self.root, bg="#f4f4f4", padx=30, pady=20)
        self.container.pack(side="right", expand=True, fill="both")
        self.view_asistencia()

    # --- VISTA: ASISTENCIA (PASAR LISTA MODIFICADA CON CARRERA) ---
    def view_asistencia(self):
        self.limpiar_contenedor()
        f = tk.Frame(self.container, bg="white", padx=15, pady=15, relief="solid", bd=1); f.pack(fill="x")
        
        tk.Label(f, text="Grupo:").grid(row=0, column=0, padx=2)
        self.cb_g = ttk.Combobox(f, state="readonly", width=12); self.cb_g.grid(row=0, column=1, padx=5)
        
        tk.Label(f, text="Materia:").grid(row=0, column=2, padx=2)
        self.cb_m = ttk.Combobox(f, state="readonly", width=15); self.cb_m.grid(row=0, column=3, padx=5)

        tk.Label(f, text="Carrera:").grid(row=0, column=4, padx=2)
        self.cb_c_asist = ttk.Combobox(f, state="readonly", width=15); self.cb_c_asist.grid(row=0, column=5, padx=5)

        self.dict_materias = {}
        self.dict_carreras_asist = {}
        
        db = conectar(); cur = db.cursor()
        cur.execute("SELECT DISTINCT nombre FROM grupo"); self.cb_g['values'] = [r[0] for r in cur.fetchall()]
        
        cur.execute("SELECT id_materia, Nombre FROM materias")
        for id_mat, nom_mat in cur.fetchall():
            self.dict_materias[nom_mat] = id_mat
        self.cb_m['values'] = list(self.dict_materias.keys())

        cur.execute("SELECT id_carrera, Nombre FROM carreras")
        for id_car, nom_car in cur.fetchall():
            self.dict_carreras_asist[nom_car] = id_car
        self.cb_c_asist['values'] = list(self.dict_carreras_asist.keys())
        
        db.close()

        tk.Button(f, text="Cargar Alumnos", command=self.dibujar_lista_alumnos).grid(row=0, column=6, padx=10)
        self.scroll_frame = tk.Frame(self.container, bg="white"); self.scroll_frame.pack(fill="both", expand=True, pady=10)
        self.lista_checks = []

    def dibujar_lista_alumnos(self):
        for w in self.scroll_frame.winfo_children(): w.destroy()
        self.lista_checks = []
        
        if not self.cb_g.get():
            return messagebox.showwarning("Aviso", "Seleccione un grupo primero")
        if not self.cb_c_asist.get():
            return messagebox.showwarning("Aviso", "Seleccione una carrera primero")
            
        id_carrera_seleccionada = self.dict_carreras_asist[self.cb_c_asist.get()]
        
        db = conectar(); cur = db.cursor()
        cur.execute("SELECT ID, Nombre_alumno, carrera FROM grupo WHERE nombre=%s AND carrera=%s", 
                    (self.cb_g.get(), id_carrera_seleccionada))
        filas = cur.fetchall()
        
        if not filas:
            messagebox.showinfo("Aviso", "No hay alumnos registrados en este grupo para la carrera seleccionada.")
        
        for id_al, nom, car in filas:
            row = tk.Frame(self.scroll_frame, bg="white"); row.pack(fill="x", pady=2)
            tk.Label(row, text=f"{nom} | Carrera: {self.cb_c_asist.get()}", bg="white", width=50, anchor="w").pack(side="left", padx=10)
            v = tk.IntVar(value=1)
            tk.Checkbutton(row, variable=v, bg="white").pack(side="right", padx=20)
            self.lista_checks.append((id_al, v))
            
        db.close()
        
        if filas:
            tk.Button(self.container, text="GUARDAR ASISTENCIA", bg=self.color_oscuro, fg="white", command=self.guardar_asistencia).pack(fill="x", pady=5)

    def guardar_asistencia(self):
        if not self.cb_m.get(): return messagebox.showwarning("Aviso", "Seleccione Materia")
        if not self.lista_checks: return messagebox.showwarning("Aviso", "No hay alumnos para registrar")
        
        id_materia_sel = self.dict_materias[self.cb_m.get()]
        db = conectar(); cur = db.cursor()
        fecha = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        try:
            for id_grupo, v in self.lista_checks:
                cur.execute(
                    "INSERT INTO asistencia (id_materia, id_grupo, asistio, fecha) VALUES (%s, %s, %s, %s)",
                    (id_materia_sel, id_grupo, v.get(), fecha)
                )
            db.commit()
            messagebox.showinfo("Éxito", "Asistencia registrada correctamente")
        except mysql.connector.Error as err:
            messagebox.showerror("Error de Base de Datos", f"No se pudo guardar:\n{err}")
        finally:
            db.close()

    # --- VISTA: CONSULTAS CON BOTONES DE INYECCIÓN MASIVA Y ACTUALIZAR ---
    def view_consultas(self):
        self.limpiar_contenedor()
        header = tk.Frame(self.container, bg="white", padx=15, pady=15, relief="solid", bd=1); header.pack(fill="x")
        
        tk.Label(header, text="Materia:").grid(row=0, column=0)
        cb_m_filtro = ttk.Combobox(header, state="readonly"); cb_m_filtro.grid(row=0, column=1, padx=5)
        
        tk.Label(header, text="Carrera:").grid(row=0, column=2)
        cb_c_filtro = ttk.Combobox(header, state="readonly"); cb_c_filtro.grid(row=0, column=3, padx=5)
        
        self.dict_carreras = {}
        
        db = conectar(); cur = db.cursor()
        cur.execute("SELECT Nombre FROM materias"); cb_m_filtro['values'] = [r[0] for r in cur.fetchall()]
        
        cur.execute("SELECT id_carrera, Nombre FROM carreras")
        for id_car, nom_car in cur.fetchall():
            self.dict_carreras[nom_car] = id_car
            
        cb_c_filtro['values'] = list(self.dict_carreras.keys())
        db.close()

        columnas = ("Alumno", "Materia", "Carrera", "Asistió", "Fecha")
        self.tree = ttk.Treeview(self.container, columns=columnas, show="headings")
        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        self.tree.pack(expand=True, fill="both", pady=10)

        def buscar():
            for i in self.tree.get_children(): self.tree.delete(i)
            db = conectar(); cur = db.cursor()
            
            query = "SELECT ID, nombre_alumno, materia, carrera, asistio, fecha FROM v_asistencia WHERE 1=1"
            params = []
            
            if cb_m_filtro.get(): 
                query += " AND materia LIKE %s"
                params.append(cb_m_filtro.get())
                
            if cb_c_filtro.get(): 
                query += " AND carrera = %s"
                params.append(self.dict_carreras[cb_c_filtro.get()])
            
            cur.execute(query, tuple(params))
            filas = cur.fetchall()
            
            if not filas and not (cb_m_filtro.get() == "" and cb_c_filtro.get() == ""):
                messagebox.showinfo("Búsqueda", "No se encontraron registros que coincidan con los filtros seleccionados.")
                
            for r in filas:
                asist_text = "SÍ" if r[4] == 1 or r[4] == "SÍ" else "NO"
                
                nombre_carrera_mostrar = r[3]
                for nombre, id_c in self.dict_carreras.items():
                    if str(id_c) == str(r[3]):
                        nombre_carrera_mostrar = nombre
                        break
                        
                self.tree.insert("", "end", iid=r[0], values=(r[1], r[2], nombre_carrera_mostrar, asist_text, r[5]))
            db.close()

        # Botón Buscar
        tk.Button(header, text="Buscar", command=buscar).grid(row=0, column=4, padx=5)
        
        # --- NUEVO BOTÓN: ACTUALIZAR TABLA (Limpia filtros y recarga todo) ---
        def actualizar_tabla():
            cb_m_filtro.set('')
            cb_c_filtro.set('')
            buscar()

        tk.Button(header, text="🔄 Actualizar Tabla", bg="#34495e", fg="white", command=actualizar_tabla).grid(row=0, column=5, padx=5)

        # Cargar los datos inicialmente al abrir la vista
        buscar()
        
        # --- BOTONES DE ACCIONES ---
        btn_f = tk.Frame(self.container)
        btn_f.pack(fill="x")
        tk.Button(btn_f, text="Eliminar Registro", bg=self.color_rojo, fg="white", command=self.eliminar_asistencia).pack(side="left", padx=5)
        tk.Button(btn_f, text="Editar Estado", bg="#f39c12", fg="white", command=self.editar_asistencia).pack(side="left", padx=5)
        
        # --- BOTONES DE INYECCIÓN MASIVA (SÓLO VISTA DE CONSULTAS) ---
        tk.Button(btn_f, text="⚠️ Iny. Masiva Asistencia (50)", bg="#8e44ad", fg="white", font=("bold"), command=self.ejecutar_inyeccion_masiva).pack(side="right", padx=5)
        tk.Button(btn_f, text="📚 Iny. Masiva Materias (50)", bg="#2980b9", fg="white", font=("bold"), command=self.ejecutar_inyeccion_materias).pack(side="right", padx=5)
        tk.Button(btn_f, text="👥 Iny. Masiva Grupos (50)", bg="#27ae60", fg="white", font=("bold"), command=self.ejecutar_inyeccion_grupos).pack(side="right", padx=5)

    # =========================================================================
    # LÓGICA DE INYECCIONES MASIVAS
    # =========================================================================
    def ejecutar_inyeccion_masiva(self):
        if not messagebox.askyesno("Confirmar Ataque", "¿Deseas lanzar la inyección automática de 50 registros a la tabla 'asistencia'?"):
            return

        db = conectar(); cur = db.cursor()
        fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        try:
            cur.execute("TRUNCATE mysql.slow_log;")
            cur.execute("SELECT ID FROM grupo LIMIT 10")
            lista_alumnos = [r[0] for r in cur.fetchall()]
            
            if not lista_alumnos:
                return messagebox.showwarning("Error", "Necesitas tener alumnos registrados en la tabla 'grupo' primero.")
            
            for i in range(1, 51):
                id_materia = 1                                      
                id_grupo_alumno = lista_alumnos[i % len(lista_alumnos)] 
                asistio = i % 2                                     
                
                sql_insert = "INSERT INTO asistencia (id_materia, id_grupo, asistio, fecha) VALUES (%s, %s, %s, %s)"
                cur.execute(sql_insert, (id_materia, id_grupo_alumno, asistio, fecha_actual))
                
            db.commit()
            messagebox.showinfo("Fase 1 Completada", "¡Inyección masiva en Asistencia exitosa!")
            
        except mysql.connector.Error as err:
            messagebox.showerror("Error en el ataque", f"Se detuvo el proceso:\n{err}")
        finally:
            db.close()

    def ejecutar_inyeccion_materias(self):
        if not messagebox.askyesno("Confirmar Inyección", "¿Deseas lanzar la inyección de 50 registros a la tabla 'materias'?"):
            return

        db = conectar(); cur = db.cursor()
        try:
            for i in range(1, 51):
                nombre_materia = f"Materia Inyectada {i}"
                cur.execute("INSERT INTO materias (Nombre) VALUES (%s)", (nombre_materia,))
            db.commit()
            messagebox.showinfo("Éxito", "¡Inyección de 50 materias completada con éxito!")
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Fallo al inyectar materias:\n{err}")
        finally:
            db.close()

    def ejecutar_inyeccion_grupos(self):
        if not messagebox.askyesno("Confirmar Inyección", "¿Deseas lanzar la inyección de 50 registros a la tabla 'grupo'?"):
            return

        db = conectar(); cur = db.cursor()
        try:
            cur.execute("SELECT id_carrera FROM carreras LIMIT 1")
            res = cur.fetchone()
            id_carrera = res[0] if res else 1 

            for i in range(1, 51):
                nombre_grupo = f"Grupo_Iny_{((i-1)//10)+1}" 
                nombre_alumno = f"Alumno Inyectado {i}"
                cur.execute("INSERT INTO grupo (nombre, Nombre_alumno, carrera) VALUES (%s, %s, %s)", 
                            (nombre_grupo, nombre_alumno, id_carrera))
            db.commit()
            messagebox.showinfo("Éxito", "¡Inyección de 50 alumnos/grupos completada con éxito!")
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Fallo al inyectar grupos:\n{err}")
        finally:
            db.close()

    def eliminar_asistencia(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Aviso", "Seleccione una fila")
        if messagebox.askyesno("Confirmar", "¿Eliminar registro?"):
            db = conectar(); cur = db.cursor()
            cur.execute("DELETE FROM asistencia WHERE id_asistencia=%s", (sel[0],))
            db.commit(); db.close(); self.tree.delete(sel)

    def editar_asistencia(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Aviso", "Seleccione una fila")
        
        db = conectar(); cur = db.cursor()
        cur.execute("UPDATE asistencia SET asistio = NOT asistio WHERE id_asistencia=%s", (sel[0],))
        db.commit(); db.close()
        
        messagebox.showinfo("Fase 4 OK", "Registro actualizado desde la interfaz.\n\nRevisa la tabla 'auditoria_historial' o 'papelera_oculta' en tu consola.")

    # --- VISTAS AUXILIARES ---
    def view_carreras(self):
        self.limpiar_contenedor()
        tk.Label(self.container, text="Carrera:").pack(); n = tk.Entry(self.container); n.pack()
        
        def sv():
            db = conectar(); cur = db.cursor()
            cur.execute("INSERT INTO carreras (Nombre) VALUES (%s)", (n.get(),))
            db.commit(); db.close(); messagebox.showinfo("OK", "Guardado")
        tk.Button(self.container, text="Guardar", command=sv).pack(pady=10)

    def view_grupos(self):
        self.limpiar_contenedor()
        tk.Label(self.container, text="Grupo:").pack(); g = tk.Entry(self.container); g.pack()
        tk.Label(self.container, text="Alumno:").pack(); a = tk.Entry(self.container); a.pack()
        tk.Label(self.container, text="Carrera (ID numérico de la carrera):").pack(); c = tk.Entry(self.container); c.pack()
        def sv():
            db=conectar(); cur=db.cursor(); cur.execute("INSERT INTO grupo (nombre, Nombre_alumno, carrera) VALUES (%s,%s,%s)",(g.get(),a.get(),c.get()))
            db.commit(); db.close(); messagebox.showinfo("OK", "Guardado")
        tk.Button(self.container, text="Guardar", command=sv).pack(pady=10)

    def view_materias(self):
        self.limpiar_contenedor()
        tk.Label(self.container, text="Materia:").pack(); m = tk.Entry(self.container); m.pack()
        def sv():
            db=conectar(); cur=db.cursor(); cur.execute("INSERT INTO materias (Nombre) VALUES (%s)",(m.get(),))
            db.commit(); db.close(); messagebox.showinfo("OK", "Guardado")
        tk.Button(self.container, text="Guardar", command=sv).pack(pady=10)

    def limpiar_contenedor(self):
        for w in self.container.winfo_children(): w.destroy()

if __name__ == "__main__":
    root = tk.Tk(); app = SistemaCIA(root); root.mainloop()