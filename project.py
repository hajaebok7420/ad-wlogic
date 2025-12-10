import sys
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
import csv
import logging

import toml

from .basics import safe_dir, nothing
from .symmngr import SymbolManager, SymbolTable, PRIMITIVE, get_by_qualname
from .core import FRAME, CODE, PROGRAM, PROJECT
from .alarm import AlarmDB
from .melsec.device import MelsecDeviceManager
from .melsec.converter import output_il, export_il, export_comments
from .touch import proface


logger = logging.getLogger(__name__)


def _query_program(module):
    for name, value in vars(module).items():
        if isinstance(value, type) and issubclass(value, PROGRAM):
            if value.__module__ == module.__name__:
                # 클래스명과 변수명의 구분을 위해 클래스명에 붙인 밑줄은 뺀다.
                if name.startswith("_"):
                    name = name[1:]
                return name, value
    return None, None


class ProjectOptions(dict):
    def get(self, key, default=None):
        if "." in key:  # qualname key
            try:
                return get_by_qualname(self, key)
            except KeyError:
                return default
        return super().get(key, default)


class Project(PROJECT):
    def __init__(self):
        self.owner = None
        self.name = ""
        self.options = ProjectOptions()

    def project_path(self, *args, is_dir=False):
        path = self.cmd_options.project_dir / Path(*args)
        safe_dir(path if is_dir else path.parent)
        return path

    def load_options(self):
        project_toml = self.project_path("project.toml")
        if project_toml.exists():
            options = toml.load(project_toml)
        else:
            options = {}
        self.options = ProjectOptions(options)

    def import_module(self, name, path):
        spec = spec_from_file_location(name, path)
        module = module_from_spec(spec)
        module.__project__ = self
        sys.modules[name] = module
        spec.loader.exec_module(module)
        return module

    def import_data(self, name, path):
        module = self.import_module(name, path)
        if not hasattr(module, 'VAR'):
            raise SyntaxError(f'VAR 클래스가 정의되지 않았습니다: {name}')
        if not hasattr(module.VAR, 'MAPPING'):
            raise SyntaxError(f'VAR 클래스에 MAPPING 함수가 정의되지 않았습니다: {name}')
        module.VAR.MAPPING(self.symmngr)

    def set_default_symbols(self):
        pass

    def init_symbol_manager(self):
        devmngr = MelsecDeviceManager()
        self.symmngr = SymbolManager(devmngr, project=self)
        devmngr.set_default_segments(self.symmngr.set_segment)

        self.set_default_symbols()
        for name in self.options.get("data", []):
            self.import_data(name, self.project_path("data", f"{name}.py"))
        # 전역 할당은 매번 다시하므로 캐시를 지운다.
        self.symmngr.reset_cache(True)

    def load_symbols(self, filename="symbols.toml"):
        symbols_path = self.project_path("output", "il", filename)
        if symbols_path.exists():
            with open(symbols_path, "r", encoding="utf-8") as f:
                symbols_data = f.read()
            self.symmngr.loads_cache(symbols_data,
                remap = self.cmd_options.remap,
                reset_alarm = self.cmd_options.reset_alarm
            )

    def save_symbols(self, filename="symbols.toml"):
        symbols_data = self.symmngr.dumps_cache()
        symbols_path = self.project_path("output", "il", filename)
        with open(symbols_path, "w", encoding="utf-8") as f:
            f.write(symbols_data)

    def save_assign_symbols(self, filename="assign_symbols.toml"):
        symbols_data = self.symmngr.dumps_assign_cache()
        symbols_path = self.project_path("output", "il", filename)
        with open(symbols_path, "w", encoding="utf-8") as f:
            f.write(symbols_data)

    def import_pou(self, module_name, path):
        module = self.import_module(f"pou.{module_name}", path)
        program_name, program_class = _query_program(module)
        if program_class is None:
            raise SyntaxError(f'PROGRAM 클래스가 정의되지 않았습니다: {module_name}')
        return module, program_class(owner=self, name=program_name)

    def output_code(self, module_name, code):
        NAME = module_name.upper()
        il = output_il(code, project=self)
        il_output_path = self.project_path("output", "il", f"{NAME}.il")
        with open(il_output_path, "w", encoding="utf-8") as f:
            f.write(il.getvalue())
        il.seek(0)
        comments = export_il(il, NAME, project=self)
        return comments

    def build_programs(self):
        logger.debug("build programs")
        programs = SymbolTable()
        pous = SymbolTable()
        for module_name in self.options.get("pou", []):
            logger.debug(f"import pou {module_name!r}")
            module, program = self.import_pou(module_name, self.project_path("pou", f"{module_name}.py"))
            program.code = CODE(project=self)
            pous[program.name] = program
            programs[module_name] = program
            setattr(module, "POU", pous)  # 프로그램간 참조를 위해

        for event in ("INIT_VAR", "INIT", "MAPPING", "LINK", "INTERLOCK", "EMIT"):
            logger.info(f"event {event}")
            for module_name, program in programs.items():
                logger.debug(f"{event} {module_name!r} program")
                code = program.code
                check_frame_level = len(code.frame_stack)
                code.frame_push(FRAME(program, {}))
                program.dispatch(code, event)
                code.frame_pop()
                assert len(code.frame_stack) == check_frame_level

        self.alarms = alarms = []
        for module_name, program in programs.items():
            alarms.extend(program.code.alarms)
        self.alarmdb = alarmdb = AlarmDB()
        alarmdb.analyze(self, alarms)
        alarm_program = programs.get("alarm", None)
        if alarm_program is not None:
            alarm_program.ALARM(alarm_program.code, alarmdb)

        self.comments = comments = {}
        for module_name, program in programs.items():
            logger.info(f"output code {module_name!r}")
            _comments = self.output_code(module_name, program.code)
            comments.update(_comments)

    def _symtbl_to_comments(self):
        comments = []
        for qualname, symbol in self.symmngr.symtbl.isymbols():
            if not isinstance(symbol, PRIMITIVE):
                breakpoint()
                raise TypeError()
            device = str(symbol.to_device())
            comments.append((device, qualname))
        return comments

    def output_comments(self):
        logger.info("output comments")
        comments = list(self.comments.items())
        export_comments(comments, "COMMENT", project=self)

    def output_touch_alarms(self):
        logger.info("output touch alarms")
        log_warning = self.options.get("proface.log_warning", False)
        alarm = proface.Alarm(self.alarmdb, log_warning)
        base_path = self.project_path("AlarmBase.csv")
        output_path = self.project_path("output", "touch", "TouchAlarm.csv")
        alarm.write(base_path, output_path)

    def build(self, args):
        self.cmd_options = args
        self.load_options()
        self.init_symbol_manager()
        self.load_symbols()
        self.build_programs()
        self.output_comments()
        self.output_touch_alarms()
        self.save_symbols()
        if self.cmd_options.output_global:
            self.save_assign_symbols()
