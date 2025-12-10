from .core import *


class FaDataUnit(FaUnit):
    def emit_main(self, code):
        with code.target('data_sbrt'):
            return super().emit_main(code)


class AlarmSystem(FaAlarm):
    MaxAlarmCount = Variable('INT', 'K800')
    AlarmReportNo = Variable('INT', 'K6000')
    AlarmInfo = Variable('INT', 'R8000')

    알람상태 = Variable('INT', 'D8090')
    알람발생 = Variable('BOOL', '알람상태[D0.0]')
    모두운전 = Variable('BOOL', '알람상태[D0.1]')
    모두정지 = Variable('BOOL', '알람상태[D0.2]')
    부분운전 = Variable('BOOL', '알람상태[D0.3]')
    무음알람 = Variable('BOOL', '알람상태[D0.4]')

    빨간색 = Variable('BOOL', 'y[Y0]')
    노란색 = Variable('BOOL', 'y[Y1]')
    푸른색 = Variable('BOOL', 'y[Y2]')
    부저 = Variable('BOOL', 'y[Y3]')
    부저2 = Variable('BOOL', 'y[Y4]')
    부저3 = Variable('BOOL', 'y[Y5]')
    부저4 = Variable('BOOL', 'y[Y6]')

    class Main(FaAlarm):
        Sbrt = Variable('P', 'P90')

        @logic()
        def emit_control(self, code):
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
                call(Scan.Sbrt)
                call(Display.Sbrt)
            ret()

        def emit_main(self, code):
            code = super().emit_main(code)
            self.emit_control1(code)
            self.emit_control2(code)
            return code

    class Scan(FaAlarm):
        Sbrt = Variable('P', 'P91')

        AlarmCount = Variable('SINT', 'D8000')
        ScanIndex = Variable('SINT', 'D8001')
        AlarmZoneWord = Variable('SINT', 'D8002')
        AlarmZoneBit = Variable('SINT', 'D8003')
        ScanIndex = Variable('SINT', 'D8001')
        EvalAlarmLamp = Variable('SINT', 'D8004')
        AlarmZoneDisplay = Variable('SINT[]', 'D8010')
        AlarmZone = Variable('SINT[]', 'D8030')

        AlarmLamp = Variable('SINT', 'K4M8900')

        Alarm = Variable('BOOL[]', 'M8000')
        PreviousAlarm = Variable('BOOL[]', 'L8000')
        무음요청 = Variable('BOOL', 'D8093.0')

        @logic()
        def emit_control(self, code):
            Sbrt
            if ScanIndex < 0 or ScanIndex >= MaxAlarmCount:
                wand(H0E, 알람상태)
                if AlarmCount != 0:
                    set(알람발생)
                if AlarmCount == 1 and 무음요청:
                    set(무음알람)
                if true:
                    rst(무음요청)
                    mov(0, AlarmCount)
                    mov(0, ScanIndex)
                    mov(EvalAlarmLamp, AlarmLamp)
                    mov(0, EvalAlarmLamp)
                if 보통깜빡이:
                    bmov(AlarmZone, AlarmZoneDisplay, 20)
                if not 보통깜빡이:
                    fmov(0, AlarmZoneDisplay, 20)
                if true:
                    fmov(0, AlarmZone, 20)

            if true:
                mov(ScanIndex, z2)
            for_(100)
            if Alarm[Z2]:
                add(1, AlarmCount)
                mov(AlarmInfo[Z2], K4Y460)
                if true:
                    div(K2Y460, H10, AlarmZoneWord)
                    mov(AlarmZoneWord, Z0)
                    bset(AlarmZone[Z0], AlarmZoneBit)
                if true:
                    bset(EvalAlarmLamp, K2Y468)

            if not PreviousAlarm[Z2] and Alarm[Z2]:
                call(Append.Sbrt, Z2, 1)
            if PreviousAlarm[Z2] and not Alarm[Z2]:
                call(Append.Sbrt, Z2, 0)
            if Alarm[Z2]:
                out(PreviousAlarm[Z2])
            if true:
                inc(Z2)
            next()

            if true:
                mov(Z2, ScanIndex)
            ret()

    class Append(FaAlarm):
        Sbrt = Variable('P', 'P92')

        AlarmCode = Variable('SINT', 'D8091')
        Queue = Variable('SINT', 'D8200')

        @logic()
        def emit_control(self, code):
            Sbrt
            if not FD1[[1]]:
                add(FD0, AlarmReportNo, AlarmCode)
                if not FD1[[0]]:
                    wor(H8000, AlarmCode)
            #if FD1[[1]]:
            #    mov(FD0, AlarmCode)
            if Queue < K199:
                fifw(AlarmCode, Queue)
            ret()

    class Display(FaAlarm):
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

    class Take(FaAlarm):
        Sbrt = Variable('P', 'P97')

        @logic()
        def emit_control(self, code):
            Sbrt
            ret()

    class Generate(FaAlarm):
        Sbrt = Variable('P', 'P98')

        @logic()
        def emit_control(self, code):
            Sbrt
            collector(alarm)
            ret()

    class SetupInfo(FaAlarm):
        Sbrt = Variable('P', 'P99')

        @logic()
        def emit_control(self, code):
            Sbrt
            if false:
                fmov(0, AlarmInfo, 1000)
            ret()

    Main = Main()
    Scan = Scan()
    Append = Append()
    Display = Display()
    Take = Take()
    Generate = Generate()
    SetupInfo = SetupInfo()

'''
"Module(body=[For(target=Name(id='i', ctx=Store()), iter=Name(id='D100', "
'ctx=Load()), body=[Pass()], orelse=[])])'
'''