import flet as ft
from license_manager import LicenseManager
import json
import os
import time
from datetime import datetime
import threading

# Globale Konstanten (Standardwerte)
DEFAULT_ROWS = 3
DEFAULT_COLS = 5
DATA_FILE = 'reifenlager.json'
CONFIG_FILE = 'config.json'

class TireStorageApp:
    def __init__(self):
        self.lm = LicenseManager()
        self.license_status = None
        self.rows = DEFAULT_ROWS
        self.cols = DEFAULT_COLS
        self.required_fields = ["Kunde", "Reifen-Typ", "Fahrzeug", "Kennzeichen"] # Default required
        self.data = self.load_data()
        self.config = self.load_config()
        self.apply_config()

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {"grid": {}, "log": []} # grid ist jetzt ein Dict "row_col": {data}

    def save_data(self):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=4, ensure_ascii=False)

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {
            "rows": DEFAULT_ROWS,
            "cols": DEFAULT_COLS,
            "required_fields": ["Kunde", "Reifen-Typ", "Fahrzeug", "Kennzeichen"]
        }

    def save_config(self):
        self.config = {
            "rows": self.rows,
            "cols": self.cols,
            "required_fields": self.required_fields
        }
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=4)

    def apply_config(self):
        self.rows = self.config.get("rows", DEFAULT_ROWS)
        self.cols = self.config.get("cols", DEFAULT_COLS)
        self.required_fields = self.config.get("required_fields", [])

    def add_log(self, action, details):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] {action}: {details}"
        self.data["log"].append(entry)
        self.save_data()

    def main(self, page: ft.Page):
        self.page = page
        self.page.title = "Reifenlager Manager"
        self.page.theme_mode = "light"
        # Window-Größe entfernen für Responsive Design
        # self.page.window_width = 800
        # self.page.window_height = 800
        # self.page.scroll = "auto" # Entfernen, da das Grid selbst scrollt

        self.check_license_and_start()

    def check_license_and_start(self):
        state = self.lm.load_license()

        if state is None:
            self.show_activation_screen("Willkommen! Bitte aktivieren Sie das Produkt.")
        elif state["status"] == "expired":
            self.show_activation_screen("Ihre Demo-Lizenz ist abgelaufen. Bitte neuen Key eingeben.")
        elif state["status"] == "valid":
            self.license_status = state["data"]
            self.show_main_screen()
            self.start_demo_timer_check()
        else:
            self.show_activation_screen("Lizenzfehler.")

    def start_demo_timer_check(self):
        # Einfacher Check: Wenn Demo, starte Timer
        if self.license_status and self.license_status["license"]["type"] == "demo":
            # Wir berechnen die verbleibende Zeit
            elapsed = (time.time() - self.license_status["activated_at"]) / 60
            remaining = self.license_status["license"]["duration"] - elapsed

            if remaining <= 0:
                self.check_license_and_start() # Wird "expired" erkennen
            else:
                # Timer starten, der nach Ablauf der Zeit die Lizenz erneut prüft
                def timer_target():
                    time.sleep(remaining * 60)
                    self.check_license_and_start()

                t = threading.Thread(target=timer_target)
                t.daemon = True
                t.start()

    def show_activation_screen(self, message):
        self.page.clean()

        key_input = ft.TextField(label="Produktschlüssel", width=400)
        pw_input = ft.TextField(label="Neues Admin-Passwort festlegen", password=True, can_reveal_password=True, width=400)
        msg_text = ft.Text(message, color="red")

        def activate(e):
            if not key_input.value or not pw_input.value:
                msg_text.value = "Bitte alle Felder ausfüllen."
                self.page.update()
                return

            success, msg = self.lm.activate_license(key_input.value.strip(), pw_input.value.strip())
            if success:
                self.check_license_and_start()
            else:
                msg_text.value = msg
                self.page.update()

        self.page.add(
            ft.Column([
                ft.Text("Produktaktivierung", size=30, weight="bold"),
                msg_text,
                key_input,
                pw_input,
                ft.ElevatedButton("Aktivieren", on_click=activate)
            ], alignment="center", horizontal_alignment="center", expand=True)
        )

    def show_main_screen(self):
        self.page.clean()

        # Check if demo expired during runtime (basic check)
        state = self.lm.load_license()
        if state and state["status"] == "expired":
            self.check_license_and_start()
            return

        # Header (Responsive)
        header = ft.Row([
            ft.Text("Reifenlager", size=24, weight="bold"),
            # Container with expand=True pushes buttons to right
            ft.Container(expand=True),
            ft.Row([ # Group buttons together to wrap if needed on very small screens
                ft.ElevatedButton("Admin Login", on_click=self.show_admin_login),
                ft.IconButton("history", tooltip="Logbuch", on_click=self.show_log_view)
            ])
        ], alignment="spaceBetween", wrap=True) # wrap=True for header responsiveness

        # Grid Container (Using Responsive Row/Column behavior)
        # Using a Column that expands to fill available space
        self.grid_container = ft.Column(spacing=10, scroll="auto", expand=True)
        self.refresh_grid()

        # Main layout: Column with Header and Grid
        # Expand=True ensures the grid takes up remaining height and scrolls
        layout = ft.Column([
            header,
            ft.Divider(),
            self.grid_container
        ], expand=True, alignment="start") # WICHTIG: Ausrichtung oben erzwingen

        self.page.add(layout)

    def refresh_grid(self):
        self.grid_container.controls.clear()

        # Use ft.Row(wrap=True) to allow items to flow to the next line
        # This behaves like a responsive grid.
        grid_items = []

        for r in range(self.rows):
            for c in range(self.cols):
                key = f"{r}_{c}"
                slot_data = self.data["grid"].get(key)

                if slot_data:
                    # Occupied
                    btn = ft.Container(
                        content=ft.Column([
                            ft.Icon("tire_repair", color="white"),
                            ft.Text("BELEGT", color="white", weight="bold"),
                            ft.Text(slot_data.get("Kunde", "")[:10], color="white", size=10)
                        ], alignment="center", horizontal_alignment="center"),
                        width=100, height=100, bgcolor="green", border_radius=10,
                        ink=True, # Feedback ON
                        on_click=lambda _, r=r, c=c: self.open_slot_details(r, c)
                    )
                else:
                    # Empty
                    btn = ft.Container(
                        content=ft.Column([
                            ft.Text(f"E{r+1}-P{c+1}", color="black54"),
                            ft.Text("LEER", weight="bold")
                        ], alignment="center", horizontal_alignment="center"),
                        width=100, height=100, bgcolor="#E0E0E0", border_radius=10,
                        ink=True, # Feedback ON
                        on_click=lambda _, r=r, c=c: self.open_slot_input(r, c)
                    )
                grid_items.append(btn)

        # Add all items to a wrapping Row
        self.grid_container.controls.append(
            ft.Row(
                controls=grid_items,
                wrap=True,
                alignment="center",
                spacing=10,
                run_spacing=10 # Spacing between wrapped lines
            )
        )

        self.page.update()

    def _safe_open_dialog(self, dlg):
        """Helper to open dialogs robustly across Flet versions."""
        try:
            self.page.dialog = dlg
            dlg.open = True
            self.page.update()
            # If newer flet versions require page.open(dlg), try that if the above failed visually?
            # Actually, the above is standard for 0.21.
            # If page.open exists, use it?
            if hasattr(self.page, "open"):
                self.page.open(dlg)
        except Exception as e:
            print(f"Dialog Error: {e}")
            self.page.snack_bar = ft.SnackBar(ft.Text(f"Error opening dialog: {e}"))
            self.page.snack_bar.open = True
            self.page.update()

    def open_slot_input(self, row, col, existing_data=None):
        print(f"DEBUG: Clicked Empty {row}, {col}")
        # Dialog definition
        inputs = {}
        fields = ["Kunde", "Reifen-Typ", "Fahrzeug", "Kennzeichen"]

        content_col = ft.Column()
        for field in fields:
            # Check if required
            is_req = field in self.required_fields
            label = f"{field} *" if is_req else field

            # Pre-fill value if editing
            initial_value = existing_data.get(field, "") if existing_data else ""

            tf = ft.TextField(label=label, value=initial_value)
            inputs[field] = tf
            content_col.controls.append(tf)

        def save(e):
            new_data = {}
            for field, tf in inputs.items():
                val = tf.value.strip()
                if field in self.required_fields and not val:
                    tf.error_text = "Pflichtfeld"
                    tf.update()
                    return
                new_data[field] = val

            key = f"{row}_{col}"
            self.data["grid"][key] = new_data

            if existing_data:
                self.add_log("BEARBEITET", f"E{row+1}-P{col+1} - {new_data.get('Kunde')}")
            else:
                self.add_log("EINLAGERUNG", f"E{row+1}-P{col+1} - {new_data.get('Kunde')}")

            self.save_data()
            dlg.open = False
            self.page.update()
            self.refresh_grid()

        title_text = "Bearbeiten" if existing_data else "Einlagern"
        dlg = ft.AlertDialog(
            title=ft.Text(f"{title_text}: Ebene {row+1}, Platz {col+1}"),
            content=content_col,
            actions=[
                ft.TextButton("Abbrechen", on_click=lambda e: self.close_dialog(dlg)),
                ft.ElevatedButton("Speichern", on_click=save)
            ],
            actions_alignment="end",
        )
        self._safe_open_dialog(dlg)

    def open_slot_details(self, row, col):
        print(f"DEBUG: Clicked Occupied {row}, {col}")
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

        def edit(e):
             dlg.open = False
             self.page.update()
             self.open_slot_input(row, col, existing_data=data)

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

    def show_admin_login(self, e):
        pw_input = ft.TextField(label="Admin Passwort", password=True)
        error_text = ft.Text("", color="red")

        def login(e):
            if self.lm.check_admin_password(pw_input.value):
                dlg.open = False
                self.page.update()
                self.show_admin_settings()
            else:
                error_text.value = "Falsches Passwort"
                self.page.update()

        dlg = ft.AlertDialog(
            title=ft.Text("Admin Login"),
            content=ft.Column([pw_input, error_text], height=100),
            actions=[
                ft.TextButton("Abbrechen", on_click=lambda e: self.close_dialog(dlg)),
                ft.ElevatedButton("Login", on_click=login)
            ],
        )
        self._safe_open_dialog(dlg)

    def show_admin_settings(self):
        self.page.clean()

        rows_input = ft.TextField(label="Anzahl Ebenen (Zeilen)", value=str(self.rows), width=200)
        cols_input = ft.TextField(label="Anzahl Plätze (Spalten)", value=str(self.cols), width=200)

        # Required Fields Toggles
        all_fields = ["Kunde", "Reifen-Typ", "Fahrzeug", "Kennzeichen"]
        checks = {}
        for f in all_fields:
            checks[f] = ft.Checkbox(label=f"{f} ist Pflichtfeld", value=(f in self.required_fields))

        def save(e):
            try:
                new_rows = int(rows_input.value)
                new_cols = int(cols_input.value)
                self.rows = new_rows
                self.cols = new_cols

                new_req = [f for f, chk in checks.items() if chk.value]
                self.required_fields = new_req

                self.save_config()
                self.show_main_screen()
            except ValueError:
                self.page.snack_bar = ft.SnackBar(ft.Text("Bitte gültige Zahlen eingeben!"))
                self.page.snack_bar.open = True
                self.page.update()

        self.page.add(
            ft.Column([
                ft.Text("Admin Einstellungen", size=30),
                ft.Text("Gitter-Größe:"),
                rows_input,
                cols_input,
                ft.Divider(),
                ft.Text("Pflichtfelder:"),
                ft.Column(list(checks.values())),
                ft.Divider(),
                ft.Row([
                    ft.ElevatedButton("Zurück", on_click=lambda e: self.show_main_screen()),
                    ft.ElevatedButton("Speichern & Neustart", on_click=save, bgcolor="blue", color="white")
                ])
            ], scroll="auto", expand=True, padding=20)
        )

    def close_dialog(self, dlg):
        dlg.open = False
        self.page.update()

if __name__ == "__main__":
    app = TireStorageApp()
    ft.app(target=app.main)
