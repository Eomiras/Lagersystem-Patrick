import flet as ft
import qrcode
import io
import base64
from .config_manager import ConfigManager
from .tunnel_manager import TunnelManager

class AdminView(ft.View):
    def __init__(self, page: ft.Page, config_manager: ConfigManager, tunnel_manager: TunnelManager = None):
        super().__init__(route="/admin")
        self.page = page
        self.config_manager = config_manager
        self.tunnel_manager = tunnel_manager

        # UI Components
        self.rows_input = ft.TextField(label="Anzahl Ebenen (Zeilen)", width=300)
        self.cols_input = ft.TextField(label="Anzahl Plätze (Spalten)", width=300)
        # Neues Feld für Mitarbeiter-Passwort
        self.emp_pw_input = ft.TextField(label="Mitarbeiter-Passwort ändern (Optional)", password=True, can_reveal_password=True, width=300)

        # Online Access UI
        self.url_display = ft.TextField(label="Öffentliche URL", read_only=True, width=300, visible=False)
        self.qr_code_image = ft.Image(src_base64="", width=200, height=200, visible=False)
        self.tunnel_status = ft.Text("Offline", color="red")
        self.btn_start_tunnel = None
        self.btn_stop_tunnel = None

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
                ft.Divider(),
                self.build_online_access_section(btn_style),
                ft.Divider(),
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

    def build_online_access_section(self, btn_style):
        if not self.tunnel_manager:
            return ft.Text("Tunnel-Funktion nicht verfügbar")

        # Prüfe aktuellen Status
        is_running = self.tunnel_manager.is_running
        self.tunnel_status.value = "Online" if is_running else "Offline"
        self.tunnel_status.color = "green" if is_running else "red"

        if is_running and self.tunnel_manager.public_url:
            self.url_display.value = self.tunnel_manager.public_url
            self.url_display.visible = True
            self.generate_qr(self.tunnel_manager.public_url)
        else:
            self.url_display.visible = False
            self.qr_code_image.visible = False

        self.btn_start_tunnel = ft.ElevatedButton(
            "Online-Zugriff Starten",
            on_click=self.start_tunnel_click,
            disabled=is_running,
            icon="cloud_upload",
            **btn_style
        )

        self.btn_stop_tunnel = ft.ElevatedButton(
            "Stoppen",
            on_click=self.stop_tunnel_click,
            disabled=not is_running,
            bgcolor="red", color="white"
        )

        return ft.Column([
            ft.Text("Online Zugriff (Internet)", size=20, weight="bold"),
            ft.Text("Macht das Lager weltweit erreichbar.", size=12, italic=True),
            ft.Row([ft.Text("Status: "), self.tunnel_status], alignment="center"),
            self.url_display,
            self.qr_code_image,
            ft.Row([self.btn_start_tunnel, self.btn_stop_tunnel], alignment="center")
        ], horizontal_alignment="center", spacing=10)

    def generate_qr(self, data):
        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")

            # Convert to base64 for Flet
            buffered = io.BytesIO()
            img.save(buffered, format="PNG")
            img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")

            self.qr_code_image.src_base64 = img_str
            self.qr_code_image.visible = True
        except Exception as e:
            print(f"QR Error: {e}")

    def start_tunnel_click(self, e):
        self.tunnel_status.value = "Verbinde..."
        self.tunnel_status.color = "orange"
        self.btn_start_tunnel.disabled = True
        self.qr_code_image.visible = False
        self.update()

        def on_url(url):
            self.url_display.value = url
            self.url_display.visible = True
            self.tunnel_status.value = "Online"
            self.tunnel_status.color = "green"
            self.btn_start_tunnel.disabled = True
            self.btn_stop_tunnel.disabled = False
            self.generate_qr(url)
            self.page.update()

        self.tunnel_manager.start_tunnel(on_url_ready=on_url)

    def stop_tunnel_click(self, e):
        self.tunnel_manager.stop_tunnel()
        self.tunnel_status.value = "Offline"
        self.tunnel_status.color = "red"
        self.url_display.value = ""
        self.url_display.visible = False
        self.qr_code_image.visible = False
        self.btn_start_tunnel.disabled = False
        self.btn_stop_tunnel.disabled = True
        self.update()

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
