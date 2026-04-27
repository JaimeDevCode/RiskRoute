from src.input.base import FileInputProvider


class CliFileInput(FileInputProvider):
    def __init__(self, args: list[str]) -> None:
        self._args = args

    def get_path(self) -> str | None:
        if len(self._args) < 2:
            return None
        path = self._args[1]
        if not path.lower().endswith(".gpx"):
            raise ValueError(f"El archivo debe tener extensión .gpx: '{path}'")
        return path
