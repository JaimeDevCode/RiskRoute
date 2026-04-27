from abc import ABC, abstractmethod


class FileInputProvider(ABC):
    @abstractmethod
    def get_path(self) -> str | None:
        """Return the absolute path to a .gpx file, or None if the user cancelled."""
