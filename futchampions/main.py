import flet as ft
import sqlite3
import random
from datetime import datetime

# -------------------------
#   FUNCIONES COMPARTIDAS DE BD
# -------------------------
def init_db():
    conn = sqlite3.connect("torneo_app.db")
    c = conn.cursor()
    
    # Tabla de equipos
    c.execute('''CREATE TABLE IF NOT EXISTS equipos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE,
                    categoria TEXT NOT NULL,
                    numero_jugadores INTEGER NOT NULL)''')
    
    # Tabla de torneos
    c.execute('''CREATE TABLE IF NOT EXISTS torneos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    tipo TEXT NOT NULL)''')
    
    # Tabla de relación torneo-equipos
    c.execute('''CREATE TABLE IF NOT EXISTS torneo_equipos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    torneo_id INTEGER,
                    equipo_id INTEGER,
                    UNIQUE (torneo_id, equipo_id))''')
    
    # Tabla de partidos
    c.execute('''CREATE TABLE IF NOT EXISTS partidos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    torneo_id INTEGER NOT NULL,
                    ronda TEXT NOT NULL,
                    equipo_local_id INTEGER NOT NULL,
                    equipo_visitante_id INTEGER NOT NULL,
                    goles_local INTEGER DEFAULT 0,
                    goles_visitante INTEGER DEFAULT 0,
                    jugado BOOLEAN DEFAULT FALSE)''')
    
    conn.commit()
    conn.close()

# -------------------------
#   VISTA DE CREAR TORNEO
# -------------------------
def crear_torneo_view(page, volver_menu):
    def obtener_equipos():
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute("SELECT id, nombre FROM equipos")
            data = c.fetchall()
            conn.close()
            return data
        except:
            return []

    def guardar_torneo(nombre):
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute("INSERT INTO torneos (nombre, tipo) VALUES (?, ?)", (nombre, "Eliminación Directa"))
            torneo_id = c.lastrowid
            conn.commit()
            conn.close()
            return torneo_id
        except:
            return None

    def asociar_equipo_torneo(torneo_id, equipo_id):
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute("INSERT INTO torneo_equipos (torneo_id, equipo_id) VALUES (?, ?)", (torneo_id, equipo_id))
            conn.commit()
            conn.close()
            return True
        except:
            return False

    # Controles
    torneo_nombre = ft.TextField(
        label="Nombre del Torneo", 
        width=300,
        text_align=ft.TextAlign.LEFT
    )
    
    num_equipos = ft.TextField(
        label="Número de equipos", 
        width=300, 
        keyboard_type=ft.KeyboardType.NUMBER,
        text_align=ft.TextAlign.LEFT,
        value="4"
    )
    
    equipos_seleccionados = []
    lista_visual = ft.Column()

    # Dropdown de equipos
    lista_equipos_db = obtener_equipos()
    equipos_dropdown = ft.Dropdown(
        label="Seleccionar equipo",
        width=300,
        options=[ft.dropdown.Option(str(e[0]), e[1]) for e in lista_equipos_db],
    )

    def agregar_equipo(e):
        if not num_equipos.value or not num_equipos.value.isdigit():
            mostrar_mensaje("Ingresa número de equipos válido.")
            return

        max_equipos = int(num_equipos.value)
        if len(equipos_seleccionados) >= max_equipos:
            mostrar_mensaje("Ya alcanzaste el número máximo de equipos.")
            return

        if not equipos_dropdown.value:
            mostrar_mensaje("Selecciona un equipo.")
            return

        equipo_id = int(equipos_dropdown.value)
        if equipo_id in equipos_seleccionados:
            mostrar_mensaje("Ese equipo ya fue agregado.")
            return

        # Obtener nombre del equipo
        equipo_nombre = ""
        for opcion in equipos_dropdown.options:
            if opcion.key == equipos_dropdown.value:
                equipo_nombre = opcion.text
                break

        equipos_seleccionados.append(equipo_id)
        lista_visual.controls.append(
            ft.Text(f"• {equipo_nombre}", color="white")
        )
        page.update()

    def crear_torneo(e):
        if not torneo_nombre.value or not torneo_nombre.value.strip():
            mostrar_mensaje("Debes poner nombre al torneo.")
            return

        if not num_equipos.value or not num_equipos.value.isdigit():
            mostrar_mensaje("Número de equipos inválido.")
            return

        max_equipos = int(num_equipos.value)
        if len(equipos_seleccionados) != max_equipos:
            mostrar_mensaje(f"Agrega todos los equipos antes de crear. Faltan {max_equipos - len(equipos_seleccionados)} equipos.")
            return

        # Crear torneo
        torneo_id = guardar_torneo(torneo_nombre.value.strip())
        if not torneo_id:
            mostrar_mensaje("Error al crear el torneo.")
            return

        # Asociar equipos
        for eq_id in equipos_seleccionados:
            if not asociar_equipo_torneo(torneo_id, eq_id):
                mostrar_mensaje("Error al asociar equipos.")
                return

        mostrar_mensaje("Torneo creado correctamente 🎉")

        # Limpiar formulario
        torneo_nombre.value = ""
        num_equipos.value = "4"
        equipos_seleccionados.clear()
        lista_visual.controls.clear()
        equipos_dropdown.value = None
        page.update()

    def mostrar_mensaje(texto):
        page.snack_bar = ft.SnackBar(ft.Text(texto))
        page.snack_bar.open = True
        page.update()

    def recargar_equipos(e):
        lista_equipos_db = obtener_equipos()
        equipos_dropdown.options = [ft.dropdown.Option(str(e[0]), e[1]) for e in lista_equipos_db]
        mostrar_mensaje("Lista de equipos actualizada")
        page.update()

    return ft.Container(
        width=page.window_width,
        height=page.window_height,
        bgcolor="green",
        content=ft.Column(
            [
                ft.Container(height=20),
                ft.Text("🏆 Crear Torneo", 
                       size=28, 
                       weight=ft.FontWeight.BOLD, 
                       color="white",
                       text_align=ft.TextAlign.CENTER),
                ft.Container(height=30),
                
                torneo_nombre,
                num_equipos,
                equipos_dropdown,
                
                ft.Row([
                    ft.ElevatedButton("➕ Agregar Equipo", on_click=agregar_equipo, width=145),
                    ft.ElevatedButton("🔄 Recargar", on_click=recargar_equipos, width=145),
                ], alignment=ft.MainAxisAlignment.CENTER),
                
                ft.Container(height=20),
                ft.Text("Equipos seleccionados:", size=18, color="white", text_align=ft.TextAlign.CENTER),
                lista_visual,
                
                ft.Container(height=20),
                ft.ElevatedButton("✅ Crear Torneo", on_click=crear_torneo, width=300),
                ft.Container(height=10),
                ft.ElevatedButton("🔙 Volver al Menú", on_click=volver_menu, width=300),
                
                ft.Container(expand=True)
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10
        ),
        alignment=ft.alignment.center
    )

# -------------------------
#   VISTA DE SEGUIR TORNEO
# -------------------------
def seguir_torneo_view(page, volver_menu):
    def obtener_torneos():
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute("SELECT id, nombre FROM torneos")
            torneos = c.fetchall()
            conn.close()
            return torneos
        except:
            return []

    def obtener_equipos_torneo(torneo_id):
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute('''SELECT e.id, e.nombre FROM equipos e 
                         JOIN torneo_equipos te ON e.id = te.equipo_id 
                         WHERE te.torneo_id = ?''', (torneo_id,))
            equipos = c.fetchall()
            conn.close()
            return equipos
        except:
            return []

    def obtener_partidos(torneo_id):
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute('''SELECT p.id, p.ronda, e1.nombre, e2.nombre, 
                                p.goles_local, p.goles_visitante, p.jugado
                         FROM partidos p
                         JOIN equipos e1 ON p.equipo_local_id = e1.id
                         JOIN equipos e2 ON p.equipo_visitante_id = e2.id
                         WHERE p.torneo_id = ?''', (torneo_id,))
            partidos = c.fetchall()
            conn.close()
            return partidos
        except:
            return []

    def crear_partidos_iniciales(torneo_id):
        equipos = obtener_equipos_torneo(torneo_id)
        if not equipos:
            return False
            
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            random.shuffle(equipos)
            
            num_equipos = len(equipos)
            if num_equipos == 2:
                ronda = "Final"
            elif num_equipos == 4:
                ronda = "Semifinales"
            else:
                ronda = "Cuartos de Final"
            
            for i in range(0, num_equipos, 2):
                if i + 1 < num_equipos:
                    c.execute('''INSERT INTO partidos (torneo_id, ronda, equipo_local_id, equipo_visitante_id) 
                                 VALUES (?, ?, ?, ?)''', 
                             (torneo_id, ronda, equipos[i][0], equipos[i + 1][0]))
            
            conn.commit()
            conn.close()
            return True
        except:
            return False

    def guardar_resultado(partido_id, goles_local, goles_visitante):
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute('''UPDATE partidos SET goles_local=?, goles_visitante=?, jugado=TRUE 
                         WHERE id=?''', (goles_local, goles_visitante, partido_id))
            conn.commit()
            conn.close()
            return True
        except:
            return False

    def generar_siguiente_ronda(torneo_id, ronda_actual):
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            
            # Obtener ganadores
            c.execute('''SELECT 
                            CASE WHEN goles_local > goles_visitante THEN equipo_local_id 
                                 ELSE equipo_visitante_id END as ganador_id
                         FROM partidos 
                         WHERE torneo_id=? AND ronda=? AND jugado=TRUE''', (torneo_id, ronda_actual))
            ganadores = [row[0] for row in c.fetchall()]
            
            # Determinar siguiente ronda
            if ronda_actual == "Cuartos de Final":
                nueva_ronda = "Semifinales"
            elif ronda_actual == "Semifinales":
                nueva_ronda = "Final"
            else:
                return False
            
            # Crear nuevos partidos
            for i in range(0, len(ganadores), 2):
                if i + 1 < len(ganadores):
                    c.execute('''INSERT INTO partidos (torneo_id, ronda, equipo_local_id, equipo_visitante_id) 
                                 VALUES (?, ?, ?, ?)''', 
                             (torneo_id, nueva_ronda, ganadores[i], ganadores[i + 1]))
            
            conn.commit()
            conn.close()
            return True
        except:
            return False

    # Controles
    torneo_dropdown = ft.Dropdown(label="Seleccionar Torneo", width=300)
    contenedor_brackets = ft.Column(scroll=ft.ScrollMode.AUTO)
    btn_generar_partidos = ft.ElevatedButton("🎯 Generar Partidos", width=300, visible=False)
    mensaje_estado = ft.Text("", color="white")

    # Cargar torneos
    torneos = obtener_torneos()
    torneo_dropdown.options = [ft.dropdown.Option(str(id), text=nombre) for id, nombre in torneos]

    def cargar_torneo(e):
        if not torneo_dropdown.value:
            return
        
        torneo_id = int(torneo_dropdown.value)
        partidos = obtener_partidos(torneo_id)
        
        if not partidos:
            btn_generar_partidos.visible = True
            btn_generar_partidos.data = torneo_id
            mensaje_estado.value = "Este torneo no tiene partidos"
        else:
            btn_generar_partidos.visible = False
            mostrar_brackets(partidos, torneo_id)
        
        page.update()

    def generar_partidos_click(e):
        torneo_id = e.control.data
        if crear_partidos_iniciales(torneo_id):
            partidos = obtener_partidos(torneo_id)
            btn_generar_partidos.visible = False
            mostrar_brackets(partidos, torneo_id)
            mensaje_estado.value = "Partidos generados!"
        else:
            mensaje_estado.value = "Error al generar partidos"
        page.update()

    def mostrar_brackets(partidos, torneo_id):
        contenedor_brackets.controls.clear()
        
        if not partidos:
            contenedor_brackets.controls.append(ft.Text("No hay partidos", color="white"))
            return

        # Agrupar por ronda
        rondas = {}
        for partido in partidos:
            ronda = partido[1]
            if ronda not in rondas:
                rondas[ronda] = []
            rondas[ronda].append(partido)

        # Mostrar rondas
        for ronda in ["Cuartos de Final", "Semifinales", "Final"]:
            if ronda in rondas:
                contenedor_brackets.controls.append(
                    ft.Text(f"🎯 {ronda}", size=20, weight=ft.FontWeight.BOLD, color="white")
                )

                for partido in rondas[ronda]:
                    id_partido, ronda, local, visitante, gl, gv, jugado = partido
                    
                    if jugado:
                        ganador = local if gl > gv else visitante
                        contenedor_brackets.controls.append(
                            ft.Container(
                                content=ft.Column([
                                    ft.Text(f"✅ {local} vs {visitante}", size=14, color="white"),
                                    ft.Text(f"Resultado: {gl} - {gv}", size=12, weight=ft.FontWeight.BOLD, color="white"),
                                    ft.Text(f"Ganador: {ganador}", size=12, color="lightgreen")
                                ]),
                                padding=10,
                                border=ft.border.all(1, "white"),
                                border_radius=5,
                                margin=2,
                                width=350
                            )
                        )
                    else:
                        contenedor_brackets.controls.append(
                            ft.Container(
                                content=ft.Column([
                                    ft.Text(f"⏳ {local} vs {visitante}", size=14, weight=ft.FontWeight.BOLD, color="white"),
                                    ft.Row([
                                        ft.ElevatedButton(
                                            f"Gana {local}",
                                            on_click=lambda e, pid=id_partido: elegir_ganador(pid, 1, 0, torneo_id),
                                            width=140
                                        ),
                                        ft.ElevatedButton(
                                            f"Gana {visitante}",
                                            on_click=lambda e, pid=id_partido: elegir_ganador(pid, 0, 1, torneo_id),
                                            width=140
                                        )
                                    ])
                                ]),
                                padding=10,
                                border=ft.border.all(1, "white"),
                                border_radius=5,
                                margin=2,
                                width=350
                            )
                        )

                # Verificar si se puede generar siguiente ronda
                if ronda != "Final":
                    partidos_ronda = [p for p in partidos if p[1] == ronda]
                    todos_jugados = all(p[6] for p in partidos_ronda)
                    
                    if todos_jugados:
                        siguiente_ronda_index = ["Cuartos de Final", "Semifinales", "Final"].index(ronda) + 1
                        siguiente_ronda = ["Cuartos de Final", "Semifinales", "Final"][siguiente_ronda_index]
                        partidos_siguiente = [p for p in partidos if p[1] == siguiente_ronda]
                        
                        if not partidos_siguiente:
                            contenedor_brackets.controls.append(
                                ft.ElevatedButton(
                                    f"🔄 Generar {siguiente_ronda}",
                                    on_click=lambda e, tid=torneo_id, ra=ronda: generar_siguiente_ronda_click(tid, ra),
                                    width=300
                                )
                            )

        # Mostrar campeón si hay final jugada
        final = next((p for p in partidos if p[1] == "Final" and p[6]), None)
        if final:
            id_partido, ronda, local, visitante, gl, gv, jugado = final
            campeon = local if gl > gv else visitante
            contenedor_brackets.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Text("🏆 CAMPEÓN", size=24, weight=ft.FontWeight.BOLD, color="gold"),
                        ft.Text(campeon, size=20, weight=ft.FontWeight.BOLD, color="lightgreen")
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=20,
                    border=ft.border.all(3, "gold"),
                    border_radius=10,
                    margin=10,
                    width=350
                )
            )

    def elegir_ganador(partido_id, goles_local, goles_visitante, torneo_id):
        if guardar_resultado(partido_id, goles_local, goles_visitante):
            partidos = obtener_partidos(torneo_id)
            mostrar_brackets(partidos, torneo_id)
            page.update()

    def generar_siguiente_ronda_click(torneo_id, ronda_actual):
        if generar_siguiente_ronda(torneo_id, ronda_actual):
            partidos = obtener_partidos(torneo_id)
            mostrar_brackets(partidos, torneo_id)
            page.update()

    # Configurar eventos
    def on_torneo_change(e):
        cargar_torneo(e)
    
    torneo_dropdown.on_change = on_torneo_change
    btn_generar_partidos.on_click = generar_partidos_click

    return ft.Container(
        width=page.window_width,
        height=page.window_height,
        bgcolor="green",
        content=ft.Column(
            [
                ft.Container(height=20),
                ft.Text("⚽ Seguir Torneo", size=28, weight=ft.FontWeight.BOLD, color="white", text_align=ft.TextAlign.CENTER),
                ft.Container(height=20),
                
                torneo_dropdown,
                btn_generar_partidos,
                mensaje_estado,
                contenedor_brackets,
                
                ft.Container(height=20),
                ft.ElevatedButton("🔙 Volver al Menú", on_click=volver_menu, width=300),
                
                ft.Container(expand=True)
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10
        ),
        alignment=ft.alignment.center
    )

# -------------------------
#   VISTA DE MARCADOR
# -------------------------
def marcador_view(page, volver_menu):
    def obtener_torneos():
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute("SELECT id, nombre FROM torneos")
            torneos = c.fetchall()
            conn.close()
            return torneos
        except:
            return []

    def obtener_partidos_pendientes(torneo_id):
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute('''SELECT p.id, e1.nombre, e2.nombre, p.ronda
                         FROM partidos p
                         JOIN equipos e1 ON p.equipo_local_id = e1.id
                         JOIN equipos e2 ON p.equipo_visitante_id = e2.id
                         WHERE p.torneo_id = ? AND p.jugado = FALSE''', (torneo_id,))
            partidos = c.fetchall()
            conn.close()
            return partidos
        except:
            return []

    def guardar_resultado(partido_id, goles_local, goles_visitante):
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute('''UPDATE partidos SET goles_local=?, goles_visitante=?, jugado=TRUE 
                         WHERE id=?''', (goles_local, goles_visitante, partido_id))
            conn.commit()
            conn.close()
            return True
        except:
            return False

    # Controles
    torneo_dropdown = ft.Dropdown(label="Seleccionar Torneo", width=300)
    partido_dropdown = ft.Dropdown(label="Seleccionar Partido", width=300)
    goles_local = ft.TextField(label="Goles Local", width=140, value="0", keyboard_type=ft.KeyboardType.NUMBER)
    goles_visitante = ft.TextField(label="Goles Visitante", width=140, value="0", keyboard_type=ft.KeyboardType.NUMBER)
    mensaje = ft.Text("", color="white")

    # Cargar torneos
    torneos = obtener_torneos()
    torneo_dropdown.options = [ft.dropdown.Option(str(id), text=nombre) for id, nombre in torneos]

    def cargar_partidos(e):
        if not torneo_dropdown.value:
            return
        
        torneo_id = int(torneo_dropdown.value)
        partidos = obtener_partidos_pendientes(torneo_id)
        partido_dropdown.options = [
            ft.dropdown.Option(str(p[0]), f"{p[3]}: {p[1]} vs {p[2]}") for p in partidos
        ]
        page.update()

    def guardar_marcador(e):
        if not partido_dropdown.value:
            mensaje.value = "Selecciona un partido"
            page.update()
            return
        
        try:
            partido_id = int(partido_dropdown.value)
            gl = int(goles_local.value)
            gv = int(goles_visitante.value)
            
            if guardar_resultado(partido_id, gl, gv):
                mensaje.value = "✅ Marcador guardado!"
                goles_local.value = "0"
                goles_visitante.value = "0"
                # Recargar partidos
                cargar_partidos(e)
            else:
                mensaje.value = "❌ Error al guardar"
        except:
            mensaje.value = "❌ Error en los datos"
        
        page.update()

    return ft.Container(
        width=page.window_width,
        height=page.window_height,
        bgcolor="green",
        content=ft.Column(
            [
                ft.Container(height=20),
                ft.Text("📊 Marcador", size=28, weight=ft.FontWeight.BOLD, color="white", text_align=ft.TextAlign.CENTER),
                ft.Container(height=30),
                
                torneo_dropdown,
                ft.ElevatedButton("Cargar Partidos", on_click=cargar_partidos, width=300),
                ft.Container(height=20),
                
                partido_dropdown,
                ft.Container(height=20),
                
                ft.Row([goles_local, ft.Text(" - ", size=20, color="white"), goles_visitante], alignment=ft.MainAxisAlignment.CENTER),
                ft.Container(height=20),
                
                ft.ElevatedButton("💾 Guardar Marcador", on_click=guardar_marcador, width=300),
                mensaje,
                ft.Container(height=20),
                
                ft.ElevatedButton("🔙 Volver al Menú", on_click=volver_menu, width=300),
                
                ft.Container(expand=True)
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10
        ),
        alignment=ft.alignment.center
    )

# -------------------------
#   VISTA DE HISTORIAL
# -------------------------
def historial_view(page, volver_menu):
    def obtener_torneos():
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute("SELECT id, nombre FROM torneos")
            torneos = c.fetchall()
            conn.close()
            return torneos
        except:
            return []

    def obtener_partidos_torneo(torneo_id):
        try:
            conn = sqlite3.connect("torneo_app.db")
            c = conn.cursor()
            c.execute('''SELECT p.ronda, e1.nombre, e2.nombre, p.goles_local, p.goles_visitante, p.jugado
                         FROM partidos p
                         JOIN equipos e1 ON p.equipo_local_id = e1.id
                         JOIN equipos e2 ON p.equipo_visitante_id = e2.id
                         WHERE p.torneo_id = ?''', (torneo_id,))
            partidos = c.fetchall()
            conn.close()
            return partidos
        except:
            return []

    # Controles
    torneo_dropdown = ft.Dropdown(label="Seleccionar Torneo", width=300)
    contenedor_historial = ft.Column(scroll=ft.ScrollMode.AUTO)

    # Cargar torneos
    torneos = obtener_torneos()
    torneo_dropdown.options = [ft.dropdown.Option(str(id), text=nombre) for id, nombre in torneos]

    def mostrar_historial(e):
        if not torneo_dropdown.value:
            return
        
        torneo_id = int(torneo_dropdown.value)
        partidos = obtener_partidos_torneo(torneo_id)
        
        contenedor_historial.controls.clear()
        
        if partidos:
            # Agrupar por ronda
            rondas = {}
            for partido in partidos:
                ronda = partido[0]
                if ronda not in rondas:
                    rondas[ronda] = []
                rondas[ronda].append(partido)
            
            for ronda in ["Cuartos de Final", "Semifinales", "Final"]:
                if ronda in rondas:
                    contenedor_historial.controls.append(
                        ft.Text(f"🎯 {ronda}", size=18, weight=ft.FontWeight.BOLD, color="white")
                    )
                    
                    for partido in rondas[ronda]:
                        ronda, local, visitante, gl, gv, jugado = partido
                        if jugado:
                            contenedor_historial.controls.append(
                                ft.Text(f"✅ {local} {gl}-{gv} {visitante}", color="lightgreen", size=14)
                            )
                        else:
                            contenedor_historial.controls.append(
                                ft.Text(f"⏳ {local} vs {visitante} (Pendiente)", color="orange", size=14)
                            )
        else:
            contenedor_historial.controls.append(
                ft.Text("No hay partidos en este torneo", color="white")
            )
        
        page.update()

    return ft.Container(
        width=page.window_width,
        height=page.window_height,
        bgcolor="green",
        content=ft.Column(
            [
                ft.Container(height=20),
                ft.Text("📜 Historial", size=28, weight=ft.FontWeight.BOLD, color="white", text_align=ft.TextAlign.CENTER),
                ft.Container(height=30),
                
                torneo_dropdown,
                ft.ElevatedButton("📖 Mostrar Historial", on_click=mostrar_historial, width=300),
                ft.Container(height=20),
                
                contenedor_historial,
                ft.Container(height=20),
                
                ft.ElevatedButton("🔙 Volver al Menú", on_click=volver_menu, width=300),
                
                ft.Container(expand=True)
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10
        ),
        alignment=ft.alignment.center
    )

# -------------------------
#   APLICACIÓN PRINCIPAL
# -------------------------
def main(page: ft.Page):
    # Inicializar base de datos
    init_db()
    
    # Configuración de la página
    page.title = "FutChampions"
    page.window_width = 400
    page.window_height = 600
    page.padding = 0
    page.spacing = 0

    def volver_menu(e=None):
        page.clean()
        page.add(fondo)

    def abrir_crear_torneo(e):
        page.clean()
        page.add(crear_torneo_view(page, volver_menu))

    def abrir_seguir_torneo(e):
        page.clean()
        page.add(seguir_torneo_view(page, volver_menu))

    def abrir_marcador(e):
        page.clean()
        page.add(marcador_view(page, volver_menu))

    def abrir_historial(e):
        page.clean()
        page.add(historial_view(page, volver_menu))

    # Botones del menú principal
    boton_crear = ft.ElevatedButton("🏆 Crear Torneo", width=300, on_click=abrir_crear_torneo)
    boton_seguir = ft.ElevatedButton("⚽ Seguir Torneo", width=300, on_click=abrir_seguir_torneo)
    boton_marcador = ft.ElevatedButton("📊 Marcador", width=300, on_click=abrir_marcador)
    boton_historial = ft.ElevatedButton("📜 Historial", width=300, on_click=abrir_historial)

    # Contenedor principal
    fondo = ft.Container(
        width=page.window_width,
        height=page.window_height,
        bgcolor="green",
        content=ft.Column(
            [
                ft.Container(expand=True),
                ft.Text("🔥🐐 FutChampions 🐐🔥", 
                       size=30, 
                       weight=ft.FontWeight.BOLD, 
                       color="white", 
                       text_align=ft.TextAlign.CENTER),
                ft.Container(height=40),
                boton_crear,
                ft.Container(height=15),
                boton_seguir,
                ft.Container(height=15),
                boton_marcador,
                ft.Container(height=15),
                boton_historial,
                ft.Container(expand=True)
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=0
        ),
        alignment=ft.alignment.center
    )

    page.add(fondo)

if __name__ == "__main__":
    ft.app(target=main)