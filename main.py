import tkinter as tk
from tkinter import messagebox, Toplevel
import json
import os
from datetime import datetime

# Konfiguration
ROWS = 3
COLS = 5
DATA_FILE = 'reifenlager.json'

class ReifenLagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Reifenlagerverwaltung")

        self.data = self.load_data()

        # UI Aufbauen
        self.setup_menu()
        self.create_grid()

    def load_data(self):
        """Lädt die Daten aus der JSON-Datei oder initialisiert eine neue Struktur."""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                messagebox.showerror("Fehler", "Die Datendatei ist beschädigt. Eine neue wird erstellt.")

        # Initialisierung: Leeres Lager und leerer Log
        # Lagerstruktur: Liste von Zeilen, jede Zeile eine Liste von Plätzen.
        # Jeder Platz ist entweder None (leer) oder ein Dictionary mit Daten.
        grid = [[None for _ in range(COLS)] for _ in range(ROWS)]
        return {"grid": grid, "log": []}

    def save_data(self):
        """Speichert die aktuellen Daten in die JSON-Datei."""
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Fehler", f"Speichern fehlgeschlagen: {e}")

    def setup_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Datei", menu=file_menu)
        file_menu.add_command(label="Log anzeigen", command=self.show_log)
        file_menu.add_separator()
        file_menu.add_command(label="Beenden", command=self.root.quit)

    def create_grid(self):
        # Frame für das Gitter
        grid_frame = tk.Frame(self.root, padx=10, pady=10)
        grid_frame.pack()

        self.buttons = [[None for _ in range(COLS)] for _ in range(ROWS)]

        for r in range(ROWS):
            for c in range(COLS):
                btn = tk.Button(grid_frame, width=20, height=5, command=lambda r=r, c=c: self.on_slot_click(r, c))
                btn.grid(row=r, column=c, padx=5, pady=5)
                self.buttons[r][c] = btn

        self.refresh_grid()

    def refresh_grid(self):
        """Aktualisiert die Beschriftung und Farbe der Buttons basierend auf den Daten."""
        for r in range(ROWS):
            for c in range(COLS):
                slot_data = self.data["grid"][r][c]
                btn = self.buttons[r][c]

                if slot_data is None:
                    # Leer
                    btn.config(text=f"Ebene {r+1}, Platz {c+1}\nLEER", bg="lightgrey")
                else:
                    # Belegt
                    btn.config(text=f"REIFEN HIER\n{slot_data.get('Kunde', '')}", bg="lightgreen")

    def add_log(self, action, details):
        """Fügt einen Eintrag zum Log hinzu."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] {action}: {details}"
        self.data["log"].append(entry)
        # Log wird beim nächsten save_data mitgespeichert

    def on_slot_click(self, row, col):
        slot_data = self.data["grid"][row][col]

        if slot_data is None:
            self.open_input_dialog(row, col)
        else:
            self.open_details_dialog(row, col, slot_data)

    def open_input_dialog(self, row, col, existing_data=None):
        """Öffnet ein Fenster zur Eingabe oder Bearbeitung von Daten."""
        dialog = Toplevel(self.root)
        title = "Reifen einlagern" if existing_data is None else "Daten bearbeiten"
        dialog.title(f"{title} (Ebene {row+1}, Platz {col+1})")

        fields = ["Kunde", "Reifen-Typ", "Fahrzeug", "Kennzeichen"]
        entries = {}

        for i, field in enumerate(fields):
            tk.Label(dialog, text=field).grid(row=i, column=0, padx=10, pady=5, sticky="e")
            entry = tk.Entry(dialog, width=30)
            entry.grid(row=i, column=1, padx=10, pady=5)
            entries[field] = entry

            if existing_data:
                entry.insert(0, existing_data.get(field, ""))

        def save():
            new_data = {}
            for field, entry in entries.items():
                value = entry.get().strip()
                if not value:
                    messagebox.showwarning("Fehlende Daten", f"Bitte füllen Sie das Feld '{field}' aus.", parent=dialog)
                    return
                new_data[field] = value

            # Speichern
            self.data["grid"][row][col] = new_data

            if existing_data:
                self.add_log("BEARBEITET", f"Ebene {row+1}, Platz {col+1} - Kunde: {new_data['Kunde']}")
            else:
                self.add_log("EINLAGERUNG", f"Ebene {row+1}, Platz {col+1} - Kunde: {new_data['Kunde']}")

            self.save_data()
            self.refresh_grid()
            dialog.destroy()

        tk.Button(dialog, text="Speichern", command=save, bg="green", fg="white").grid(row=len(fields), column=0, columnspan=2, pady=10)

    def open_details_dialog(self, row, col, slot_data):
        """Öffnet ein Fenster mit Details und Optionen zum Bearbeiten oder Auslagern."""
        dialog = Toplevel(self.root)
        dialog.title(f"Details (Ebene {row+1}, Platz {col+1})")

        info_text = f"Kunde: {slot_data.get('Kunde', '-')}\n" \
                    f"Reifen-Typ: {slot_data.get('Reifen-Typ', '-')}\n" \
                    f"Fahrzeug: {slot_data.get('Fahrzeug', '-')}\n" \
                    f"Kennzeichen: {slot_data.get('Kennzeichen', '-')}"

        tk.Label(dialog, text=info_text, justify="left", padx=20, pady=20).pack()

        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=10)

        def edit():
            dialog.destroy()
            self.open_input_dialog(row, col, existing_data=slot_data)

        def remove():
            if messagebox.askyesno("Auslagern", "Möchten Sie diese Reifen wirklich auslagern?"):
                self.data["grid"][row][col] = None
                self.add_log("AUSLAGERUNG", f"Ebene {row+1}, Platz {col+1} - Kunde: {slot_data.get('Kunde')}")
                self.save_data()
                self.refresh_grid()
                dialog.destroy()

        tk.Button(btn_frame, text="Bearbeiten", command=edit).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Auslagern", command=remove, bg="red", fg="white").pack(side="left", padx=10)

    def show_log(self):
        """Zeigt das Log in einem neuen Fenster an."""
        log_window = Toplevel(self.root)
        log_window.title("Logbuch")
        log_window.geometry("600x400")

        text_area = tk.Text(log_window, wrap="word")
        text_area.pack(expand=True, fill="both", padx=10, pady=10)

        # Scrollbar hinzufügen
        scrollbar = tk.Scrollbar(text_area)
        scrollbar.pack(side="right", fill="y")
        text_area.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=text_area.yview)

        if not self.data["log"]:
            text_area.insert("1.0", "Keine Einträge vorhanden.")
        else:
            for entry in reversed(self.data["log"]):
                text_area.insert("end", entry + "\n")

        text_area.config(state="disabled") # Schreibgeschützt

if __name__ == "__main__":
    root = tk.Tk()
    app = ReifenLagerApp(root)
    root.mainloop()
