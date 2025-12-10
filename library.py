from .core import *


class FaLibraryUnit(FaUnit):
    def emit_main(self, code):
        with code.target('library'):
            super().emit_main(code)
