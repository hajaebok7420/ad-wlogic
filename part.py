from .core import *


class FaZone(FaPart):
    __pou_type__ = 'PROGRAM'

    운전준비 = Variable('BOOL', 'id[M0]')
    운전 = Variable('BOOL', 'id[M1]')
    정지 = Variable('BOOL', 'id[M2]')
    일시정지 = Variable('BOOL', 'id[M3]')
    운전준비요청 = Variable('BOOL', 'id[M4]')
    운전요청 = Variable('BOOL', 'id[M5]')
    정지요청 = Variable('BOOL', 'id[M6]')
    강제정지 = Variable('BOOL', 'id[M7]')
    비상요청 = Variable('BOOL', 'id[M8]')

    초기화 = Variable('BOOL', 'id[L0]')
    비상정지 = Variable('BOOL', 'id[L1]')
    수동금지 = Variable('BOOL', 'id[L2]')
    일시정지 = Variable('BOOL', 'id[L3]')
    리셋 = Variable('BOOL', 'id[L4]')

    준비조건2 = Variable('BOOL', 'id[L5]')
    운전요구 = Variable('BOOL', 'id[L6]')

    비상조건 = Variable('BOOL', 'id[L7]')
    준비조건 = Variable('BOOL', 'id[L8]')
    정지조건 = Variable('BOOL', 'id[L9]')

    준비스텝수 = Variable('INT', 'id[D0]')
    실행스텝수 = Variable('INT', 'id[D1]')

    버튼 = Variable('BITS', 'id[R0]')
    램프 = Variable('BITS', 'id[R1]')

    운전준비버튼 = Variable('BOOL', 'id[R0.0]')
    운전버튼 = Variable('BOOL', 'id[R0.1]')
    정지버튼 = Variable('BOOL', 'id[R0.2]')
    일시정지버튼 = Variable('BOOL', 'id[R0.3]')

    운전준비램프 = Variable('BOOL', 'id[R1.0]')
    운전램프 = Variable('BOOL', 'id[R1.1]')
    정지램프 = Variable('BOOL', 'id[R1.2]')
    일시정지램프 = Variable('BOOL', 'id[R1.3]')

    강제정지타이머 = Variable('TIMER')

    #자동운전 = Variable('POINTER')
    자동운전 = Variable('P', 'id[P0]')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.구역 = self

    @logic
    def emit_운전준비_개별조건(self, code):
        if 준비스텝수 == 0:
            out(준비조건)
        #if 준비스텝수 != 0:
        #    rst(전체운전버튼)
        if p(운전준비요청):
            rst(준비조건)
            rst(운전요구)
        if true:
            mov(0, 준비스텝수)

    @logic
    def emit_정지_개별조건(self, code):
        if 실행스텝수 == 0:
            out(정지조건)
        if p(정지요청):
            rst(정지조건)
            rst(운전요구)
        if true:
            mov(0, 실행스텝수)

    @logic
    def emit_control(self, code):
        # 비상정지
        if 긴에러리셋:
            rst(비상정지)
        if 비상요청 or EMO or EMS :
            set(비상정지)
            rst(비상요청)
            rst(운전요구)
        if 비상정지:
            set(강제정지)

        # 버튼
        if 운전준비버튼 and not 운전준비 and not 운전:
            set(운전준비요청)
        if 운전버튼 and not 운전:
            set(운전요청)
        if 정지버튼 or 강제정지:
            set(정지요청)
            if not 정지:
                out(강제정지타이머, 30)
                if 강제정지타이머:
                    set(강제정지)
        if 일시정지버튼:
            FF(일시정지)

        # 운전
        if 운전요청 and not 운전:
            if not 운전준비:
                set(운전준비요청)
            if 운전준비:
                set(운전)
        if 운전 or 정지요청:
            rst(운전요청)
        if 운전 and not 정지요청:
            rst(정지)
        # 운전준비
        운전준비_개별조건()

        if 운전준비 or 정지요청:
            rst(운전준비요청)
        if 운전 or (정지요청 and 정지):
            rst(운전준비)
        if 운전준비요청 and 준비조건:
            set(운전준비)

        # 정지
        정지_개별조건()
        
        if 정지요청 or 강제정지:
            if 정지조건:
                set(정지)
        if (정지요청 and 정지) or 강제정지:
            rst(운전)
        if 정지:
            rst(정지요청)
            rst(강제정지)

        # 램프
        if 운전준비 or (운전준비요청 and 보통깜빡이):
            out(운전준비램프)
        if 운전 or (운전요청 and 보통깜빡이):
            out(운전램프)
        if (not 운전 and 정지) or (정지요청 and 보통깜빡이):
            out(정지램프)
        if 일시정지:
            out(일시정지램프)

        # 상태
        if 첫스캔:
            out(초기화)
        if 운전:
            out(수동금지)
        if 에러리셋:
            out(리셋)

        if 운전 and not 정지요청:
            call(자동운전)
            fcallp(자동운전)

    @logic
    def emit_autorun_collector(self, code, target):
        자동운전
        collector(target)
        ret()

    def emit_main(self, code):
        super().emit_main(code)
        with code.target('part_sbrt'):
            zone_name = self.qualname()
            if not zone_name:
                zone_name = 'main'
            target = zone_name + '_autorun'
            self.emit_statement(code, '- 자동운전')
            self.emit_autorun_collector(code, target)
