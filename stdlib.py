from .corex import FaUnitEx, build_program


class StdLib_MainSystem(FaUnitEx):
    def emit_control(self, code):
        self.emit_statement(code)
