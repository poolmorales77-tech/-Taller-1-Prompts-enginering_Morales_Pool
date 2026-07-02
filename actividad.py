import tkinter as tk
from tkinter import messagebox
import json
import os


class GestorDeTareasApp:
    """
    Aplicación Gestor de Tareas con:
    - Interfaz mejorada (UX)
    - Persistencia en JSON
    - Búsqueda en tiempo real
    - Contador de tareas
    """

    ARCHIVO_DATOS = "tareas.json"

    def __init__(self):
        # ---------------- Ventana principal ----------------
        self.ventana = tk.Tk()
        self.ventana.title("Gestor de Tareas")
        self.ventana.geometry("650x450")
        self.ventana.minsize(650, 450)
        self.ventana.configure(bg="#f4f6f8")  # fondo suave moderno

        # Fuente base (Tkinter estándar)
        self.fuente = ("Segoe UI", 10)

        # Lista interna de tareas (fuente de datos)
        self.tareas = []

        # Construcción de interfaz
        self._crear_interfaz()

        # Cargar datos guardados
        self.cargar_tareas()

    # ---------------------------------------------------------------
    # INTERFAZ
    # ---------------------------------------------------------------
    def _crear_interfaz(self):
        """Construye la interfaz con mejor diseño visual."""

        # Contenedor principal
        self.contenedor_principal = tk.Frame(
            self.ventana,
            bg="#f4f6f8"
        )
        self.contenedor_principal.pack(fill="both", expand=True, padx=20, pady=20)

        # ===========================================================
        # HEADER (título + contador)
        # ===========================================================
        self.frame_header = tk.Frame(self.contenedor_principal, bg="#f4f6f8")
        self.frame_header.pack(fill="x", pady=(0, 10))

        self.titulo = tk.Label(
            self.frame_header,
            text="Gestor de Tareas",
            font=("Segoe UI", 16, "bold"),
            bg="#f4f6f8",
            fg="#2c3e50"
        )
        self.titulo.pack(side="left")

        self.contador_label = tk.Label(
            self.frame_header,
            text="Total: 0",
            font=("Segoe UI", 11),
            bg="#f4f6f8",
            fg="#7f8c8d"
        )
        self.contador_label.pack(side="right")

        # ===========================================================
        # FRAME SUPERIOR (entrada + botones)
        # ===========================================================
        self.frame_superior = tk.Frame(self.contenedor_principal, bg="#f4f6f8")
        self.frame_superior.pack(fill="x", pady=(5, 10))

        self.entrada_tarea = tk.Entry(
            self.frame_superior,
            font=self.fuente,
            relief="flat",
            bd=5
        )
        self.entrada_tarea.pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=5)

        self.frame_botones = tk.Frame(self.frame_superior, bg="#f4f6f8")
        self.frame_botones.pack(side="right")

        # Botón agregar
        self.boton_agregar = tk.Button(
            self.frame_botones,
            text="Agregar",
            command=self.agregar_tarea,
            bg="#2ecc71",
            fg="white",
            font=self.fuente,
            relief="flat",
            padx=10
        )
        self.boton_agregar.pack(side="left", padx=3)

        # Botón eliminar
        self.boton_eliminar = tk.Button(
            self.frame_botones,
            text="Eliminar",
            command=self.eliminar_tarea,
            bg="#e74c3c",
            fg="white",
            font=self.fuente,
            relief="flat",
            padx=10
        )
        self.boton_eliminar.pack(side="left", padx=3)

        # Botón completar
        self.boton_completar = tk.Button(
            self.frame_botones,
            text="✔",
            command=self.marcar_completada,
            bg="#3498db",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            padx=10
        )
        self.boton_completar.pack(side="left", padx=3)

        # ===========================================================
        # BUSCADOR
        # ===========================================================
        self.frame_busqueda = tk.Frame(self.contenedor_principal, bg="#f4f6f8")
        self.frame_busqueda.pack(fill="x", pady=(5, 10))

        self.entrada_busqueda = tk.Entry(
            self.frame_busqueda,
            font=self.fuente,
            relief="flat"
        )
        self.entrada_busqueda.pack(fill="x", ipady=5)
        self.entrada_busqueda.insert(0, "Buscar tareas...")

        self.entrada_busqueda.bind("<KeyRelease>", self.filtrar_tareas)
        self.entrada_busqueda.bind("<FocusIn>", self._limpiar_placeholder)

        # ===========================================================
        # LISTA DE TAREAS
        # ===========================================================
        self.frame_lista = tk.Frame(self.contenedor_principal, bg="#f4f6f8")
        self.frame_lista.pack(fill="both", expand=True)

        self.scrollbar_tareas = tk.Scrollbar(self.frame_lista)
        self.scrollbar_tareas.pack(side="right", fill="y")

        self.lista_tareas = tk.Listbox(
            self.frame_lista,
            font=self.fuente,
            selectbackground="#d6eaf8",
            activestyle="none",
            yscrollcommand=self.scrollbar_tareas.set,
            relief="flat",
            bd=0
        )
        self.lista_tareas.pack(side="left", fill="both", expand=True)

        self.scrollbar_tareas.config(command=self.lista_tareas.yview)

    # ---------------------------------------------------------------
    # PLACEHOLDER BUSCADOR
    # ---------------------------------------------------------------
    def _limpiar_placeholder(self, event):
        if self.entrada_busqueda.get() == "Buscar tareas...":
            self.entrada_busqueda.delete(0, tk.END)

    # ---------------------------------------------------------------
    # AGREGAR
    # ---------------------------------------------------------------
    def agregar_tarea(self):
        tarea = self.entrada_tarea.get().strip()

        if not tarea:
            return

        self.tareas.append(tarea)
        self.limpiar_entrada()
        self.actualizar_lista()
        self.guardar_tareas()

    # ---------------------------------------------------------------
    # ELIMINAR
    # ---------------------------------------------------------------
    def eliminar_tarea(self):
        seleccion = self.lista_tareas.curselection()

        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una tarea.")
            return

        tarea = self.lista_tareas.get(seleccion[0])

        if tarea in self.tareas:
            self.tareas.remove(tarea)

        self.actualizar_lista()
        self.guardar_tareas()

    # ---------------------------------------------------------------
    # COMPLETAR
    # ---------------------------------------------------------------
    def marcar_completada(self):
        seleccion = self.lista_tareas.curselection()

        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una tarea.")
            return

        index = seleccion[0]
        tarea = self.lista_tareas.get(index)

        if not tarea.startswith("✔ "):
            nueva = "✔ " + tarea
            real_index = self.tareas.index(tarea)
            self.tareas[real_index] = nueva

        self.actualizar_lista()
        self.guardar_tareas()

    # ---------------------------------------------------------------
    # FILTRO
    # ---------------------------------------------------------------
    def filtrar_tareas(self, event=None):
        texto = self.entrada_busqueda.get().lower().strip()

        self.lista_tareas.delete(0, tk.END)

        for tarea in self.tareas:
            if texto in tarea.lower():
                self.lista_tareas.insert(tk.END, tarea)

    # ---------------------------------------------------------------
    # ACTUALIZAR LISTA + CONTADOR
    # ---------------------------------------------------------------
    def actualizar_lista(self):
        self.lista_tareas.delete(0, tk.END)

        for tarea in self.tareas:
            self.lista_tareas.insert(tk.END, tarea)

        self.actualizar_contador()

    # ---------------------------------------------------------------
    # CONTADOR
    # ---------------------------------------------------------------
    def actualizar_contador(self):
        total = len(self.tareas)
        self.contador_label.config(text=f"Total: {total}")

    # ---------------------------------------------------------------
    # GUARDAR
    # ---------------------------------------------------------------
    def guardar_tareas(self):
        try:
            with open(self.ARCHIVO_DATOS, "w", encoding="utf-8") as f:
                json.dump(self.tareas, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar:\n{e}")

    # ---------------------------------------------------------------
    # CARGAR
    # ---------------------------------------------------------------
    def cargar_tareas(self):
        if not os.path.exists(self.ARCHIVO_DATOS):
            self.actualizar_contador()
            return

        try:
            with open(self.ARCHIVO_DATOS, "r", encoding="utf-8") as f:
                self.tareas = json.load(f)

            self.actualizar_lista()

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar:\n{e}")

    # ---------------------------------------------------------------
    # UTILIDAD
    # ---------------------------------------------------------------
    def limpiar_entrada(self):
        self.entrada_tarea.delete(0, tk.END)
        self.entrada_tarea.focus_set()

    # ---------------------------------------------------------------
    # EJECUCIÓN
    # ---------------------------------------------------------------
    def ejecutar(self):
        self.ventana.mainloop()


if __name__ == "__main__":
    app = GestorDeTareasApp()
    app.ejecutar()