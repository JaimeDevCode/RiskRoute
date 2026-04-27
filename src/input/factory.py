import sys

from src.input.base import FileInputProvider
from src.input.cli_input import CliFileInput
from src.input.dialog_input import DialogFileInput


class FileInputFactory:
    @staticmethod
    def create() -> FileInputProvider:
        if len(sys.argv) >= 2:
            return CliFileInput(sys.argv)
        return DialogFileInput()
