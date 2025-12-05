import flet as ft
import time

def main(page: ft.Page):
    page.title = "Debug Dialog"

    def open_dialog(e):
        print("Click registered")
        dlg = ft.AlertDialog(
            title=ft.Text("Test Dialog"),
            content=ft.Text("This is a test dialog."),
            actions=[
                ft.TextButton("Close", on_click=lambda e: close_dialog(dlg))
            ]
        )
        try:
            page.dialog = dlg
            dlg.open = True
            page.update()
            print("Dialog opened logic executed")
        except Exception as ex:
            print(f"Error opening dialog: {ex}")

    def close_dialog(dlg):
        dlg.open = False
        page.update()

    # Mimic the structure: Page -> View -> GridView -> Container -> OnClick

    # Create a grid of buttons
    grid = ft.GridView(
        expand=True,
        runs_count=5,
        max_extent=120,
        child_aspect_ratio=1.0,
        spacing=10,
        run_spacing=10,
    )

    for i in range(5):
        btn = ft.Container(
            content=ft.Text(f"Item {i}"),
            bgcolor="blue",
            alignment=ft.alignment.center,
            ink=True,
            on_click=open_dialog
        )
        grid.controls.append(btn)

    def route_change(route):
        page.views.clear()

        view = ft.View(
            "/",
            controls=[
                ft.Text("Debug View"),
                grid
            ]
        )
        page.views.append(view)
        page.update()

    page.on_route_change = route_change
    page.go("/")

if __name__ == "__main__":
    ft.app(target=main)
