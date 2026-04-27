import tkinter as tk
from tkinter import filedialog

from src.input.base import FileInputProvider


class DialogFileInput(FileInputProvider):
    def get_path(self) -> str | None:
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        path = filedialog.askopenfilename(
            title="Seleccionar archivo GPX",
            filetypes=[("Archivos GPX", "*.gpx"), ("Todos los archivos", "*.*")],
        )
        root.destroy()
        return path or None
