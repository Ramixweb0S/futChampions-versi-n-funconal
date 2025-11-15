import flet as ft
import json
import os

# ----------------------------------------
#  Configuración de archivos
# ----------------------------------------
DATA_DIR = "data"
TOURNAMENT_FILE = os.path.join(DATA_DIR, "tournaments.json")


# ----------------------------------------
#  Cargar torneos
# ----------------------------------------
def load_tournaments():
    if not os.path.exists(TOURNAMENT_FILE):
        return {}
    with open(TOURNAMENT_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


# ----------------------------------------
#  Vista: Listar Participantes
# ----------------------------------------
def list_participants_view(page: ft.Page):

    tournaments = load_tournaments()

    if len(tournaments) == 0:
        return ft.Text("No hay torneos creados.", size=22, weight="bold")

    tournament_dropdown = ft.Dropdown(
        label="Selecciona un torneo",
        width=400,
        options=[ft.dropdown.Option(name) for name in tournaments.keys()],
    )

    team_list = ft.Column()

    def load_teams(e):
        team_list.controls.clear()
        t = tournament_dropdown.value

        if t is None:
            return

        teams = tournaments[t].get("teams", [])

        if len(teams) == 0:
            team_list.controls.append(ft.Text("Este torneo no tiene equipos registrados."))
        else:
            for team in teams:
                team_list.controls.append(ft.Text(f"• {team}", size=18))

        page.update()

    tournament_dropdown.on_change = load_teams

    return ft.Column(
        [
            ft.Text("Participantes del Torneo", size=30, weight="bold"),
            tournament_dropdown,
            team_list
        ]
    )
