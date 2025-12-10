import os
import argparse
import logging
from pathlib import Path
from io import StringIO
from tqdm import tqdm
from .part import *
from .alarm import AlarmDB
from .compiler import HyLogicCompiler, toIL
from .comment import align_comment, abbreviate_and_align_comment, ShortNameDB
from .core import FaObject, VariableAllocator, CommandLineOptions, options
from .utils import runtime_display
from .build import ILCompiler, output_logic_codes, LogicILGenerator, OldILCompiler, NotToInvCompiler
from .project import Project

logger = logging.getLogger(__name__)


def output_iolist(path, comments):
    X = {}
    Y = {}
    for comment in comments:
        if comment[0][0] in 'X':
            address = int(comment[0][1:], 16)
            X[address] = comment[1]

        if comment[0][0] == 'Y':
            address = int(comment[0][1:], 16)
            Y[address] = comment[1]

    with open(path, 'w', encoding='mbcs', newline='') as o:
        o.write('GP-Pro EX\n')
        o.write('File Type,Text Data\n')
        o.write('File Version,2,0\n')
        o.write('\n')

        x = []
        for address in range(0, 0x2000, 16):
            x.append('{}'.format(1000 + address // 16))
        o.write(','.join(x) + '\n')

        x = []
        for address in range(0, 0x2000, 16):
            x.append('I/O List {:04X}'.format(address))
        o.write(','.join(x) + '\n')

        for i in range(16):
            x = []
            for address in range(i, 0x2000, 16):
                x.append('X{:08X}>{}'.format(address, X.get(address, '')))
            o.write(','.join(x) + '\n')

        for i in range(16):
            x = []
            for address in range(i, 0x2000, 16):
                x.append('Y{:08X}>{}'.format(address, Y.get(address, '')))
            o.write(','.join(x) + '\n')


class CommentDB(list):
    def __init__(self):
        super().__init__()

    # def append(self, args):
    #     device, comment = args
    #     self[device] = comment

    # def extend(self, comments):
    #     for device, comment in comments:
    #         self[device] = comment

    # def __iter__(self):
    #     return iter(self.items())


class Project_wLogic(Project):
    def __init__(self):
        super().__init__()

    def _init(self, args):
        self.cmd_options = args
        self.load_options()
        self.init_symbol_manager()
        VariableAllocator.symmngr = self.symmngr
        self.load_symbols()

    def _fini(self):
        self.save_symbols()


class UnitCollector(dict[FaUnit, FaUnit]):
    def append(self, value: FaUnit):
        if value not in self:
            self[value] = value
        else:
            logger.error(f"중복된 유닛입니다: {value.name!r}")


class FaLine(FaBaseLine):
    def __init__(self, *args, name='Line', plc='unknown', **kwargs):
        super().__init__(*args, **kwargs)
        self.name = name
        self.plc = plc
        for i in range(10):
            setattr(self, 'temp{}'.format(i), Variable('INT', 'D{}'.format(140 + i)))
        self.objs = UnitCollector()
        self.alarms = AlarmDB()
        self.total_comments = CommentDB()

    def qualname(self):
        return ''

    def shortname(self):
        return ''

    def add_program(self, program):
        for name in dir(program):
            if name.startswith('__'):
                continue
            unit = getattr(program, name)
            if isinstance(unit, FaUnit):
                unit.emit()
                unit.render()

    def output_codes(self, path, main=None, sub=None):
        #output_codes(path, main, sub, path.stem, self.plc)
        options = dict(
            output_source_location = True,
            output_symbol_expression = True,
            output_include_comment = False)
        ilgen = LogicILGenerator(self.all_codes, options=options)
        output_logic_codes(ilgen, path, main, sub, path.stem, self.plc)

    def output_comments(self, path, comments):
        #if FaObject.__builder__.use_new_align_comment:
        if True:
            db = ShortNameDB(self.project_dir / 'shortname.txt')
            # RCPU는 1024까지 허용하므로 사실상 제한이 없다고 할 수 있다.
            # 따라서 limit가 정확하게 32로 명시된 경우에만 잘라낸다.
            if self.project.options.get("comment.limit") == 32:
                align_cmt = abbreviate_and_align_comment
            else:
                align_cmt = lambda x: x
        else:
            class DummyDB:
                def rename(self, name):
                    return name
            db = DummyDB()
            align_cmt = align_comment

        with open(path, 'w', encoding='utf-16', newline='') as f:
            o = csv.writer(f, delimiter='\t', quoting=csv.QUOTE_ALL)
            o.writerow([self.name])
            o.writerow(['Device Name', 'Comment'])
            for comment in comments:
                device, comment = comment
                if device[:1] == '%':
                    device = device[1:]
                comment = db.rename(comment)
                o.writerow([device, align_cmt(comment)])

    def add_alarm(self, alarm):
        self.alarms.append(alarm)

    def get_target(self, target):
        return self.all_codes.get(target + '_item')

    class AnalyzeCodeInfo:
        def __init__(self):
            self.totalsize = 0
            self.insideblocks = 0
            self.targets = set()
            self.units = set()
            self.mainunit = None
        def analyze_code(self, code):
            self.targets.add(code.target)
            unit = getattr(code, 'obj', None)
            if unit is not None:
                self.units.add(unit.qualname())
            for inst in code:
                if isinstance(inst, (FaCode, FaBoundCode)):
                    self.insideblocks += 1
                    self.analyze_code(inst)
                    self.targets.add(inst.target)
                else:
                    self.totalsize += 1
        def dump(self):
            return f'totalsize={self.totalsize} insideblocks={self.insideblocks} targets={self.targets} units={self.units}'

    def analyze_target(self, path, all_codes):
        with open(path, 'w', encoding='utf-8') as o:
            for target, codelist in all_codes.items():
                o.write(f'{"-"*80}\n')
                o.write(f'{target}\n')
                o.write(f'{"-"*80}\n')
                for code in codelist:
                    info = self.AnalyzeCodeInfo()
                    info.analyze_code(code)
                    if info.insideblocks > 0:
                        o.write('--> 내포 블록\n')
                    o.write(f'    {info.dump()}\n')


    def link(self, ex_units, dir=''):
        output_dir = Path(dir)

        # 유닛별 코드를 하나로 모두 모은다.
        code = FaCode()
        for obj in tqdm(self.objs.values(), desc='링크 중입니다....', bar_format=self.bar_format):
            obj.emit(code)  # 코드를 생성한다.
            self.total_comments.extend(obj.comments)

        for output_name, unit in ex_units:
                with code.target(output_name):
                    unit.emit_ex(code)

        # 코드를 프로그램별로 묶어서 내보낸다.
        codes = self.all_codes = FaCodes(ILCompiler().compile(code))

        # 코드를 프로그램별로 묶어서 내보낸다.
        # self.options = dict(
        #     output_source_location = True,
        #     output_symbol_expression = True,
        #     output_include_comment = False)
        print('코드 묶음', len(codes))
        # executor = ThreadPoolExecutor(3)
        self.ilgen = None
        # jobs = []
        for name in codes.targets:
            main, sub = codes.get_code(name)
            path = output_dir / (name.upper() + '.csv')

            print(f'    {name!r}')
            path = Path(dir) / (name.upper() + '.csv')
            self.output_codes(path, main, sub)

    def pou_link(self, ex_units, dir=''):
        output_dir = Path(dir)

        from .program_code import split_program_to_main_sub, scan_output_name

        def _create_code():
            return FaCode(unified_target=True)

        # 유닛별 코드를 PROGRAM 단위로 모은다.
        programs = {'LINE': _create_code()}
        explicit = self.options.get('explicit', True)
        if explicit:
            logger.info(f"explicit mode")
        for obj in tqdm(self.objs.values(), desc='링크 중입니다....', bar_format=self.bar_format):
            if not explicit:
                output_name = scan_output_name(obj, 'LINE')
                code = programs.setdefault(output_name, _create_code())
                obj.emit(code=code)  # 코드를 생성한다.
            elif getattr(obj, '__pou_type__', None) == 'PROGRAM':
                # PROGRAM으로 지정된 유닛에 대해서만 코드 방출 함수를 호출하므로
                # 함수에 생성할 코드를 명시적으로 일일이 기술해야 한다.
                # 대신 무엇을 생성할지 어떤 순서로 할지를 온전히 통제할 수 있다.
                emit = getattr(obj, 'EMIT', None)
                if emit is not None:
                    output_name = scan_output_name(obj, 'LINE')
                    code = programs.setdefault(output_name, _create_code())
                    emit(code=code)
            self.total_comments.extend(obj.comments)

        if not explicit:
            for output_name, unit in ex_units:
                code = programs.setdefault(output_name, _create_code())
                unit.emit_ex(code=code)

        self.all_codes = FaCodes()
        compiled_programs = {}
        for name, code in programs.items():
            compiled_program = FaCodes(ILCompiler().compile(code))
            compiled_programs[name] = compiled_program
            self.all_codes.update_codes(compiled_program)

        print('코드 묶음', len(self.all_codes))
        for name, compiled_program in compiled_programs.items():
            main, sub = split_program_to_main_sub(compiled_program)
            path = output_dir / (name.upper() + '.csv')
            print(f'    {name!r}')
            path = Path(dir) / (name.upper() + '.csv')
            self.output_codes(path, main, sub)

    def build_alarm(self, dir=''):
        self.alarms.analyze(self)

        alarm = proface.Alarm(self.alarms)
        base_path = self.project_dir / 'AlarmBase.csv'
        output_path = os.path.join(dir, 'TouchAlarm.csv')
        alarm.write(base_path, output_path)

        self.alarms.write_alarmcode(Path(dir) / 'ALARMCOD.csv', self)

        self.alarms.save(os.path.join(dir, 'alarm_info.csv'))

    def _build(self, ex_units, output):
        args = argparse.Namespace()
        args.project_dir = self.project_dir
        args.remap = False
        args.reset_alarm = False 
        self.project = Project_wLogic()
        self.project._init(args)

        self.alarms.load(os.path.join(output, 'alarm_info.csv'))
        self.alarms.clear()  # 읽은 알람은 지운다.

        for output_name, unit in ex_units:
            if unit.parent is None:
                unit.set_parent(lineunit)
            unit.__code_output__ = output_name

        print('유닛 객체를 수집 중입니다....', end='\r')
        with runtime_display('수집 시간'):
            self.register(self.objs)
        objs_amount = len(self.objs)
        print('총', objs_amount, '개의 유닛이 있습니다.')

        self.bar_format = '{desc}: {percentage:3.0f}% {n_fmt}/{total_fmt} {elapsed_s:.4f}'

        with runtime_display('컴파일 시간'):
            for unit in self.objs.values():
                unit.post_init()
            for unit in tqdm(self.objs.values(), desc='컴파일 중입니다....', bar_format=self.bar_format):
                unit.compile()
                #unit.comment()

        pou = self.options.get('pou', True)
        with runtime_display('링크 시간'):
            if pou:
                logger.info(f"POU mode")
                self.pou_link(ex_units, output)
            else:
                self.link(ex_units, output)

        self.build_alarm(output)

        # 코멘트를 내보낸다.
        with runtime_display('주석정렬 시간'):
            self.output_comments(os.path.join(output, 'COMMENT.csv'), self.total_comments)
        output_iolist(os.path.join(output, 'IOList.csv'), self.total_comments)

        # from .compiler import _devexpr_cache as cache
        # if cache is not None:
        #     cache.save()
        self.project._fini()

    def parser_argv(self, argv, options: CommandLineOptions) -> CommandLineOptions:
        for arg in argv:
            if arg.startswith("--"):
                key = arg.removeprefix('--')
                if key:
                    if key.startswith('no-'):
                        key = key.removeprefix('no-')
                        options[key] = False
                    else:
                        options[key] = True
        return options

    def build(self, ex_units, output):
        self.options = self.parser_argv(sys.argv[1:], options)
        level = logging.DEBUG if self.options.get('debug', False) else logging.INFO
        try:
            from rich.logging import RichHandler
            logging.basicConfig(level=level, format="%(message)s", datefmt="[%X]", handlers=[RichHandler()])
        except ImportError:
            logging.basicConfig(level=level)
        os.system('')  # VT100 on
        with runtime_display('전체 시간'):
            self._build(ex_units, output)


class QLine(FaLine, FaZone):
    __pou_type__ = 'PROGRAM'
    __pou_name__ = 'LINE'

    true = Variable('BOOL', 'SM400', local=False)
    false = Variable('BOOL', 'SM401', local=False)
    FirstScan = Variable('*BOOL', 'SM402')
    첫스캔 = 변수('BOOL', 'SM402')
    초시계00 = Variable('BOOL', 'SM409') # 0.01초
    초시계01 = Variable('BOOL', 'SM410') # 0.1초
    초시계02 = Variable('BOOL', 'SM411') # 0.2초
    초시계10 = Variable('BOOL', 'SM412') # 1초
    초시계20 = Variable('BOOL', 'SM413') # 2초

    dummy = 변수('BOOL', 'M0', local=False)
    temp = 변수('BOOL', 'M1', local=False)
    is_true = Variable('BOOL', 'M2', local=False)
    에러리셋 = 변수('BOOL', 'M3')
    긴에러리셋 = 변수('BOOL', 'M4')
    빠른깜빡이 = Variable('BOOL', 'M5')
    보통깜빡이 = Variable('BOOL', 'M6')
    느린깜빡이 = Variable('BOOL', 'M7')
    금지깜빡이 = Variable('BOOL', 'M8')
    동작금지깜빡이 = Variable('*BOOL', 'M8')

    제어전원확인 = 변수('BOOL', 'T0')
    에러리셋T = 변수('TIMER', 'T1')
    공급구간변경_T = 변수('TIMER', 'T3')
    저속 = Variable('INT', 'R1000')
    중속 = Variable('INT', 'R1002')
    고속 = Variable('INT', 'R1004')
    운전속도 = Variable('INT', 'R1006')

    #감지지연시간 = Variable('INT', 'R1020')
    #동작제한시간 = Variable('INT', 'R1021')
    #하강확인시간 = Variable('INT', 'R1022')
    #스텝제한시간 = Variable('INT', 'R1023')
    #
    #연속감지수량 = Variable('INT', 'R1025')
    #ECS_제한시간 = Variable('INT', 'R1026')
    #적재만배수량 = Variable('INT', 'R1027')
    #센서이상시간 = Variable('INT', 'R1028')
    #이동제한시간 = Variable('INT', 'R1029')
    #급전차단시간 = Variable('INT', 'R1030')
    #쿨링설정시간 = Variable('INT', 'R1031')
    #
    #진공On지연시간 = Variable('INT', 'R1032')
    #진공Off지연시간 = Variable('INT', 'R1033')
    #감속지연시간 = Variable('INT', 'R1034')
    #도착지연시간 = Variable('INT', 'R1035')
    #검사시간R = Variable('INT', 'R1070')
    #검사시간Y = Variable('INT', 'R1071')
    #검사시간G = Variable('INT', 'R1072')
    #AVC검사시간R = Variable('INT', 'R1080')
    #AVC검사시간Y = Variable('INT', 'R1081')
    #AVC검사시간G = Variable('INT', 'R1082')
    #YBJB검사시간R = Variable('INT', 'R1083')
    #YBJB검사시간Y = Variable('INT', 'R1084')
    #YBJB검사시간G = Variable('INT', 'R1085')
    #검사시간OQC = Variable('INT', 'R1086')
    #GTB검사시간R = Variable('INT', 'R1087')
    #GTB검사시간Y = Variable('INT', 'R1088')
    #GTB검사시간G = Variable('INT', 'R1089')
    #VAI검사시간R = Variable('INT', 'R1090')
    #VAI검사시간Y = Variable('INT', 'R1091')
    #VAI검사시간G = Variable('INT', 'R1092')
    #FT검사시간R = Variable('INT', 'R1093')
    #FT검사시간Y = Variable('INT', 'R1094')
    #FT검사시간G = Variable('INT', 'R1095')
    #OQC검사시간R = Variable('INT', 'R1096')
    #OQC검사시간Y = Variable('INT', 'R1097')
    #OQC검사시간G = Variable('INT', 'R1098')


    가상운전 = Variable('BOOL', 'L9')
    모두운전 = Variable('BOOL', 'M1000')
    모두정지 = Variable('BOOL', 'M1001')
    부저정지 = Variable('BOOL', 'M1007')
    EMO = Variable('BOOL', 'M1009')
    EMS = Variable('BOOL', 'M1008')
    부저정지유지 = Variable('BOOL', 'L1014')

    인버터_명령코드 = Variable('INT', 'D1170')
    인버터_인수값 = Variable('INT', 'D1171')
    인버터_응답코드 = Variable('INT', 'D1172')
    인버터_결과값 = Variable('INT', 'D1173')
    인버터_선택버튼 = Variable('DINT', 'D1176')
    인버터_선택램프 = Variable('DINT', 'D1178')
    배터리저전압 = Variable('BOOL', 'SM52')
    배터리알람 = Variable('ALARM')
    
    진공On지연시간 = Variable('INT', 'R1032')
    진공Off지연시간 = Variable('INT', 'R1033')
    감속지연시간 = Variable('INT', 'R1034')
    도착지연시간 = Variable('INT', 'R1035')
    배출지연시간 = Variable('INT', 'R1036')

    @logic
    def emit_시스템깜빡이(self, code):
        if 초시계02: out(빠른깜빡이)
        if 초시계10: out(보통깜빡이)
        if 초시계20: out(느린깜빡이)
        if 초시계20 and 초시계02: out(금지깜빡이)

    def emit_main(self, code):
        with code.target('main'):
            self.emit_시스템깜빡이(code)
        super().emit_main(code)
        if hasattr(self, 'emit_line_control'):
            with code.target('main'):
                self.emit_line_control(code)

        # DATA Program
        if hasattr(self, 'emit_data_control'):
            with code.target('data'):
                self.emit_data_control(code)

    def emit_alarm(self, code):
        super().emit_alarm(code)

        @inline
        def logic():
            if 배터리저전압:
                raise 배터리알람 from ('배너', '경고', 'CPU 배터리를 확인하십시요.')
        logic()

    def EMIT(self, code: CODE):
        super().EMIT(code)
