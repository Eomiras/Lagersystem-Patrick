import flet as ft
from license_manager import LicenseManager
from src.config_manager import ConfigManager
from src.admin_view import AdminView
from src.tunnel_manager import TunnelManager
import json
import os
import time
from datetime import datetime
import threading

# Globale Konstanten
DATA_FILE = 'reifenlager.json'

class TireStorageApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.lm = LicenseManager()
        self.config_manager = ConfigManager() # Neue Config-Logik
        self.tunnel_manager = TunnelManager() # Tunnel Manager
        self.license_status = None
        self.is_admin_session = False # Trackt ob Admin eingeloggt ist

        # Lade Daten (Inventar & Logs)
        self.data = self.load_data()

        # Grid Setup (Responsive)
        self.grid_container = ft.GridView(
            expand=True,
            runs_count=5, # Initialer Hint
            max_extent=120, # Responsive Wrapping
            child_aspect_ratio=1.0,
            spacing=10,
            run_spacing=10,
        )

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {"grid": {}, "log": []}

    def save_data(self):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=4, ensure_ascii=False)

    def add_log(self, action, details):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] {action}: {details}"
        self.data["log"].append(entry)
        self.save_data()

    # --- Helper für Dark Mode Button Style ---
    def get_btn_style(self):
        is_dark = self.page.theme_mode == "dark"
        if is_dark:
            return {"bgcolor": "#424242", "color": "white"}
        return {} # Flet Defaults nutzen

    # --- Lizenz und Feature Check ---
    def has_feature(self, feature_name):
        """Prüft, ob ein Feature durch die Lizenz freigeschaltet ist (Mock)."""
        # Aktuell ist "Reifenlager" immer aktiv.
        # Zukünftige Module können hier geprüft werden.
        if feature_name == "storage":
            return True
        return False # Standardmäßig gesperrt für Demo/Basis

    # --- Lizenz Logik ---
    def check_license_and_start(self):
        state = self.lm.load_license()

        if state is None:
            self.show_activation_screen("Willkommen! Bitte aktivieren Sie das Produkt.")
        elif state["status"] == "expired":
            self.show_activation_screen("Ihre Demo-Lizenz ist abgelaufen. Bitte neuen Key eingeben.")
        elif state["status"] == "valid":
            self.license_status = state["data"]
            # WICHTIG: Nach Lizenz-Check zum LOGIN
            self.show_login_screen()
            self.start_demo_timer_check()
        else:
            self.show_activation_screen("Lizenzfehler.")

    def start_demo_timer_check(self):
        if self.license_status and self.license_status["license"]["type"] == "demo":
            elapsed = (time.time() - self.license_status["activated_at"]) / 60
            remaining = self.license_status["license"]["duration"] - elapsed

            if remaining <= 0:
                self.check_license_and_start()
            else:
                def timer_target():
                    time.sleep(remaining * 60)
                    self.check_license_and_start()

                t = threading.Thread(target=timer_target)
                t.daemon = True
                t.start()

    def show_activation_screen(self, message):
        self.page.views.clear()

        btn_style = self.get_btn_style()

        key_input = ft.TextField(label="Produktschlüssel", width=400)
        pw_input = ft.TextField(label="Admin-Passwort (Initial)", password=True, can_reveal_password=True, width=400)
        msg_text = ft.Text(message, color="red")

        def activate(e):
            if not key_input.value or not pw_input.value:
                msg_text.value = "Bitte alle Felder ausfüllen."
                self.page.update()
                return

            success, msg = self.lm.activate_license(key_input.value.strip(), pw_input.value.strip())
            if success:
                import hashlib
                new_pw_hash = hashlib.sha256(pw_input.value.strip().encode()).hexdigest()
                self.config_manager.admin_password_hash = new_pw_hash
                self.config_manager.save_config(self.config_manager.rows, self.config_manager.cols)

                self.check_license_and_start()
            else:
                msg_text.value = msg
                self.page.update()

        view = ft.View(
            "/activation",
            controls=[
                ft.Container(
                    content=ft.Column([
                        ft.Text("Produktaktivierung", size=30, weight="bold"),
                        msg_text,
                        key_input,
                        pw_input,
                        ft.ElevatedButton("Aktivieren", on_click=activate, **btn_style)
                    ], alignment="center", horizontal_alignment="center", spacing=20),
                    alignment=ft.alignment.center,
                    expand=True
                )
            ]
        )
        self.page.views.append(view)
        self.page.update()

    # --- Login Screen ---
    def show_login_screen(self):
        self.page.views.clear()

        btn_style = self.get_btn_style()

        pw_input = ft.TextField(label="Passwort", password=True, can_reveal_password=True, width=300)
        error_text = ft.Text("", color="red")

        def login(e):
            pw = pw_input.value
            if self.config_manager.check_password(pw):
                # Admin Login
                self.is_admin_session = True
                self.show_menu_screen() # Zum Menü, nicht Grid
            elif self.config_manager.check_employee_password(pw):
                # Mitarbeiter Login
                self.is_admin_session = False
                self.show_menu_screen() # Zum Menü
            else:
                error_text.value = "Falsches Passwort!"
                self.page.update()

        view = ft.View(
            "/login",
            controls=[
                ft.Container(
                    content=ft.Column([
                        ft.Text("Login", size=30, weight="bold"),
                        pw_input,
                        error_text,
                        ft.ElevatedButton("Anmelden", on_click=login, **btn_style)
                    ], horizontal_alignment="center", spacing=20),
                    alignment=ft.alignment.center,
                    expand=True
                )
            ]
        )
        self.page.views.append(view)
        self.page.update()

    # --- Theme Logic ---
    def toggle_theme(self, e):
        current = self.page.theme_mode
        new_mode = "dark" if current == "light" else "light"
        self.page.theme_mode = new_mode
        self.config_manager.save_theme(new_mode)

        # Icon des Buttons aktualisieren (Button ist e.control)
        e.control.icon = "light_mode" if new_mode == "dark" else "dark_mode"
        e.control.tooltip = "Light Mode" if new_mode == "dark" else "Dark Mode"

        self.refresh_grid()
        self.page.update()

        # View neu laden um Button Styles global anzuwenden
        route = self.page.route
        self.page.views.clear()
        if route == "/storage":
             self.page.views.append(self.get_storage_view())
        elif route == "/menu":
             self.page.views.append(self.get_menu_view())
        # Andere Routes (Admin/Login) werden bei Navigation neu gebaut
        self.page.update()

    # --- Hauptmenü (NEU) ---
    def show_menu_screen(self):
        self.page.go("/menu")

    def get_menu_view(self):
        btn_style = self.get_btn_style()

        # GridView für Kacheln
        tiles = []

        # Modul: Reifenlager
        if self.has_feature("storage"):
            tile_storage = ft.Container(
                content=ft.Column([
                    ft.Icon("tire_repair", size=40, color="white"),
                    ft.Text("Reifenlager", size=20, weight="bold", color="white")
                ], alignment="center", horizontal_alignment="center"),
                bgcolor="blue", border_radius=15,
                width=150, height=150,
                ink=True,
                alignment=ft.alignment.center,
                on_click=lambda _: self.page.go("/storage")
            )
            tiles.append(tile_storage)

        # Modul: Admin (Nur sichtbar für Admins)
        if self.is_admin_session:
            tile_admin = ft.Container(
                content=ft.Column([
                    ft.Icon("settings", size=40, color="white"),
                    ft.Text("Admin", size=20, weight="bold", color="white")
                ], alignment="center", horizontal_alignment="center"),
                bgcolor="grey", border_radius=15,
                width=150, height=150,
                ink=True,
                alignment=ft.alignment.center,
                on_click=lambda _: self.page.go("/admin")
            )
            tiles.append(tile_admin)

        # Placeholder Modul (Gesperrt)
        tile_locked = ft.Container(
            content=ft.Column([
                ft.Icon("lock", size=40, color="white"),
                ft.Text("Zusatzmodul", size=20, weight="bold", color="white")
            ], alignment="center", horizontal_alignment="center"),
            bgcolor="grey", opacity=0.5, border_radius=15,
            width=150, height=150,
            alignment=ft.alignment.center,
            tooltip="Lizenz erforderlich"
        )
        tiles.append(tile_locked)

        # Header für Menü
        is_dark = self.page.theme_mode == "dark"
        theme_icon = "light_mode" if is_dark else "dark_mode"
        theme_tooltip = "Light Mode" if is_dark else "Dark Mode"

        header = ft.Row([
            ft.Text("Hauptmenü", size=30, weight="bold"),
            ft.Row([
                ft.IconButton(theme_icon, tooltip=theme_tooltip, on_click=self.toggle_theme),
                ft.IconButton("logout", tooltip="Abmelden", on_click=lambda _: self.page.go("/"))
            ])
        ], alignment="spaceBetween")

        return ft.View(
            "/menu",
            controls=[
                ft.Column([
                    header,
                    ft.Divider(),
                    ft.GridView(
                        controls=tiles,
                        runs_count=3,
                        max_extent=160,
                        child_aspect_ratio=1.0,
                        spacing=20,
                        run_spacing=20
                    )
                ], expand=True, alignment="start", horizontal_alignment="center")
            ]
        )

    # --- Storage View (Ehemals Main Grid) ---
    def get_storage_view(self):
        self.refresh_grid()
        btn_style = self.get_btn_style()

        # Header Controls
        controls = []

        # Theme Toggle
        is_dark = self.page.theme_mode == "dark"
        theme_icon = "light_mode" if is_dark else "dark_mode"
        controls.append(ft.IconButton(theme_icon, on_click=self.toggle_theme))

        # Logbuch
        controls.append(ft.IconButton("history", tooltip="Logbuch", on_click=self.show_log_view))

        # Zurück zum Menü
        controls.append(ft.ElevatedButton("Menü", on_click=lambda _: self.page.go("/menu"), **btn_style))

        header = ft.Row([
            ft.Text("Reifenlager", size=24, weight="bold"),
            ft.Row(controls)
        ], alignment="spaceBetween", wrap=True)

        return ft.View(
            "/storage",
            controls=[
                ft.Column([
                    header,
                    ft.Divider(),
                    self.grid_container
                ], expand=True, alignment="start")
            ]
        )

    def refresh_grid(self):
        self.grid_container.controls.clear()

        # Hole Dimensionen aus ConfigManager
        rows = self.config_manager.rows
        cols = self.config_manager.cols

        # Dark Mode Farben
        is_dark = self.page.theme_mode == "dark"
        empty_bg = "#424242" if is_dark else "#E0E0E0"
        empty_text_color = "white" if is_dark else "black54"
        empty_label_color = "white" if is_dark else "black"

        for r in range(rows):
            for c in range(cols):
                key = f"{r}_{c}"
                slot_data = self.data["grid"].get(key)

                # Prüfe auf individuellen Namen in Config
                custom_name = self.config_manager.get_slot_name(r, c)

                # Label für Slot bestimmen
                # Standard Name falls kein Custom Name:
                display_name = custom_name if custom_name != f"E{r+1}-P{c+1}" else f"E{r+1}-P{c+1}"

                if slot_data:
                    # BELEGT
                    btn = ft.Container(
                        content=ft.Column([
                            ft.Icon("tire_repair", color="white"), # Icon für Stapel/Belegt
                            ft.Text("BELEGT", color="white", weight="bold"),
                            ft.Text(slot_data.get("Kunde", "")[:10], color="white", size=10)
                        ], alignment="center", horizontal_alignment="center"),
                        bgcolor="green", border_radius=10,
                        alignment=ft.alignment.center,
                        ink=True,
                        tooltip=f"{display_name}: {slot_data.get('Kunde')}",
                        on_click=lambda _, r=r, c=c: self.open_slot_details(r, c)
                    )
                else:
                    # LEER
                    btn = ft.Container(
                        content=ft.Column([
                            # Icon für Regal/Leer
                            ft.Icon("shelves", color=empty_text_color), # STRING LITERAL FIX
                            ft.Text(display_name, color=empty_text_color, size=12, text_align="center"),
                        ], alignment="center", horizontal_alignment="center", spacing=2),
                        bgcolor=empty_bg, border_radius=10,
                        alignment=ft.alignment.center,
                        ink=True,
                        tooltip=f"{display_name} (Leer)",
                        on_click=lambda _, r=r, c=c: self.open_slot_input(r, c)
                    )
                self.grid_container.controls.append(btn)

    # --- Dialoge & Logik ---
    def _safe_open_dialog(self, dlg):
        try:
            self.page.open(dlg)
        except AttributeError:
            # Fallback für ältere Flet Versionen (< 0.21.0)
            self.page.dialog = dlg
            dlg.open = True
            self.page.update()
        except Exception as e:
            print(f"Dialog Error: {e}")

    def close_dialog(self, dlg):
        try:
            self.page.close(dlg)
        except AttributeError:
            # Fallback für ältere Flet Versionen
            dlg.open = False
            self.page.update()

    def open_slot_input(self, row, col, existing_data=None):
        inputs = {}
        fields = ["Kunde", "Reifen-Typ", "Fahrzeug", "Kennzeichen"]
        required_fields = ["Kunde", "Reifen-Typ", "Fahrzeug", "Kennzeichen"]

        content_col = ft.Column()

        # Admin: Feld für individuellen Namen anzeigen
        name_input = None
        if self.is_admin_session:
            current_name = self.config_manager.get_slot_name(row, col)
            # Falls Name = Standard, leer anzeigen für einfacheres Editieren
            if current_name == f"E{row+1}-P{col+1}":
                current_name = ""
            name_input = ft.TextField(label="Lagerplatz-Name (Optional)", value=current_name, icon="edit") # STRING LITERAL FIX
            content_col.controls.append(name_input)
            content_col.controls.append(ft.Divider())

        for field in fields:
            is_req = field in required_fields
            label = f"{field} *" if is_req else field
            initial_value = existing_data.get(field, "") if existing_data else ""
            tf = ft.TextField(label=label, value=initial_value)
            inputs[field] = tf
            content_col.controls.append(tf)

        def save(e):
            # 1. Custom Name speichern (nur Admin)
            if self.is_admin_session and name_input:
                self.config_manager.save_slot_name(row, col, name_input.value)

            # 2. Lagerdaten speichern
            new_data = {}
            for field, tf in inputs.items():
                val = tf.value.strip()
                if field in required_fields and not val:
                    tf.error_text = "Pflichtfeld"
                    tf.update()
                    return
                new_data[field] = val

            key = f"{row}_{col}"
            self.data["grid"][key] = new_data

            slot_name = self.config_manager.get_slot_name(row, col)

            if existing_data:
                self.add_log("BEARBEITET", f"{slot_name} - {new_data.get('Kunde')}")
            else:
                self.add_log("EINLAGERUNG", f"{slot_name} - {new_data.get('Kunde')}")

            self.save_data()
            dlg.open = False
            self.page.update()
            self.refresh_grid()
            self.page.update() # Update Main View

        title_text = "Bearbeiten" if existing_data else "Einlagern"
        display_title = f"{title_text}: {self.config_manager.get_slot_name(row, col)}"

        # Button Styles für Dialog
        btn_style = self.get_btn_style()

        dlg = ft.AlertDialog(
            title=ft.Text(display_title),
            content=content_col,
            actions=[
                ft.TextButton("Abbrechen", on_click=lambda e: self.close_dialog(dlg)),
                ft.ElevatedButton("Speichern", on_click=save, **btn_style)
            ],
            actions_alignment="end",
        )
        self._safe_open_dialog(dlg)

    def open_slot_details(self, row, col):
        key = f"{row}_{col}"
        data = self.data["grid"].get(key, {})

        content = ft.Column([
            ft.Text(f"Kunde: {data.get('Kunde', '-')}", size=16),
            ft.Text(f"Reifen: {data.get('Reifen-Typ', '-')}", size=16),
            ft.Text(f"Fahrzeug: {data.get('Fahrzeug', '-')}", size=16),
            ft.Text(f"Kennzeichen: {data.get('Kennzeichen', '-')}", size=16),
        ])

        def remove(e):
            del self.data["grid"][key]
            self.add_log("AUSLAGERUNG", f"E{row+1}-P{col+1} - {data.get('Kunde')}")
            self.save_data()
            dlg.open = False
            self.page.update()
            self.refresh_grid()
            self.page.update()

        def edit(e):
             dlg.open = False
             self.page.update()
             self.open_slot_input(row, col, existing_data=data)

        # Button Styles
        # Auslagern ist rot, das lassen wir so oder passen es an?
        # Rot ist gut für Warning. User wollte "alle buttons" grau... aber "Auslagern" sollte wohl rot bleiben.
        # Bearbeiten -> TextButton

        dlg = ft.AlertDialog(
            title=ft.Text(f"Details: Ebene {row+1}, Platz {col+1}"),
            content=content,
            actions=[
                ft.TextButton("Bearbeiten", on_click=edit),
                ft.TextButton("Schließen", on_click=lambda e: self.close_dialog(dlg)),
                ft.ElevatedButton("Auslagern", on_click=remove, bgcolor="red", color="white"),
            ],
            actions_alignment="end",
        )
        self._safe_open_dialog(dlg)

    def show_log_view(self, e):
        log_list = ft.ListView(expand=1, spacing=10, padding=20)
        for entry in reversed(self.data["log"]):
            log_list.controls.append(ft.Text(entry))

        def close(e):
            dlg.open = False
            self.page.update()

        dlg = ft.AlertDialog(
            title=ft.Text("Logbuch"),
            content=ft.Container(content=log_list, width=600, height=400),
            actions=[ft.TextButton("Schließen", on_click=close)],
        )
        self._safe_open_dialog(dlg)


def main(page: ft.Page):
    page.title = "Reifenlager Manager"

    app = TireStorageApp(page)
    # Lade das Theme aus der Config
    page.theme_mode = app.config_manager.theme_mode

    def route_change(route):
        page.views.clear()

        # Route: Start (Lizenz-Check / Redirect zu Login)
        if page.route == "/":
            app.check_license_and_start()

        # Route: Login Screen (neu)
        elif page.route == "/login":
            app.show_login_screen()

        # Route: Menü (neu)
        elif page.route == "/menu":
            page.views.append(app.get_menu_view())

        # Route: Hauptansicht (Reifenlager Grid)
        elif page.route == "/storage":
            page.views.append(app.get_storage_view())

        # Route: Admin
        elif page.route == "/admin":
            page.views.append(AdminView(page, app.config_manager, app.tunnel_manager))

        # Route: Activation
        elif page.route == "/activation":
            pass

        page.update()

    def view_pop(view):
        page.views.pop()
        top_view = page.views[-1]
        page.go(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop

    # Start
    page.go(page.route)

if __name__ == "__main__":
    ft.app(target=main)
