import flet as ft
from main import TireStorageApp

if __name__ == "__main__":
    app = TireStorageApp()
    # Host 0.0.0.0 allows access from other devices on the network
    ft.app(target=app.main, view=ft.AppView.WEB_BROWSER, port=8550, host='0.0.0.0')
