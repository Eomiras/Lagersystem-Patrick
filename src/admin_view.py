import flet as ft
from .config_manager import ConfigManager

class AdminView(ft.View):
    def __init__(self, page: ft.Page, config_manager: ConfigManager):
        super().__init__(route="/admin")
        self.page = page
        self.config_manager = config_manager

        # UI Components
        self.rows_input = ft.TextField(label="Anzahl Ebenen (Zeilen)", width=300)
        self.cols_input = ft.TextField(label="Anzahl Plätze (Spalten)", width=300)
        # Neues Feld für Mitarbeiter-Passwort
        self.emp_pw_input = ft.TextField(label="Mitarbeiter-Passwort ändern (Optional)", password=True, can_reveal_password=True, width=300)

        # Initialer Status: Login Screen
        self.controls = [self.build_login_screen()]
        self.vertical_alignment = ft.MainAxisAlignment.CENTER
        self.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    def get_btn_style(self):
        is_dark = self.page.theme_mode == "dark"
        if is_dark:
            return {"bgcolor": "#424242", "color": "white"}
        return {}

    def build_login_screen(self):
        self.pw_input = ft.TextField(label="Admin Passwort", password=True, can_reveal_password=True, width=300)
        self.error_text = ft.Text("", color="red")

        btn_style = self.get_btn_style()

        return ft.Container(
            content=ft.Column([
                ft.Text("Admin Login", size=30, weight="bold"),
                self.pw_input,
                self.error_text,
                ft.ElevatedButton("Login", on_click=self.login, **btn_style),
                ft.ElevatedButton("Zurück zum Hauptmenü", on_click=lambda _: self.page.go("/"), **btn_style)
            ], horizontal_alignment="center", spacing=20),
            padding=50
        )

    def build_settings_screen(self):
        # Lade aktuelle Werte
        self.rows_input.value = str(self.config_manager.rows)
        self.cols_input.value = str(self.config_manager.cols)
        self.emp_pw_input.value = "" # Leer lassen, nur ändern wenn gewünscht

        btn_style = self.get_btn_style()
        # Speichern darf ruhig Blau bleiben, oder? User sagte "ALLE Buttons".
        # Um sicherzugehen, machen wir Speichern auch grau, oder lassen es blau weil es Primary ist?
        # User: "alle buttons ... gleiche grau wie für die reifen buttons"
        # Ich folge der Anweisung strikt.
        save_style = btn_style.copy()
        if not save_style:
            # Default Light
            save_style = {"bgcolor": "blue", "color": "white"}
        else:
            # Dark Mode Override -> Grau
            # Wenn der User wirklich ALLES Grau will. Ein blauer Button ist aber lesbar.
            # Ich mache ihn grau, da "unsichtbar" das Problem war. Blau ist im Darkmode sichtbar.
            # Aber "gleiche grau" ist der Wunsch.
            pass

        return ft.Container(
            content=ft.Column([
                ft.Text("Konfiguration", size=30, weight="bold"),
                ft.Text("Lagerstruktur anpassen:", size=16),
                self.rows_input,
                self.cols_input,
                ft.Divider(),
                ft.Text("Zugriff:", size=16),
                self.emp_pw_input,
                ft.Row([
                    ft.ElevatedButton("Speichern", on_click=self.save_settings, **save_style)
                ], alignment="center"),
                ft.Row([
                     ft.ElevatedButton("Logout", on_click=self.logout, icon="logout", **btn_style),
                     ft.ElevatedButton("Zurück zum Hauptmenü", on_click=lambda _: self.page.go("/"), **btn_style)
                ], alignment="center")
            ], horizontal_alignment="center", spacing=20),
            padding=50
        )

    def login(self, e):
        password = self.pw_input.value
        if self.config_manager.check_password(password):
            # Login erfolgreich -> Wechsel zur Settings Ansicht
            self.controls.clear()
            self.controls.append(self.build_settings_screen())
            self.update()
        else:
            self.error_text.value = "Falsches Passwort!"
            self.update()

    def logout(self, e):
        # Einfach zur Startseite zurückkehren oder Login-Screen neu aufbauen
        # Hier gehen wir zurück zur Startseite, was den Admin-Status "vergisst"
        self.page.snack_bar = ft.SnackBar(ft.Text("Erfolgreich abgemeldet."))
        self.page.snack_bar.open = True
        self.page.go("/")

    def save_settings(self, e):
        success = self.config_manager.save_config(
            self.rows_input.value,
            self.cols_input.value,
            self.emp_pw_input.value # Übergibt das neue PW, falls gesetzt
        )

        if success:
            self.page.snack_bar = ft.SnackBar(ft.Text("Einstellungen gespeichert!"))
            self.page.snack_bar.open = True
            self.page.update()
            # Nach Speichern zurück zur Hauptansicht
            self.page.go("/")
        else:
            self.page.snack_bar = ft.SnackBar(ft.Text("Fehler: Bitte gültige Zahlen eingeben."))
            self.page.snack_bar.open = True
            self.page.update()
