import flet as ft
import sqlite3
import random

def seguir_torneo_view(page, go_back):
    def obtener_torneos():
        conn = sqlite3.connect("torneo_app.db")
        c = conn.cursor()
        c.execute("SELECT id, nombre FROM torneos")
        torneos = c.fetchall()
        conn.close()
        return torneos

    def obtener_equipos_torneo(torneo_id):
        conn = sqlite3.connect("torneo_app.db")
        c = conn.cursor()
        c.execute('''SELECT e.id, e.nombre FROM equipos e 
                     JOIN torneo_equipos te ON e.id = te.equipo_id 
                     WHERE te.torneo_id = ?''', (torneo_id,))
        equipos = c.fetchall()
        conn.close()
        return equipos

    def obtener_partidos(torneo_id):
        conn = sqlite3.connect("torneo_app.db")
        c = conn.cursor()
        c.execute('''SELECT p.id, p.ronda, e1.id, e1.nombre, e2.id, e2.nombre, 
                            p.goles_local, p.goles_visitante, p.jugado
                     FROM partidos p
                     JOIN equipos e1 ON p.equipo_local_id = e1.id
                     JOIN equipos e2 ON p.equipo_visitante_id = e2.id
                     WHERE p.torneo_id = ?
                     ORDER BY 
                         CASE p.ronda 
                             WHEN 'Cuartos de Final' THEN 1
                             WHEN 'Semifinales' THEN 2
                             WHEN 'Final' THEN 3
                         END, p.id''', (torneo_id,))
        partidos = c.fetchall()
        conn.close()
        return partidos

    def guardar_resultado(partido_id, goles_local, goles_visitante):
        conn = sqlite3.connect("torneo_app.db")
        c = conn.cursor()
        c.execute('''UPDATE partidos SET goles_local=?, goles_visitante=?, jugado=TRUE 
                     WHERE id=?''', (goles_local, goles_visitante, partido_id))
        conn.commit()
        conn.close()

    def generar_siguiente_ronda(torneo_id, ronda_actual):
        conn = sqlite3.connect("torneo_app.db")
        c = conn.cursor()
        
        # Obtener ganadores de la ronda actual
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
            return
        
        # Generar nuevos enfrentamientos
        for i in range(0, len(ganadores), 2):
            if i + 1 < len(ganadores):
                c.execute('''INSERT INTO partidos (torneo_id, ronda, equipo_local_id, equipo_visitante_id) 
                             VALUES (?, ?, ?, ?)''', 
                         (torneo_id, nueva_ronda, ganadores[i], ganadores[i + 1]))
        
        conn.commit()
        conn.close()

    def crear_partidos_iniciales(torneo_id):
        equipos = obtener_equipos_torneo(torneo_id)
        if not equipos:
            return False
            
        conn = sqlite3.connect("torneo_app.db")
        c = conn.cursor()
        
        random.shuffle(equipos)
        
        # Determinar ronda inicial
        num_equipos = len(equipos)
        if num_equipos == 2:
            ronda = "Final"
        elif num_equipos == 4:
            ronda = "Semifinales"
        else:
            ronda = "Cuartos de Final"
        
        # Crear partidos
        for i in range(0, num_equipos, 2):
            if i + 1 < num_equipos:
                c.execute('''INSERT INTO partidos (torneo_id, ronda, equipo_local_id, equipo_visitante_id) 
                             VALUES (?, ?, ?, ?)''', 
                         (torneo_id, ronda, equipos[i][0], equipos[i + 1][0]))
        
        conn.commit()
        conn.close()
        return True

    # Controles de la interfaz
    torneo_dropdown = ft.Dropdown(label="Seleccionar Torneo", width=400)
    contenedor_brackets = ft.Column()
    btn_generar_partidos = ft.ElevatedButton("🎯 Generar Partidos del Torneo", width=400, visible=False)
    mensaje_estado = ft.Text("")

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
            btn_generar_partidos.data = torneo_id  # Guardar ID del torneo
            mensaje_estado.value = "Este torneo no tiene partidos generados"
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
            mensaje_estado.value = "Partidos generados exitosamente"
        else:
            mensaje_estado.value = "Error: No hay equipos en el torneo"
        page.update()

    def mostrar_brackets(partidos, torneo_id):
        contenedor_brackets.controls.clear()
        
        if not partidos:
            contenedor_brackets.controls.append(ft.Text("No hay partidos"))
            return

        # Agrupar por ronda
        rondas = {}
        for partido in partidos:
            ronda = partido[1]
            if ronda not in rondas:
                rondas[ronda] = []
            rondas[ronda].append(partido)

        # Mostrar rondas en orden
        orden_rondas = ["Cuartos de Final", "Semifinales", "Final"]
        for ronda in orden_rondas:
            if ronda in rondas:
                # Título de la ronda
                contenedor_brackets.controls.append(
                    ft.Text(f"🎯 {ronda}", size=20, weight=ft.FontWeight.BOLD)
                )

                # Mostrar partidos de esta ronda
                for partido in rondas[ronda]:
                    id_partido, ronda, local_id, local_nombre, visitante_id, visitante_nombre, gl, gv, jugado = partido
                    
                    if jugado:
                        # Partido ya jugado - mostrar resultado
                        ganador = local_nombre if gl > gv else visitante_nombre
                        contenedor_brackets.controls.append(
                            ft.Container(
                                content=ft.Column([
                                    ft.Text(f"✅ {local_nombre} vs {visitante_nombre}", size=14),
                                    ft.Text(f"Resultado: {gl} - {gv}", size=12, weight=ft.FontWeight.BOLD),
                                    ft.Text(f"Ganador: {ganador}", size=12, color=ft.colors.GREEN)
                                ]),
                                padding=10,
                                border=ft.border.all(1, ft.colors.GREEN),
                                border_radius=5,
                                margin=2
                            )
                        )
                    else:
                        # Partido pendiente - botones para elegir ganador
                        contenedor_brackets.controls.append(
                            ft.Container(
                                content=ft.Column([
                                    ft.Text(f"⏳ {local_nombre} vs {visitante_nombre}", size=14, weight=ft.FontWeight.BOLD),
                                    ft.Row([
                                        ft.ElevatedButton(
                                            f"Gana {local_nombre}",
                                            on_click=lambda e, pid=id_partido: elegir_ganador(pid, 1, 0, torneo_id),
                                            width=150
                                        ),
                                        ft.ElevatedButton(
                                            f"Gana {visitante_nombre}",
                                            on_click=lambda e, pid=id_partido: elegir_ganador(pid, 0, 1, torneo_id),
                                            width=150
                                        )
                                    ])
                                ]),
                                padding=10,
                                border=ft.border.all(1, ft.colors.ORANGE),
                                border_radius=5,
                                margin=2
                            )
                        )

                # Verificar si se puede generar siguiente ronda
                if ronda != "Final":
                    partidos_ronda = [p for p in partidos if p[1] == ronda]
                    todos_jugados = all(p[8] for p in partidos_ronda)
                    
                    if todos_jugados:
                        # Verificar si ya existe la siguiente ronda
                        siguiente_ronda_index = orden_rondas.index(ronda) + 1
                        siguiente_ronda = orden_rondas[siguiente_ronda_index]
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
        final = next((p for p in partidos if p[1] == "Final" and p[8]), None)
        if final:
            id_partido, ronda, local_id, local_nombre, visitante_id, visitante_nombre, gl, gv, jugado = final
            campeon = local_nombre if gl > gv else visitante_nombre
            contenedor_brackets.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Text("🏆 CAMPEÓN DEL TORNEO", size=24, weight=ft.FontWeight.BOLD, color=ft.colors.GOLD),
                        ft.Text(campeon, size=20, weight=ft.FontWeight.BOLD, color=ft.colors.GREEN)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=20,
                    border=ft.border.all(3, ft.colors.GOLD),
                    border_radius=10,
                    margin=10
                )
            )

    def elegir_ganador(partido_id, goles_local, goles_visitante, torneo_id):
        guardar_resultado(partido_id, goles_local, goles_visitante)
        partidos = obtener_partidos(torneo_id)
        mostrar_brackets(partidos, torneo_id)
        page.update()

    def generar_siguiente_ronda_click(torneo_id, ronda_actual):
        generar_siguiente_ronda(torneo_id, ronda_actual)
        partidos = obtener_partidos(torneo_id)
        mostrar_brackets(partidos, torneo_id)
        page.update()

    # Configurar eventos
    torneo_dropdown.on_change = cargar_torneo
    btn_generar_partidos.on_click = generar_partidos_click

    return ft.Container(
        content=ft.Column([
            ft.Text("⚽ Seguir Torneo - Brackets", size=24, weight=ft.FontWeight.BOLD),
            torneo_dropdown,
            btn_generar_partidos,
            mensaje_estado,
            contenedor_brackets,
            ft.ElevatedButton("🔙 Volver al Menú", on_click=lambda e: go_back(), width=400)
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=20),
        alignment=ft.alignment.center,
        padding=20
    )