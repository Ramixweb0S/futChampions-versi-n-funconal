import flet as ft
import sqlite3
import random

# -------------------------
#   BASE DE DATOS - NUEVA VERSIÓN
# -------------------------
def init_db():
    conn = sqlite3.connect("torneo_app.db")
    c = conn.cursor()

    # Tabla de torneos
    c.execute('''CREATE TABLE IF NOT EXISTS torneos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    tipo TEXT NOT NULL)''')

    # Tabla de equipos (ya existe de la app anterior, pero verificamos estructura)
    c.execute('''CREATE TABLE IF NOT EXISTS equipos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    numero_jugadores INTEGER NOT NULL)''')

    # Tabla de relación torneo-equipos
    c.execute('''CREATE TABLE IF NOT EXISTS torneo_equipos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    torneo_id INTEGER,
                    equipo_id INTEGER,
                    UNIQUE (torneo_id, equipo_id)
                )''')

    conn.commit()
    conn.close()


def obtener_equipos():
    conn = sqlite3.connect("torneo_app.db")
    c = conn.cursor()
    c.execute("SELECT id, nombre FROM equipos")
    data = c.fetchall()
    conn.close()
    print(f"📋 Equipos obtenidos de la BD: {data}")  # Debug
    return data


def guardar_torneo(nombre):
    conn = sqlite3.connect("torneo_app.db")
    c = conn.cursor()
    c.execute("INSERT INTO torneos (nombre, tipo) VALUES (?, ?)", (nombre, "Eliminación Directa"))
    torneo_id = c.lastrowid
    conn.commit()
    conn.close()
    print(f"✅ Torneo guardado: {nombre} (ID: {torneo_id})")  # Debug
    return torneo_id


def asociar_equipo_torneo(torneo_id, equipo_id):
    conn = sqlite3.connect("torneo_app.db")
    c = conn.cursor()
    try:
        c.execute("INSERT INTO torneo_equipos (torneo_id, equipo_id) VALUES (?, ?)",
                  (torneo_id, equipo_id))
        conn.commit()
        print(f"✅ Equipo {equipo_id} asociado al torneo {torneo_id}")  # Debug
    except sqlite3.IntegrityError:
        print(f"⚠️ Equipo {equipo_id} ya estaba en el torneo {torneo_id}")
        pass
    conn.close()


def verificar_estado_bd():
    """Función para verificar el estado de la base de datos"""
    conn = sqlite3.connect("torneo_app.db")
    c = conn.cursor()
    
    print(f"\n=== ESTADO DE TORNEO_APP.DB ===")
    
    # Verificar equipos
    c.execute("SELECT COUNT(*), GROUP_CONCAT(nombre) FROM equipos")
    equipos_data = c.fetchone()
    print(f"👥 Equipos: {equipos_data[0]} - {equipos_data[1]}")
    
    # Verificar torneos
    c.execute("SELECT COUNT(*), GROUP_CONCAT(nombre) FROM torneos")
    torneos_data = c.fetchone()
    print(f"🏆 Torneos: {torneos_data[0]} - {torneos_data[1]}")
    
    # Verificar relaciones
    c.execute("SELECT COUNT(*) FROM torneo_equipos")
    relaciones = c.fetchone()[0]
    print(f"🔗 Relaciones torneo-equipos: {relaciones}")
    
    conn.close()
    print("=================================\n")


# -------------------------
#   INTERFAZ
# -------------------------
def crear_torneo_app(page: ft.Page):
    init_db()
    verificar_estado_bd()  # Verificar estado al iniciar

    page.title = "Crear Torneo - torneo_app.db"
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 20

    # Campos
    torneo_nombre = ft.TextField(label="Nombre del Torneo", width=350)
    num_equipos = ft.TextField(label="Número de equipos (2, 4, 8, 16...)", width=350, keyboard_type=ft.KeyboardType.NUMBER)

    # Lista de equipos agregados
    equipos_seleccionados = []
    lista_visual = ft.Column()

    # Dropdown de equipos
    lista_equipos = obtener_equipos()
    equipos_dropdown = ft.Dropdown(
        label="Seleccionar equipo",
        width=350,
        options=[ft.dropdown.Option(str(e[0]), e[1]) for e in lista_equipos]
    )

    # -------------------------
    #   AGREGAR EQUIPO
    # -------------------------
    def agregar_equipo(e):
        if not num_equipos.value or not num_equipos.value.isdigit():
            page.snack_bar = ft.SnackBar(ft.Text("Ingresa número de equipos válido."))
            page.snack_bar.open = True
            page.update()
            return

        max_equipos = int(num_equipos.value)

        if len(equipos_seleccionados) >= max_equipos:
            page.snack_bar = ft.SnackBar(ft.Text("Ya alcanzaste el número máximo de equipos."))
            page.snack_bar.open = True
            page.update()
            return

        if not equipos_dropdown.value:
            page.snack_bar = ft.SnackBar(ft.Text("Selecciona un equipo."))
            page.snack_bar.open = True
            page.update()
            return

        equipo_id = int(equipos_dropdown.value)

        # Evitar duplicados
        if equipo_id in equipos_seleccionados:
            page.snack_bar = ft.SnackBar(ft.Text("Ese equipo ya fue agregado."))
            page.snack_bar.open = True
            page.update()
            return

        # Obtener nombre real
        opcion = next((o for o in equipos_dropdown.options if o.key == equipos_dropdown.value), None)
        nombre_equipo = opcion.text if opcion else "Equipo"

        equipos_seleccionados.append(equipo_id)
        lista_visual.controls.append(ft.Text(f"• {nombre_equipo}"))

        page.update()

    btn_agregar = ft.ElevatedButton("Agregar Equipo", on_click=agregar_equipo, width=350)

    # -------------------------
    #   GUARDAR TORNEO
    # -------------------------
    def crear_torneo(e):
        if not torneo_nombre.value or not torneo_nombre.value.strip():
            page.snack_bar = ft.SnackBar(ft.Text("Debes poner nombre al torneo."))
            page.snack_bar.open = True
            page.update()
            return

        if not num_equipos.value or not num_equipos.value.isdigit():
            page.snack_bar = ft.SnackBar(ft.Text("Número de equipos inválido."))
            page.snack_bar.open = True
            page.update()
            return

        max_equipos = int(num_equipos.value)

        if len(equipos_seleccionados) != max_equipos:
            page.snack_bar = ft.SnackBar(ft.Text(f"Agrega todos los equipos antes de crear. Faltan {max_equipos - len(equipos_seleccionados)} equipos."))
            page.snack_bar.open = True
            page.update()
            return

        # Crear torneo
        torneo_id = guardar_torneo(torneo_nombre.value.strip())

        # Asociar equipos
        for eq in equipos_seleccionados:
            asociar_equipo_torneo(torneo_id, eq)

        page.snack_bar = ft.SnackBar(ft.Text("Torneo creado correctamente 🎉"))
        page.snack_bar.open = True
        page.update()

        # Verificar estado después de crear
        verificar_estado_bd()

        # Limpiar
        torneo_nombre.value = ""
        num_equipos.value = ""
        equipos_seleccionados.clear()
        lista_visual.controls.clear()
        page.update()

    def recargar_equipos(e):
        """Recargar la lista de equipos desde la base de datos"""
        lista_equipos_nueva = obtener_equipos()
        equipos_dropdown.options = [ft.dropdown.Option(str(e[0]), e[1]) for e in lista_equipos_nueva]
        page.snack_bar = ft.SnackBar(ft.Text("Lista de equipos actualizada"))
        page.snack_bar.open = True
        page.update()

    btn_guardar = ft.ElevatedButton("Crear Torneo", on_click=crear_torneo, width=350)
    btn_recargar = ft.ElevatedButton("Actualizar Lista de Equipos", on_click=recargar_equipos, width=350)

    page.add(
        ft.Column(
            [
                ft.Text("Crear Torneo", size=30, weight=ft.FontWeight.BOLD),
                ft.Text("Base de datos: torneo_app.db", size=12),
                torneo_nombre,
                num_equipos,
                equipos_dropdown,
                btn_agregar,
                btn_recargar,
                ft.Text("Equipos seleccionados:", size=18),
                lista_visual,
                btn_guardar
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=15
        )
    )

# Ejecutar app
if __name__ == "__main__":
    print("🚀 Iniciando aplicación de crear torneos...")
    ft.app(target=crear_torneo_app)