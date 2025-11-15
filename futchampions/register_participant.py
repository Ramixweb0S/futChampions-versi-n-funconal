import flet as ft
import sqlite3
import os

# -------------------------
#   BASE DE DATOS NUEVA - TORNEO_APP.DB
# -------------------------
def init_nueva_db():
    """Crear una base de datos nueva con un nombre diferente"""
    db_name = "torneo_app.db"
    
    # Eliminar base de datos existente si hay problemas
    if os.path.exists(db_name):
        print(f"🔄 Reiniciando base de datos: {db_name}")
        os.remove(db_name)
    
    conn = sqlite3.connect(db_name)
    c = conn.cursor()
    
    # Crear tabla de equipos
    c.execute('''CREATE TABLE equipos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE,
                    categoria TEXT NOT NULL,
                    numero_jugadores INTEGER NOT NULL)''')
    
    # Insertar algunos equipos de ejemplo
    equipos_ejemplo = [
        ("Los Tigres", "Sub-15", 18),
        ("Rayados FC", "Sub-17", 16),
        ("Águilas", "Sub-20", 20)
    ]
    
    for equipo in equipos_ejemplo:
        try:
            c.execute("INSERT INTO equipos (nombre, categoria, numero_jugadores) VALUES (?, ?, ?)", equipo)
        except:
            pass
    
    conn.commit()
    
    # Verificar que se creó correctamente
    c.execute("SELECT COUNT(*) FROM equipos")
    count = c.fetchone()[0]
    print(f"✅ Base de datos '{db_name}' creada con {count} equipos de ejemplo")
    
    conn.close()
    return db_name

def guardar_equipo_nuevo(nombre, categoria, numero_jugadores):
    """Guardar equipo en la nueva base de datos"""
    conn = sqlite3.connect("torneo_app.db")
    c = conn.cursor()
    
    try:
        c.execute("INSERT INTO equipos (nombre, categoria, numero_jugadores) VALUES (?, ?, ?)", 
                 (nombre, categoria, numero_jugadores))
        conn.commit()
        print(f"✅ EQUIPO GUARDADO: {nombre} en torneo_app.db")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        conn.close()

def obtener_equipos_nuevo():
    """Obtener equipos de la nueva base de datos"""
    conn = sqlite3.connect("torneo_app.db")
    c = conn.cursor()
    c.execute("SELECT * FROM equipos ORDER BY nombre")
    equipos = c.fetchall()
    conn.close()
    return equipos

# -------------------------
#   INTERFAZ SIMPLIFICADA
# -------------------------
def main(page: ft.Page):
    # Crear base de datos NUEVA
    db_name = init_nueva_db()
    
    page.title = f"Registro Equipos - {db_name}"
    page.window.width = 500
    page.window.height = 700
    
    # Controles
    txt_nombre = ft.TextField(label="Nombre del equipo", width=400)
    dd_categoria = ft.Dropdown(
        label="Categoría",
        width=400,
        options=[ft.dropdown.Option(cat) for cat in ["Sub-12", "Sub-15", "Sub-17", "Sub-20", "Absoluta"]]
    )
    txt_jugadores = ft.TextField(label="Número de jugadores", width=400, value="18", keyboard_type=ft.KeyboardType.NUMBER)
    
    # Lista para mostrar equipos
    lista_equipos = ft.Column()
    
    def actualizar_lista():
        equipos = obtener_equipos_nuevo()
        lista_equipos.controls.clear()
        
        if equipos:
            lista_equipos.controls.append(ft.Text("📋 Equipos Registrados:", size=18, weight=ft.FontWeight.BOLD))
            for equipo in equipos:
                id, nombre, cat, num = equipo
                lista_equipos.controls.append(
                    ft.Text(f"• {nombre} ({cat}) - {num} jugadores")
                )
        else:
            lista_equipos.controls.append(ft.Text("No hay equipos registrados"))
        
        page.update()
    
    def guardar_equipo(e):
        # Validaciones
        if not txt_nombre.value:
            mostrar_mensaje("❌ Ingresa el nombre del equipo")
            return
            
        if not dd_categoria.value:
            mostrar_mensaje("❌ Selecciona una categoría")
            return
            
        try:
            jugadores = int(txt_jugadores.value)
            if jugadores < 1 or jugadores > 23:
                mostrar_mensaje("❌ Número de jugadores debe ser 1-23")
                return
        except:
            mostrar_mensaje("❌ Número de jugadores inválido")
            return
        
        # Guardar en la NUEVA base de datos
        exito = guardar_equipo_nuevo(txt_nombre.value, dd_categoria.value, jugadores)
        
        if exito:
            mostrar_mensaje(f"✅ {txt_nombre.value} guardado exitosamente!")
            # Limpiar campos
            txt_nombre.value = ""
            dd_categoria.value = ""
            txt_jugadores.value = "18"
            # Actualizar lista
            actualizar_lista()
        else:
            mostrar_mensaje("❌ Error al guardar (¿nombre duplicado?)")
    
    def mostrar_mensaje(texto):
        page.snack_bar = ft.SnackBar(ft.Text(texto))
        page.snack_bar.open = True
        page.update()
        print(f"💬 {texto}")
    
    def verificar_db(e):
        """Función para verificar el estado de la base de datos"""
        equipos = obtener_equipos_nuevo()
        print(f"\n=== VERIFICACIÓN BASE DE DATOS ===")
        print(f"📁 Base de datos: torneo_app.db")
        print(f"📊 Total equipos: {len(equipos)}")
        for equipo in equipos:
            print(f"   - {equipo}")
        print("=================================\n")
        mostrar_mensaje(f"✅ Base de datos verificada: {len(equipos)} equipos")
    
    # Botones
    btn_guardar = ft.ElevatedButton("💾 Guardar Equipo", on_click=guardar_equipo, width=400)
    btn_verificar = ft.ElevatedButton("🔍 Verificar BD", on_click=verificar_db, width=400)
    
    # Cargar lista inicial
    actualizar_lista()
    
    # Diseño de la página
    page.add(
        ft.Column([
            ft.Text("🏆 REGISTRO DE EQUIPOS", size=24, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
            ft.Text(f"Base de datos: {db_name}", size=12, text_align=ft.TextAlign.CENTER),
            
            ft.Container(
                content=ft.Column([
                    ft.Text("Nuevo Equipo:", size=18, weight=ft.FontWeight.BOLD),
                    txt_nombre,
                    dd_categoria,
                    txt_jugadores,
                    btn_guardar,
                    btn_verificar
                ]), 
                padding=20,
                border=ft.border.all(2),
                border_radius=10
            ),
            
            ft.Container(
                content=lista_equipos,
                padding=20,
                border=ft.border.all(1),
                border_radius=10,
                width=450
            )
        ], spacing=20, scroll=ft.ScrollMode.AUTO)
    )

# -------------------------
#   EJECUCIÓN
# -------------------------
if __name__ == "__main__":
    print("🚀 INICIANDO NUEVA APLICACIÓN...")
    print(f"📂 Directorio actual: {os.getcwd()}")
    ft.app(target=main)