import csv
from operator import itemgetter, attrgetter
from collections import namedtuple, defaultdict, OrderedDict
from .core import *
from io import StringIO
from ast import Name
from pathlib import Path


SAFE_ALARM = 1
EMGC_ALARM = 2
DOOROPEN_ALARM = 3
AIR_ALARM = 4
STEPTIMEOUT_ALARM = 5
TIMEOUT_ALARM = 6
SERVO_ALARM = 7
MOTOR_ALARM = 8
INVERTER_ALARM = 9
ORIGIN_ALARM = 10
POSITION_ALARM = 11
MISMATCH_ALARM = 12
INTERLOCK_ALARM = 13
DATA_ALARM = 14
ECS_ALARM = 15


class AlarmItem:
    def __init__(self):
        pass

    def set_node(self, node, unit):
        assert isinstance(node.exc, Name)
        dev = unit.lookup_value(node.exc.id)
        dev = str(dev)
        # 10000번 이후를 사용하더라도 길이를 맞추기 위해
        # 주소부가 5자리가 안되면 '0'을 추가한다.
        if len(dev) == 5:
            dev = dev[:1] + '0' + dev[1:]
        self.device = dev

        self.zone = ''
        self.unit = ''
        if isinstance(unit, FaPart):
            self.zone = unit.qualname()
        elif unit.parent:
            self.zone = unit.parent.qualname()
            self.unit = unit.name
        if not self.zone:
            self.zone = 'Main'

        self.text = ''
        if isinstance(node.cause, ast.Str):
            self.style = '이상'
            self.kind = node.cause.s
            print(self.zone, self.unit, self.style, '를 튜플 형태로 바꿔야 합니다.')
        elif isinstance(node.cause, ast.Tuple):
            self.style = node.cause.elts[0].s
            self.kind = node.cause.elts[1].s
            if len(node.cause.elts) > 2:
                self.text = node.cause.elts[2].s

        if self.kind.startswith('(:X)'):
            self.kind = self.kind[4:]
            self.nosound = 1
        else:
            self.nosound = 0

        return self

    def set_exc_cause(self, unit, exc, cause):
        '''
        `exc`: FySymbolValue 알람 디바이스 
        '''
        dev = exc.value
        dev = str(dev)
        # 10000번 이후를 사용하더라도 길이를 맞추기 위해
        # 주소부가 5자리가 안되면 '0'을 추가한다.
        if len(dev) == 5:
            dev = dev[:1] + '0' + dev[1:]
        self.device = dev

        self.zone = ''
        self.unit = ''
        if isinstance(unit, FaBasePart):
            self.zone = unit.qualname()
        elif unit.parent:
            self.zone = unit.parent.qualname()
            self.unit = unit.name
        if not self.zone:
            self.zone = 'Main'

        self.text = ''
        if isinstance(cause, str):
            self.style = '이상'
            self.kind = cause
            print(self.zone, self.unit, self.style, '를 튜플 형태로 바꿔야 합니다.')
        elif isinstance(cause, tuple):
            self.style = cause[0]
            self.kind = cause[1]
            if len(cause) > 2:
                self.text = cause[2]

        if self.kind.startswith('(:X)'):
            self.kind = self.kind[4:]
            self.nosound = 1
        else:
            self.nosound = 0

        return self

    def get_row(self):
        return [self.device, self.zone, self.unit, self.style, self.kind, self.text, self.nosound]

    def set_row(self, row):
        self.device = row[0]
        self.zone = row[1]
        self.unit = row[2]
        self.style = row[3]
        self.kind = row[4]
        self.text = row[5]
        self.nosound = int(row[6])
        return self

    def get_code(self, db):
        if self.style == '배너':  # 구간에서 배너는 뺀다.
            구간 = 0
        else:
            구간 = db.get_zoneno(self.zone) * 0x100
        로그 = int(self.style != '배너') * 0x80  # 스캔시 알람으로 처리된다.
        이상 = int(self.style == '이상') * 0x40  # 보고를 위한 중/경 구분에 사용된다.
        무음 = int(self.nosound) * 0x20 # 무음
        if self.style == '배너':  # 분류에서 배너는 뺀다.
            분류 = 0
        else:
            분류 = db.get_kindno(self.style, self.kind)
        return 구간 + 로그 + 이상 + 무음 + 분류

    def __str__(self):
        return '{}'.format(self.get_row())


class AlarmDB(list):
    _zoneno_ = 0
    _kindno_ = 0

    def __init__(self):
        super().__init__()
        self.zoneinfo = OrderedDict()
        self.kindinfo = OrderedDict()
        self.kind_style = {}
        self.devices = {}

    def get_zoneno(self, name):
        if name not in self.zoneinfo:
            self.zoneinfo[name] = AlarmDB._zoneno_
            AlarmDB._zoneno_ += 1
        return self.zoneinfo[name]

    def get_kindno(self, style, kind):
        if kind not in self.kindinfo:
            self.kindinfo[kind] = AlarmDB._kindno_
            AlarmDB._kindno_ += 1
        self.kind_style[kind] = style
        return self.kindinfo[kind]

    def save(self, path):
        with open(path, 'w', encoding='utf-8-sig', newline='') as fp:
            w = csv.writer(fp)

            if len(self) > 0:
                last = int(self[-1].device[1:])
            else:
                last = 10000

            # 분류 정보를 저장한다.
            w.writerow(['정보코드'])
            for i in range(10000, last + 1, 10):
                #===================================================
                # 코드를 5자리 수로 변경.
                #   row = ["M{:04d}".format(i)]
                #   for j in range(i, i + 10):
                #    device = "M{:d}".format(j)
                #===================================================
                row = ["M{:05d}".format(i)] #
                for j in range(i, i + 10):
                    device = "M{:05d}".format(j)
                    if device in self.devices:
                        code = self.devices[device].get_code(self)
                        row.append('{}'.format(code))
                    else:
                        row.append(0)
                w.writerow(row)

            # 분류 정보를 저장한다.
            w.writerow(['분류'])
            for k, v in self.kindinfo.items():
                w.writerow([k, v])

            # 구간 정보를 저장한다.
            w.writerow(['구간'])
            for k, v in self.zoneinfo.items():
                w.writerow([k, v])

            # 전체 알람리스트를 저장한다.
            w.writerow(['알람'])
            for i in self:
                w.writerow(i.get_row())

    def load(self, path):
        if not os.path.exists(path):
            return

        with open(path, 'r', encoding='utf-8-sig') as fp:
            r = csv.reader(fp)

            # 분류 표식을 찾는다.
            for row in r:
                if len(row) == 1 and row[0] == '분류':
                    break

            # 구간 표식까지 분류를 읽는다.
            for row in r:
                if len(row) >= 2:
                    self.kindinfo[row[0]] = int(row[1])
                if len(row) == 1 and row[0] == '구간':
                    break
            if self.kindinfo:
                AlarmDB._kindno_ = max(self.kindinfo.values()) + 1

            # 알람 표식까지 구간을 읽는다.
            for row in r:
                if len(row) >= 2:
                    self.zoneinfo[row[0]] = int(row[1])
                if len(row) == 1 and row[0] == '알람':
                    break
            if self.zoneinfo:
                AlarmDB._zoneno_ = max(self.zoneinfo.values()) + 1

            # 전체 알람 리스트를 읽는다.
            for row in r:
                item = AlarmItem().set_row(row)
                self.append(item)
                self.devices[item.device] = item

    def analyze(self, line):
        # 알람을 분류한다.
        #for i, (node, unit) in enumerate(self):
        #    item = AlarmItem().set_node(node, unit)
        for i, (unit, exc, cause) in enumerate(self):
            item = AlarmItem().set_exc_cause(unit, exc, cause)
            item.get_code(self)
            self[i] = item
            self.devices[item.device] = item

        # 분류를 배너로 추가한다.
        for k, v in self.kindinfo.items():
            #===================================================================
            # 기존알람영역
            #device = 'M{}'.format(8000 + v)
            #===================================================================
            #===================================================================
            #알람 10000 번 이후 사용 시
            device = 'M{:05d}'.format(10000 + v)
            #===================================================================

            # 분류에 대해 코멘트를 추가한다.
            line.total_comments.append([device, '알람분류' + k])

            # 새로운 배너를 만든다.
            item = AlarmItem()
            item.device = device
            item.zone = 'Main'
            item.unit = ''
            item.style = '배너'
            item.kind = self.kind_style.get(k, '이상')
            item.text = k
            item.nosound = 0
            self.append(item)

        # device 기준으로 정렬한다.
        self.sort(key=attrgetter('device'))

    def write_alarmcode(self, path, line):
        # from .line import output_il_codes
        from .build import output_il_logic_to_melsec

        comments = line.total_comments

        il = StringIO()
        il.write('LD SM402\n')
        il.write('    CALL P96\n')
        il.write('FEND\n')
        il.write('P96\n')
        if len(self) > 0:
            last = int(self[-1].device[1:])
        else:
            last = 0
        for i in range(10000, last + 1, 10):
            il.write(f'LD SM400\n')
            for j in range(i, i + 10):
                device = f'M{j:05d}'
                code_device = f'R{device[1:]}'
                if device in self.devices:
                    item = self.devices[device]
                    code = item.get_code(self)
                    #comment = comments[device]
                    comment = f'{device: <8}AlarmCode'
                    comments.append([code_device, comment])
                else:
                    code = 0
                code = f'H{code:04X}'
                il.write(f'    MOV {code}, {code_device}\n')
        il.write('RET\n')
        il.write('END\n')
        il.seek(0)

        # output_il_codes(path, il, Path(path).stem, line.plc)
        output_il_logic_to_melsec(path, il, Path(path).stem, line.plc)


class FaAlarmUnit(FaUnit):
    def emit_main(self, code):
        with code.target('alarm_sbrt'):
            super().emit_main(code)


class FaAlarmSystem(FaAlarmUnit):
    __pou_type__ = 'PROGRAM'
    __pou_name__ = 'ALARM'

    MaxAlarmCount = Variable('INT', 'K1000')
    AlarmReportNo = Variable('INT', 'K6000')
    AlarmInfo = Variable('INT', 'R10000')

    알람상태 = Variable('INT', 'D10090')
    알람발생 = Variable('BOOL', '알람상태[D0.0]')
    모두운전 = Variable('BOOL', '알람상태[D0.1]')
    모두정지 = Variable('BOOL', '알람상태[D0.2]')
    부분운전 = Variable('BOOL', '알람상태[D0.3]')
    무음알람 = Variable('BOOL', '알람상태[D0.4]')

    경알람발생 = 변수('BOOL', 'D10094.5')
    중알람발생 = 변수('BOOL', 'D10094.6')
    경알람발생중 = 변수('BOOL', 'D10094.7')
    중알람발생중 = 변수('BOOL', 'D10094.8')
    경알람지연 = Variable('BOOL', 'T26')
    중알람지연 = Variable('BOOL', 'T27')
        
    빨간색 = Variable('BOOL', 'y[0]')
    노란색 = Variable('BOOL', 'y[1]')
    푸른색 = Variable('BOOL', 'y[2]')
    타워램프부저 = Variable('BOOL', 'y[3]')
    부저 = Variable('BOOL', 'y[4]')
    #부저2 = Variable('BOOL', 'y[5]')
    #부저3 = Variable('BOOL', 'y[6]')
    #부저4 = Variable('BOOL', 'y[7]')

    class Main(FaAlarmUnit):
        Sbrt = Variable('P', 'P90')

        @logic()
        def emit_control0(self, code):
            Sbrt
            if FirstScan:
                call(SetupInfo.Sbrt)
            if true:
                call(Take.Sbrt)
                call(Generate.Sbrt)

        @logic()
        def emit_control1(self, code):
            if false:
                out(Scan.무음알람)

        @logic()
        def emit_control2(self, code):
            if true:
                if true : 
                    rst(경알람발생)
                    rst(중알람발생)
                call(Scan.Sbrt)
                call(Display.Sbrt)
                if 경알람발생 :set(경알람발생중)
                if 중알람발생 :set(중알람발생중)
                if not 경알람발생 :out(경알람지연 ,10 )
                if not 중알람발생 :out(중알람지연 ,10 )
                if  경알람지연 :rst(경알람발생중)
                if  중알람지연 :rst(중알람발생중)
            ret()

        def emit_control(self, code):
            self.emit_control0(code)
            #self.emit_control1(code)
            self.emit_control2(code)


    class Scan(FaAlarmUnit):
        Sbrt = Variable('P', 'P91')

        AlarmCount = Variable('INT', 'D10000')
        ScanIndex = Variable('INT', 'D10001')
        ZoneWord = Variable('INT', 'D10002')
        ZoneBit = Variable('INT', 'D10003')
        분류수집 = Variable('INT', 'D10004', 2)

        # 무음알람 확인을 위한 수집코드 추가.
        구간최종 = Variable('INT', 'D10010', 20)
        구간수집 = Variable('INT', 'D10030', 20)

        구간알람분류 = Variable('INT', 'D10050', 20)
        구간알람수집 = Variable('INT', 'D10070', 20)
        분류최종 = Variable('DINT', 'K8M10000')

        분류코드 = Variable('BOOL', 'Y460', 5)
        무음 = Variable('BOOL', 'Y465')
        중알람 = Variable('BOOL', 'Y466')
        로그 = Variable('BOOL', 'Y467')
        구간코드 = Variable('BOOL', 'Y468', 8)
        알람정보 = Variable('*INT', '분류코드[K4Y0]')

        현재알람 = Variable('*BOOL', 'M10000')
        직전알람 = Variable('BOOL', 'L10000')
        부저요청 = Variable('BOOL', 'D10093.0')
        경알람발생 = 변수('BOOL', 'D10094.5')
        중알람발생 = 변수('BOOL', 'D10094.6')
        경알람발생중 = 변수('BOOL', 'D10094.7')
        중알람발생중 = 변수('BOOL', 'D10094.8')
        경알람지연 = Variable('BOOL', 'T26')
        중알람지연 = Variable('BOOL', 'T27')
        @logic()
        def emit_control(self, code):
            Sbrt
            if ScanIndex < 0 or ScanIndex >= MaxAlarmCount:
                wand(H0E, 알람상태)  # 운전상태는 남기고 나머지는 지운다.

                if AlarmCount != 0:
                    if 부저요청:
                        set(알람발생)
                    if not 부저요청:
                        set(무음알람)
                if true:
                    rst(부저요청)
                    mov(0, AlarmCount)
                    mov(0, ScanIndex)
                    dmov(분류수집, 분류최종)
                    bmov(구간수집, 구간최종, 20)
                    bmov(구간알람수집, 구간알람분류, 20)
                #if 보통깜빡이:
                #    bmov(구간수집, 구간최종, 20)
                #if not 보통깜빡이:
                #    fmov(0, 구간최종, 20)
                if true:
                    dmov(0, 분류수집)
                    fmov(0, 구간수집, 20)
                    # 무음알람을 위한 추가코드 (알람별 분리)
                    fmov(0, 구간알람수집, 20)

            if true:
                mov(ScanIndex, z2)

            'for', 100
            if true:
                mov(AlarmInfo[Z2], 알람정보)
            #if 현재알람[Z2]:
            #    if 로그:
            #        add(1, AlarmCount)
            #        if not 무음:
            #            set(부저요청)
            #        # 구간에 해당하는 비트를 켠다.
            #        div(구간코드[K2Y0], H10, ZoneWord)
            #        mov(ZoneWord, Z0)
            #        bset(구간수집[Z0], ZoneBit)
            #        # 로그형태인 경우 분류코드에 해당하는 비트를 켠다.
            #        if not 분류코드[4]:
            #            bset(분류수집[0], 분류코드[K1Y0])
            #        if 분류코드[4

            #======================================================================================
            # 구간별 무음알람에 대한 황색램프 On/Off
            #======================================================================================
            if 현재알람[Z2]:
                if 로그:
                    add(1, AlarmCount)
                    # 구간에 해당하는 비트를 켠다.
                    div(구간코드[K2Y0], H10, ZoneWord)
                    mov(ZoneWord, Z0)

                    # 무음알람영역이 아니면 부저요청을 한다.
                    if not 무음:
                        set(부저요청)
                        bset(구간알람수집[Z0], 0) # 무음이 아닌 알람은 14번째 비트 사용

                    # 구간 별 무음 알람 발생여부를 확인 한다.
                    if 무음:
                        bset(구간알람수집[Z0], 1) # 무음 알람일 경우 15번째 비트 사용
                    bset(구간수집[Z0], ZoneBit)
                    # 로그형태인 경우 분류코드에 해당하는 비트를 켠다.
                    if not 분류코드[4]:
                        bset(분류수집[0], 분류코드[K1Y0])
                    if 분류코드[4]:
                        bset(분류수집[1], 분류코드[K1Y0])
            if 현재알람[Z2] :
                if 중알람:
                    set(중알람발생)
                if not 중알람:
                    set(경알람발생)
            
            if 로그 and 중알람:

                if not 직전알람[Z2] and 현재알람[Z2]:
                    call(Append.Sbrt, Z2, 1)
                if 직전알람[Z2] and not 현재알람[Z2]:
                    call(Append.Sbrt, Z2, 0)
            if 현재알람[Z2]:
                out(직전알람[Z2])
            if true:
                inc(Z2)
            next()

            if true:
                mov(Z2, ScanIndex)
            ret()

    class Append(FaAlarmUnit):
        Sbrt = Variable('P', 'P92')

        AlarmCode = Variable('SINT', 'D10091')
        Queue = Variable('SINT', 'D10200')

        HeavyAlarmCode = Variable('SINT', 'D10092')
        HeavyQueue = Variable('SINT', 'D10300')

        @logic()
        def emit_control(self, code):
            Sbrt
            #if not FD1[[1]]:
            #    add(FD0, AlarmReportNo, AlarmCode)
            #    if not FD1[[0]]:
            #        wor(H8000, AlarmCode)
            ##if FD1[[1]]:
            ##    mov(FD0, AlarmCode)
            #if Queue < K199:
            #    fifw(AlarmCode, Queue)
            
            # Heavy Alarm (비상정지) 을 확인한다.
            if K1Y460 ==2:
                out(DummyBit00)
            if not DummyBit00:
                if FD1 == 1:
                    add(FD0, AlarmReportNo, AlarmCode)
                    if Queue < 1:
                        fifw(AlarmCode, Queue)
                if FD1 == 0:
                    if Queue >= K1:
                        fifr(AlarmCode, Queue)
            if DummyBit00:
                if FD1 == 1:
                    add(FD0, AlarmReportNo, HeavyAlarmCode)
                    if HeavyQueue < 1:
                        fifw(HeavyAlarmCode, HeavyQueue)
                if FD1 == 0:
                    if HeavyQueue >= K1:
                        fifr(HeavyAlarmCode, HeavyQueue)
            ret()

    class Display(FaAlarmUnit):
        Sbrt = Variable('P', 'P94')

        @logic()
        def emit_control(self, code):
            Sbrt
            if 라인.모두운전:
                out(모두운전)
            if 라인.모두정지:
                out(모두정지)
            if not 모두운전 and not 모두정지:
                out(부분운전)

            if (알람발생 and not 무음알람 and 보통깜빡이) or (모두정지):
                out(빨간색)
            if (가상운전 and 빠른깜빡이) or (not 가상운전 and 무음알람 and 보통깜빡이 and false):
                out(노란색)
            if 모두운전 or (부분운전 and 보통깜빡이):
                out(푸른색)

            if not 알람발생 and not 부저정지유지:
                rst(부저정지)
            if 알람발생 and not 무음알람 and not 부저정지:
                out(부저)
            ret()

    class Take(FaAlarmUnit):
        Sbrt = Variable('P', 'P97')

        @logic()
        def emit_control(self, code):
            Sbrt
            ret()

    class Generate(FaAlarmUnit):
        Sbrt = Variable('P', 'P98')

        @logic()
        def emit_control(self, code):

            Sbrt
            if 긴에러리셋 : bkrst(M10100, 2000)
            collector('alarm')
            #if A열선택:
            #    BKRST('M8040', 45 ) # 2015년 04월29일_A열 선택 시 YCB0 구간에 대한 알람내역을 리셋.
            #if not A열선택:
            #    BKRST('M9281', 3) # 2015년 05월05일_B열 선택 시 JB7 NG 상승/하강 에 대한 알람내역을 리셋.
            #    BKRST('M9327', 6) # 2015년 05월05일_B열 선택 시 JB7 리프터 리니어-2 구간에 대한 알람내역을 리셋.
            ret()

    class SetupInfo(FaAlarmUnit):
        Sbrt = Variable('P', 'P99')

        @logic()
        def emit_control(self, code):
            Sbrt
            if false:
                fmov(0, AlarmInfo, 2000)
            ret()
            
# 호환을 위해
class AlarmSystem(FaAlarmSystem):
    Main = FaAlarmSystem.Main()
    Scan = FaAlarmSystem.Scan()
    Append = FaAlarmSystem.Append()
    Display = FaAlarmSystem.Display()
    Take = FaAlarmSystem.Take()
    Generate = FaAlarmSystem.Generate()
    SetupInfo = FaAlarmSystem.SetupInfo()


'''
"Module(body=[For(target=Name(id='i', ctx=Store()), iter=Name(id='D100', "
'ctx=Load()), body=[Pass()], orelse=[])])'
'''