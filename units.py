from .core import *
from .steps import *


class FaToolUnit(FaUnit):
    def emit_main(self, code):
        with code.target('inout'):
            super().emit_main(code)

        
class FaActionRenameTool(FaToolUnit):
    _action_ = ['상승', '하강']
        
    def __new__(cls, *args, **kwargs):
        if not hasattr(cls, 'orgvars'):
            cls.orgvars = {}
            if cls._action_[0] != '상승':
                cls._rename_actions()
        return super().__new__(cls)

    @classmethod
    def _rename_actions(cls):
        varnames = list(cls._symbols_.keys())
        for i, name in enumerate(varnames):
            rename = None
            if name.startswith('상승'):
                rename = name.replace('상승', cls._action_[0])
            if name.startswith('하강'):
                rename = name.replace('하강', cls._action_[1])
            if rename:
                cls.orgvars[rename] = name
                #===============================================================================================
                # 아래를 사용하게 되면 코멘트가 정상적으로 변경되지만 타이머 영역이 바뀜, 미사용 시 코멘트는 미변경, 타이머 영역은 정상
                #===============================================================================================
                varnames[i] = rename # 코멘트 및 IO 변경 이 부분을 사용하게 되면 타이머 영역이 변경 된다. 사용 후 변환하여 코먼트 다운로드, 미사용 후 프로그램
                value = getattr(cls, name)
                setattr(cls, rename, value)
                # 이 기능은 이름을 바꾼다기 보다 새로운 이름을 하나 더 등록하는 것인데
                # 타이머 재할당 문제는
                # 타이머가 자동 할당이기 때문에 코멘트 처리과정에서 rename에 대해 한번 할당되고,
                # 래더 처리과정에서 래더는 여전히 name을 사용하므로 name에 대해 할당이 다시 되면서 생기는 것이다.
                # 아래의 처리는 name은 할당을 하지 않고, rename을 참조하도록 하는 것이다.
                ref_type = '*BOOL'
                if isinstance(value, Variable):
                    ref_type = '*' + value.type
                setattr(cls, name, Variable(ref_type, rename))  # rename을 참조하도록 함.

        # 바뀐 이름이 원래 이름의 순서가 되게 심볼테이블을 다시 만든다.
        symbols = cls._symbols_
        reorder_symbols = {}
        for name in varnames:
            reorder_symbols[name] = symbols[name]
        for name in cls.orgvars.values():  # 이전 이름도 끝에 추가된다.
            reorder_symbols[name] = symbols[name]
        cls._symbols_ = reorder_symbols
        cls.vars.symbols = reorder_symbols

# 출력 유지여부를 확인 한다.
    def __init__(self, *args, retain_output=False, **kwargs):
        super().__init__(*args, **kwargs)
        if self.orgvars: # 이름이 변경된 변수가 있다면
            for name in kwargs.keys():
                # 원래 변수도 바꿔야 한다.
                if name in self.orgvars:
                    orgname = self.orgvars[name]
                    value = getattr(self, name)
                    setattr(self, orgname, value)
        self.retain_output = retain_output # 동작이 끝나도 출력을 유지시킬지 여부
    

class CylinderMixin(FaToolUnit):
    상승감지지연 = Variable('TIMER')
    하강감지지연 = Variable('TIMER')
    상승지령한계 = Variable('TIMER')
    하강지령한계 = Variable('TIMER')
    센서이상_T = Variable('TIMER')
    알람지연 = Variable('TIMER')
    하강감지 = Variable('BOOL', 'id[D0.6]')
    상승지령 = Variable('BOOL', 'id[D1.0]')
    하강지령 = Variable('BOOL', 'id[D1.1]')
    상승시간초과 = Variable('BOOL', 'id[D1.2]')
    하강시간초과 = Variable('BOOL', 'id[D1.3]')

    시간초과알람 = Variable('ALARM')
    감지이상알람 = Variable('ALARM')
    동작금지알람 = Variable('WARNING')

    @logic
    def emit_sensor(self, code):
        # 센서
        if 상승센서:
            out(상승감지지연, 감지지연시간)
            if 상승감지지연:
                out(상승확인)
        if 하강센서:
            out(하강감지지연, 감지지연시간)
            if 하강감지지연:
                out(하강확인)

    @logic
    def emit_control(self, code):
        # 두 상태가 동시에 감지되면 둘 모두를 취소한다.
        if 상승확인 and 하강확인:
            rst(상승확인)
            rst(하강확인)
    
        # 버튼
        if not 구간수동금지:
            if p(상승버튼): set(상승명령)
            if f(상승버튼): rst(상승명령)
            if p(하강버튼): set(하강명령)
            if f(하강버튼): rst(하강명령)
        # OP 버튼
        #if p(OP상승버튼): set(상승명령)
        #if f(OP상승버튼): rst(상승명령)
        #if p(OP하강버튼): set(하강명령)
        #if f(OP하강버튼): rst(하강명령)
        if 구역.비상정지 or p(구간수동금지):
            rst(상승명령)
            rst(하강명령)

        # 인터락
        if p(상승명령):
            rst(하강명령)

        if p(하강명령) :
            rst(상승명령)

        # 제어
        if 상승명령 and not 상승금지:
            out(상승지령)
        if 하강명령 and not 하강금지:
            out(하강지령)

        # 동작시간초과
        if 상승명령 and not 상승확인:
            out(상승지령한계, 동작제한시간)
            if 상승지령한계:
                out(상승시간초과)
        if 하강명령 and not 하강확인:
            out(하강지령한계, 동작제한시간)
            if 하강지령한계:
                out(하강시간초과)

        # 램프
        if ((not 구역.비상정지 and (
                상승확인
                or (상승지령 and 보통깜빡이)
                or (상승명령 and not 상승지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(상승램프)
        if ((not 구역.비상정지 and (
                (하강확인 or 하강감지)
                or (하강지령 and 보통깜빡이)
                or (하강명령 and not 하강지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(하강램프)

        # 동작완료
        # 동작이 완료되면 자동에서만 명령을 죽인다.
        if 상승확인: rst(상승명령)
        if 하강확인: rst(하강명령)

    # 중간정지 밸브를 사용하는 경우나 기타 필요해 의해
    # 명령이 완료되어도 출력을 계속 유지하고 싶은 경우 사용한다.
    # 명령이 없더라도 해당 방향의 센서가 들어오면 출력이 유지된다.
    @logic
    def emit_retain_output(self, code):
        if 상승지령 or (not 상승명령 and not 하강명령 and 상승확인):
            out(상승출력)
        if 하강지령 or (not 상승명령 and not 하강명령 and 하강확인):
            out(하강출력)

    @logic
    def emit_normal_output(self, code):
        if 상승지령:
            out(상승출력)
        if 하강지령 :
            out(하강출력)

    def emit_output(self, code):
        if self.retain_output:
            self.emit_retain_output(code)
        else:
            self.emit_normal_output(code)

    @logic
    def emit_alarm(self, code):
        if( 상승시간초과 or 하강시간초과) and not 알람금지:
            raise 시간초과알람 from ('이상', '동작시간초과')
        if not 상승명령 and not 하강명령  and not 알람금지 and (제어전원확인 and not 상승확인 and not 하강확인 and not 하강감지):
            out(센서이상_T, 센서이상시간)
            if 센서이상_T:
                raise 감지이상알람 from ('이상', '센서감지이상')
        if ((상승금지 and 상승명령) or (하강금지 and 하강명령)):
            out(알람지연, 10)
            if 알람지연 and not 알람금지:
                raise 동작금지알람 from ('경고', '동작금지')


    def emit_main(self, code):
        with code.target('inout'):
            self.emit_statement(code)
            self.emit_sensor(code)
            self.emit_control(code)
            self.emit_output(code)

class CylinderMixin_기억(FaToolUnit):
    상승감지지연 = Variable('TIMER')
    하강감지지연 = Variable('TIMER')
    상승지령한계 = Variable('TIMER')
    하강지령한계 = Variable('TIMER')
    센서이상_T = Variable('TIMER')
    알람지연 = Variable('TIMER')

    상승지령 = Variable('BOOL', 'id[D1.0]')
    하강지령 = Variable('BOOL', 'id[D1.1]')
    상승시간초과 = Variable('BOOL', 'id[D1.2]')
    하강시간초과 = Variable('BOOL', 'id[D1.3]')

    시간초과알람 = Variable('ALARM')
    감지이상알람 = Variable('ALARM')
    동작금지알람 = Variable('WARNING')

    @logic
    def emit_sensor(self, code):
        # 센서
        if 상승센서:
            out(상승감지지연, 감지지연시간)
            if 상승감지지연:
                out(상승확인)
        if 하강센서:
            out(하강감지지연, 감지지연시간)
            if 하강감지지연:
                out(하강확인)

        if 상승확인:
            rst(상승명령)
        if 하강확인:
            rst(하강명령)
        if p(상승기억):
            rst(하강기억)
        if p(하강기억):
            rst(상승기억)
    @logic
    def emit_control(self, code):
        # 두 상태가 동시에 감지되면 둘 모두를 취소한다.
        if 상승확인 and 하강확인:
            rst(상승확인)
            rst(하강확인)
        if 상승기억 and 하강기억:
            rst(상승기억)
            rst(하강기억)


        # 버튼
        if not 구간수동금지:
            if p(상승버튼): set(상승명령)
            if f(상승버튼): rst(상승명령)
            if p(하강버튼): set(하강명령)
            if f(하강버튼): rst(하강명령)
        # OP 버튼
        #if p(OP상승버튼): set(상승명령)
        #if f(OP상승버튼): rst(상승명령)
        #if p(OP하강버튼): set(하강명령)
        #if f(OP하강버튼): rst(하강명령)
        if 구역.비상정지 or p(구간수동금지):
            rst(상승명령)
            rst(하강명령)

        # 인터락
        if p(상승명령):
            rst(하강명령)
        if p(하강명령) :
            rst(상승명령)

        # 제어
        if 상승명령 and not 상승금지:
            out(상승지령)
        if 하강명령 and not 하강금지:
            out(하강지령)

        # 동작시간초과
        if 상승명령 and not 상승확인:
            out(상승지령한계, 동작제한시간)
            if 상승지령한계 and Air공급.전진확인:
                out(상승시간초과)
        if 하강명령 and not 하강확인:
            out(하강지령한계, 동작제한시간)
            if 하강지령한계 and Air공급.전진확인:
                out(하강시간초과)

        # 램프
        if ((not 구역.비상정지 and (
                상승확인
                or (상승지령 and 보통깜빡이)
                or (상승명령 and not 상승지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(상승램프)
        if ((not 구역.비상정지 and (
                하강확인
                or (하강지령 and 보통깜빡이)
                or (하강명령 and not 하강지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(하강램프)

        # 동작완료
        # 동작이 완료되면 자동에서만 명령을 죽인다.
        if 구간수동금지:  # 자동
            if 상승확인: rst(상승명령)
            if 하강확인: rst(하강명령)

    # 중간정지 밸브를 사용하는 경우나 기타 필요해 의해
    # 명령이 완료되어도 출력을 계속 유지하고 싶은 경우 사용한다.
    # 명령이 없더라도 해당 방향의 센서가 들어오면 출력이 유지된다.
    @logic
    def emit_retain_output(self, code):
        if 상승지령 or (not 상승명령 and not 하강명령 and 상승확인):
            out(상승출력)
        if 하강지령 or (not 상승명령 and not 하강명령 and 하강확인):
            out(하강출력)

    @logic
    def emit_normal_output(self, code):
        if 상승지령:
            out(상승출력)
        if 하강지령:
            out(하강출력)

    def emit_output(self, code):
        if self.retain_output:
            self.emit_retain_output(code)
        else:
            self.emit_normal_output(code)

    @logic
    def emit_alarm(self, code):
        if( 상승시간초과 or 하강시간초과) and not 알람금지:
            raise 시간초과알람 from ('이상', '동작시간초과')
        if not 상승명령 and not 하강명령 and not 알람금지  and (제어전원확인 and not 상승확인 and not 하강확인 and not 하강감지):
            out(센서이상_T, 센서이상시간)
            if 센서이상_T:
                raise 감지이상알람 from ('이상', '센서감지이상')
        if ((상승금지 and 상승명령) or (하강금지 and 하강명령)):
            out(알람지연, 10)
            if 알람지연 and not 알람금지:
                raise 동작금지알람 from ('경고', '동작금지')


    def emit_main(self, code):
        with code.target('inout'):
            self.emit_statement(code)
            self.emit_sensor(code)
            self.emit_control(code)
            self.emit_output(code)
class CylinderMixin_AIR(FaToolUnit):
    상승감지지연 = Variable('TIMER')
    하강감지지연 = Variable('TIMER')
    상승지령한계 = Variable('TIMER')
    하강지령한계 = Variable('TIMER')
    센서이상_T = Variable('TIMER')
    알람지연 = Variable('TIMER')

    상승지령 = Variable('BOOL', 'id[D1.0]')
    하강지령 = Variable('BOOL', 'id[D1.1]')
    상승시간초과 = Variable('BOOL', 'id[D1.2]')
    하강시간초과 = Variable('BOOL', 'id[D1.3]')
 
    시간초과알람 = Variable('ALARM')
    감지이상알람 = Variable('ALARM')
    동작금지알람 = Variable('WARNING')

    @logic
    def emit_sensor(self, code):
        # 센서
        if 상승확인 and 하강확인 :
            rst(상승확인)
            rst(하강확인)
        if 상승센서:  # or (상승출력 and 제어전원확인 and not 하강센서):
            out(상승감지지연, 진공On지연시간)
            if 상승감지지연:
                out(상승확인)
        if p(상승명령):
            rst(하강감지지연)
            rst(파기명령)
        if not 상승센서:
            out(하강감지지연, 진공Off지연시간)
            if 하강감지지연:
                out(하강확인)
    @logic
    def emit_control(self, code):
        # 두 상태가 동시에 감지되면 둘 모두를 취소한다.
        if 상승확인 and 하강확인:
            rst(상승확인)
            rst(하강확인)


        # 버튼
        if not 구간수동금지:
            if p(상승버튼): set(상승명령)
            if f(상승버튼): rst(상승명령)
            if p(하강버튼): set(하강명령)
            if f(하강버튼): rst(하강명령)
            if p(파기버튼): set(파기명령)
            if f(파기버튼): rst(파기명령)

        if 구역.비상정지 or p(구간수동금지):
            rst(상승명령)
            rst(하강명령)
            rst(파기명령)
        # 인터락
        if p(상승명령):
            rst(하강명령)
            rst(파기명령)
        if p(하강명령) :
            rst(상승명령)
            rst(파기명령)
        if p(파기명령) :
            rst(상승명령)
            rst(하강명령)
        # 제어
        if 상승명령 and not 상승금지:
            out(상승지령)
        if 하강명령 and not 하강금지 :
            out(하강지령)


        # 동작시간초과
        if 상승명령 and not 상승확인 :
            out(상승지령한계, 동작제한시간)
            if 상승지령한계:
                out(상승시간초과)
        if 하강명령 and not 하강확인:
            out(하강지령한계, 동작제한시간)
            if 하강지령한계:
                out(하강시간초과)

        # 램프
        if ((not 구역.비상정지 and (
                상승확인
                or (상승지령 and 보통깜빡이)
                or (상승명령 and not 상승지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(상승램프)
        if ((not 구역.비상정지 and (
                하강확인
                or (하강지령 and 보통깜빡이)
                or (하강명령 and not 하강지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(하강램프)
        if (구역.비상정지 and 빠른깜빡이) or 파기명령:
            out(파기램프)
        # 동작완료
        # 동작이 완료되면 자동에서만 명령을 죽인다.
        if 구간수동금지:  # 자동
            if 상승확인: rst(상승명령)
            if 하강확인: rst(하강명령)

    # 중간정지 밸브를 사용하는 경우나 기타 필요해 의해
    # 명령이 완료되어도 출력을 계속 유지하고 싶은 경우 사용한다.
    # 명령이 없더라도 해당 방향의 센서가 들어오면 출력이 유지된다.
    @logic
    def emit_retain_output(self, code):
        if 상승지령 or (not 상승명령 and not 하강명령 and 상승확인):
            out(상승출력)
        if 하강지령 or (not 상승명령 and not 하강명령 and 하강확인):
            out(하강출력)
    @logic
    def emit_normal_output(self, code):
        if 상승지령:
            out(상승출력)
        if 하강지령 or 파기명령:
            out(하강출력)
            out(파기출력)

    def emit_output(self, code):
        if self.retain_output:
            self.emit_retain_output(code)
        else:
            self.emit_normal_output(code)

    @logic
    def emit_alarm(self, code):
        if( 상승시간초과 or 하강시간초과) and not 알람금지:
            raise 시간초과알람 from ('이상', '동작시간초과')
        if not 상승명령 and not 하강명령  and not 알람금지 and (제어전원확인 and not 상승확인 and not 하강확인 and not 하강감지):
            out(센서이상_T, 센서이상시간)
            if 센서이상_T:
                raise 감지이상알람 from ('이상', '센서감지이상')
        if ((상승금지 and 상승명령) or (하강금지 and 하강명령)):
            out(알람지연, 10)
            if 알람지연 and not 알람금지:
                raise 동작금지알람 from ('경고', '동작금지')


    def emit_main(self, code):
        with code.target('inout'):
            self.emit_statement(code)
            self.emit_sensor(code)
            self.emit_control(code)
            self.emit_output(code)
class CylinderMixin_AIR1(FaToolUnit):
    상승감지지연 = Variable('TIMER')
    하강감지지연 = Variable('TIMER')
    상승지령한계 = Variable('TIMER')
    하강지령한계 = Variable('TIMER')
    센서이상_T = Variable('TIMER')
    알람지연 = Variable('TIMER')

    상승지령 = Variable('BOOL', 'id[D1.0]')
    하강지령 = Variable('BOOL', 'id[D1.1]')
    상승시간초과 = Variable('BOOL', 'id[D1.2]')
    하강시간초과 = Variable('BOOL', 'id[D1.3]')
 
    시간초과알람 = Variable('ALARM')
    감지이상알람 = Variable('ALARM')
    동작금지알람 = Variable('WARNING')

    @logic
    def emit_sensor(self, code):
        # 센서
        if 상승확인 and 하강확인 :
            rst(상승확인)
            rst(하강확인)
        if 상승명령 and Air공급.전진확인:  # or (상승출력 and 제어전원확인 and not 하강센서):
            out(상승감지지연, 진공On지연시간)
            if 상승감지지연:
                set(상승확인)
                rst(하강확인)
        if p(상승명령):rst(하강감지지연)
        if 하강명령 :
            out(하강감지지연, 진공Off지연시간)
            if 하강감지지연:
                rst(상승확인)
                set(하강확인)
    @logic
    def emit_control(self, code):
        # 두 상태가 동시에 감지되면 둘 모두를 취소한다.
        if 상승확인 and 하강확인:
            rst(상승확인)
            rst(하강확인)

        # 버튼
        if not 구간수동금지:
            if p(상승버튼): set(상승명령)
            if f(상승버튼): rst(상승명령)
            if p(하강버튼): set(하강명령)
            if f(하강버튼): rst(하강명령)

        # OP 버튼
        #if p(OP상승버튼): set(상승명령)
        #if f(OP상승버튼): rst(상승명령)
        #if p(OP하강버튼): set(하강명령)
        #if f(OP하강버튼): rst(하강명령)
        if 구역.비상정지 or p(구간수동금지):
            rst(상승명령)
            rst(하강명령)

        # 인터락
        if p(상승명령):
            rst(하강명령)
        if p(하강명령) :
            rst(상승명령)

        # 제어
        if 상승명령 and not 상승금지:
            out(상승지령)
        if 하강명령 and not 하강금지:
            out(하강지령)


        # 동작시간초과
        if 상승명령 and not 상승확인:
            out(상승지령한계, 동작제한시간)
            if 상승지령한계:
                out(상승시간초과)
        if 하강명령 and not 하강확인:
            out(하강지령한계, 동작제한시간)
            if 하강지령한계:
                out(하강시간초과)

        # 램프
        if ((not 구역.비상정지 and (
                상승확인
                or (상승지령 and 보통깜빡이)
                or (상승명령 and not 상승지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(상승램프)
        if ((not 구역.비상정지 and (
                하강확인
                or (하강지령 and 보통깜빡이)
                or (하강명령 and not 하강지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(하강램프)

        # 동작완료
        # 동작이 완료되면 자동에서만 명령을 죽인다.
        if 구간수동금지:  # 자동
            if 상승확인: rst(상승명령)
            if 하강확인: rst(하강명령)


    # 중간정지 밸브를 사용하는 경우나 기타 필요해 의해
    # 명령이 완료되어도 출력을 계속 유지하고 싶은 경우 사용한다.
    # 명령이 없더라도 해당 방향의 센서가 들어오면 출력이 유지된다.
    @logic
    def emit_retain_output(self, code):
        if 상승지령 or (not 상승명령 and not 하강명령 and 상승확인):
            out(상승출력)
        if 하강지령 or (not 상승명령 and not 하강명령 and 하강확인):
            out(하강출력)
            out(파기출력)
    @logic
    def emit_normal_output(self, code):
        if 상승지령:
            out(상승출력)
        if 하강지령:
            out(하강출력)
            out(파기출력)

    def emit_output(self, code):
        if self.retain_output:
            self.emit_retain_output(code)
        else:
            self.emit_normal_output(code)

    @logic
    def emit_alarm(self, code):
        if( 상승시간초과 or 하강시간초과) and not 알람금지:
            raise 시간초과알람 from ('이상', '동작시간초과')
        if not 상승명령 and not 하강명령 and not 알람금지 and (제어전원확인 and not 상승확인 and not 하강확인 and not 하강감지):
            out(센서이상_T, 센서이상시간)
            if 센서이상_T:
                raise 감지이상알람 from ('이상', '센서감지이상')
        if ((상승금지 and 상승명령) or (하강금지 and 하강명령)):
            out(알람지연, 10)
            if 알람지연 and not 알람금지:
                raise 동작금지알람 from ('경고', '동작금지')


    def emit_main(self, code):
        with code.target('inout'):
            self.emit_statement(code)
            self.emit_sensor(code)
            self.emit_control(code)
            self.emit_output(code)
class CylinderMixin_AIR4(FaToolUnit):
    상승감지지연 = Variable('TIMER')
    하강감지지연 = Variable('TIMER')
    상승지령한계 = Variable('TIMER')
    하강지령한계 = Variable('TIMER')
    센서이상_T = Variable('TIMER')
    알람지연 = Variable('TIMER')

    상승지령 = Variable('BOOL', 'id[D1.0]')
    하강지령 = Variable('BOOL', 'id[D1.1]')
    상승시간초과 = Variable('BOOL', 'id[D1.2]')
    하강시간초과 = Variable('BOOL', 'id[D1.3]')
 
    시간초과알람 = Variable('ALARM')
    감지이상알람 = Variable('ALARM')
    동작금지알람 = Variable('WARNING')


    @logic
    def emit_control(self, code):
        # 두 상태가 동시에 감지되면 둘 모두를 취소한다.
        if 상승확인 and 하강확인:
            rst(상승확인)
            rst(하강확인)

        # 버튼
        if not 구간수동금지:
            if p(상승버튼): set(상승명령)
            if f(상승버튼): rst(상승명령)
            if p(하강버튼): set(하강명령)
            if f(하강버튼): rst(하강명령)

        if 구역.비상정지 or p(구간수동금지):
            rst(상승명령)
            rst(하강명령)

        # 인터락
        if p(상승명령):
            rst(하강명령)
        if p(하강명령) :
            rst(상승명령)

        # 제어
        if 상승명령 and not 상승금지:
            out(상승지령)
        if 하강명령 and not 하강금지:
            out(하강지령)


        # 동작시간초과
        if 상승명령 and not 상승확인:
            out(상승지령한계, 동작제한시간)
            if 상승지령한계:
                out(상승시간초과)
        if 하강명령 and not 하강확인:
            out(하강지령한계, 동작제한시간)
            if 하강지령한계:
                out(하강시간초과)

        # 램프
        if ((not 구역.비상정지 and (
                상승확인
                or (상승지령 and 보통깜빡이)
                or (상승명령 and not 상승지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(상승램프)
        if ((not 구역.비상정지 and (
                (하강확인 or 하강감지)
                or (하강지령 and 보통깜빡이)
                or (하강명령 and not 하강지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(하강램프)

        # 동작완료
        # 동작이 완료되면 자동에서만 명령을 죽인다.
        if p(상승확인): rst(상승명령)
        if p(하강확인): rst(하강명령)


    # 중간정지 밸브를 사용하는 경우나 기타 필요해 의해
    # 명령이 완료되어도 출력을 계속 유지하고 싶은 경우 사용한다.
    # 명령이 없더라도 해당 방향의 센서가 들어오면 출력이 유지된다.
    @logic
    def emit_retain_output(self, code):
        if 상승지령 :
            out(상승출력)
        if 하강지령 :
            out(하강출력)
            out(파기출력)
    @logic
    def emit_normal_output(self, code):
        if 상승지령:
            out(상승출력)
        if 하강지령:
            out(하강출력)
            out(파기출력)

    def emit_output(self, code):
        if self.emit_retain_output:
            self.emit_retain_output(code)
        else:
            self.emit_normal_output(code)

    @logic
    def emit_alarm(self, code):
        if( 상승시간초과 or 하강시간초과) and not 알람금지:
            raise 시간초과알람 from ('이상', '동작시간초과')
        if not 상승명령 and not 하강명령 and not 알람금지 and (제어전원확인 and not 상승확인 and not 하강확인 and not 하강감지):
            out(센서이상_T, 센서이상시간)
            if 센서이상_T:
                raise 감지이상알람 from ('이상', '센서감지이상')
        if ((상승금지 and 상승명령) or (하강금지 and 하강명령)):
            out(알람지연, 10)
            if 알람지연 and not 알람금지:
                raise 동작금지알람 from ('경고', '동작금지')


    def emit_main(self, code):
        with code.target('inout'):
            self.emit_statement(code)
            self.emit_sensor(code)
            self.emit_control(code)
            self.emit_output(code)
class CylinderMixin1(FaToolUnit):
    상승감지지연 = Variable('TIMER')
    하강감지지연 = Variable('TIMER')
    상승지령한계 = Variable('TIMER')
    하강지령한계 = Variable('TIMER')
    센서이상_T = Variable('TIMER')
    알람지연 = Variable('TIMER')

    상승지령 = Variable('BOOL', 'id[D1.0]')
    하강지령 = Variable('BOOL', 'id[D1.1]')
    상승시간초과 = Variable('BOOL', 'id[D1.2]')
    하강시간초과 = Variable('BOOL', 'id[D1.3]')
    알람금지 = Variable('BOOL', 'id[D0.C]')
    시간초과알람 = Variable('ALARM')
    감지이상알람 = Variable('ALARM')
    동작금지알람 = Variable('WARNING')
    
    @logic
    def emit_sensor(self, code):
        
        if p(하강명령): rst(하강감지지연)
        
        # 센서
        if 상승센서1 and 상승센서2 and 상승센서3 and 상승센서4 and 상승센서5 and 상승센서6:
            out(상승감지지연, 감지지연시간)
            if 상승감지지연:
                out(상승확인)
        if not 상승센서1 and not 상승센서2 and not 상승센서3 and not 상승센서4 and not 상승센서5 and not 상승센서6:
            out(하강감지지연, 감지지연시간)
            if 하강감지지연:
                out(하강확인)
        if p(하강확인):
            rst(하강명령)

    @logic
    def emit_control(self, code):
        # 두 상태가 동시에 감지되면 둘 모두를 취소한다.
        if 상승확인 and 하강확인:
            rst(상승확인)
            rst(하강확인)
    
        # 버튼
        if not 구간수동금지:
            if p(상승버튼): set(상승명령)
            if f(상승버튼): rst(상승명령)
            if p(하강버튼): set(하강명령)
            if f(하강버튼): rst(하강명령)
        # OP 버튼
        #if p(OP상승버튼): set(상승명령)
        #if f(OP상승버튼): rst(상승명령)
        #if p(OP하강버튼): set(하강명령)
        #if f(OP하강버튼): rst(하강명령)
        if 구역.비상정지 or p(구간수동금지):
            rst(상승명령)
            rst(하강명령)

        # 인터락
        if p(상승명령):
            rst(하강명령)
        if p(하강명령):
            rst(상승명령)

        # 제어
        if 상승명령 and not 상승금지:
            out(상승지령)
        if 하강명령 and not 하강금지:
            out(하강지령)

        # 동작시간초과
        if 상승명령 and not 상승확인:
            out(상승지령한계, 동작제한시간)
            if 상승지령한계:
                out(상승시간초과)
        if 하강명령 and not 하강확인:
            out(하강지령한계, 동작제한시간)
            if 하강지령한계:
                out(하강시간초과)

        # 램프
        if ((not 구역.비상정지 and (
                상승확인
                or (상승지령 and 보통깜빡이)
                or (상승명령 and not 상승지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(상승램프)
        if ((not 구역.비상정지 and (
                하강확인
                or (하강지령 and 보통깜빡이)
                or (하강명령 and not 하강지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(하강램프)

        # 동작완료
        # 동작이 완료되면 자동에서만 명령을 죽인다.
        if 구간수동금지:  # 자동
            if 상승확인: rst(상승명령)
            if 하강확인: rst(하강명령)

    # 중간정지 밸브를 사용하는 경우나 기타 필요해 의해
    # 명령이 완료되어도 출력을 계속 유지하고 싶은 경우 사용한다.
    # 명령이 없더라도 해당 방향의 센서가 들어오면 출력이 유지된다.
    @logic
    def emit_retain_output(self, code):
        if 상승지령 :
            out(상승출력1)
            out(상승출력2)
            out(상승출력3)
            out(상승출력4)
            out(상승출력5)
            out(상승출력6)
        if 하강지령:
            out(하강출력1)
            out(하강출력2)
            out(하강출력3)
            out(하강출력4)
            out(하강출력5)
            out(하강출력6)
    @logic
    def emit_normal_output(self, code):
        if 상승지령:
            out(상승출력1)
            out(상승출력2)
            out(상승출력3)
            out(상승출력4)
            out(상승출력5)
            out(상승출력6)
        if 하강지령:
            out(하강출력1)
            out(하강출력2)
            out(하강출력3)
            out(하강출력4)
            out(하강출력5)
            out(하강출력6)

    def emit_output(self, code):
        if self.retain_output:
            self.emit_retain_output(code)
        else:
            self.emit_normal_output(code)

    @logic
    def emit_alarm(self, code):
        if( 상승시간초과 or 하강시간초과) and not 알람금지:
            raise 시간초과알람 from ('이상', '동작시간초과')
        if not 상승명령 and not 하강명령  and not 알람금지 and (제어전원확인 and not 상승확인 and not 하강확인 ):
            out(센서이상_T, 센서이상시간)
            if 센서이상_T:
                raise 감지이상알람 from ('이상', '센서감지이상')
        if ((상승금지 and 상승명령) or (하강금지 and 하강명령)):
            out(알람지연, 10)
            if 알람지연 and not 알람금지:
                raise 동작금지알람 from ('경고', '동작금지')


    def emit_main(self, code):
        with code.target('inout'):
            self.emit_statement(code)
            self.emit_sensor(code)
            self.emit_control(code)
            self.emit_output(code)


#==============================================================
# 2개의 실린더에 대한 동작
#==============================================================
class CylinderMixin2(FaToolUnit):
    상승감지지연 = Variable('TIMER')
    하강감지지연 = Variable('TIMER')
    상승지령한계 = Variable('TIMER')
    하강지령한계 = Variable('TIMER')
    센서이상_T = Variable('TIMER')
    알람지연 = Variable('TIMER')

    상승지령 = Variable('BOOL', 'id[D1.0]')
    하강지령 = Variable('BOOL', 'id[D1.1]')
    상승시간초과 = Variable('BOOL', 'id[D1.2]')
    하강시간초과 = Variable('BOOL', 'id[D1.3]')

    시간초과알람 = Variable('ALARM')
    감지이상알람 = Variable('ALARM')
    동작금지알람 = Variable('WARNING')

    @logic
    def emit_sensor(self, code):
        # 센서
        if 상승센서:
            out(상승감지지연, 감지지연시간)
            if 상승감지지연:
                out(상승확인)
        if 하강센서:
            out(하강감지지연, 감지지연시간)
            if 하강감지지연:
                out(하강확인)

    @logic
    def emit_control(self, code):
        # 두 상태가 동시에 감지되면 둘 모두를 취소한다.
        if 상승확인 and 하강확인:
            rst(상승확인)
            rst(하강확인)
    
        # 버튼
        if not 구간수동금지:
            if p(상승버튼): set(상승명령)
            if f(상승버튼): rst(상승명령)
            if p(하강버튼): set(하강명령)
            if f(하강버튼): rst(하강명령)
        # OP 버튼
        #if p(OP상승버튼): set(상승명령)
        #if f(OP상승버튼): rst(상승명령)
        #if p(OP하강버튼): set(하강명령)
        #if f(OP하강버튼): rst(하강명령)
        if 구역.비상정지 or p(구간수동금지):
            rst(상승명령)
            rst(하강명령)

        # 인터락
        if p(상승명령):
            rst(하강명령)
        if p(하강명령):
            rst(상승명령)

        # 제어
        if 상승명령 and not 상승금지:
            out(상승지령)
        if 하강명령 and not 하강금지:
            out(하강지령)

        # 동작시간초과
        if 상승명령 and not 상승확인:
            out(상승지령한계, 동작제한시간)
            if 상승지령한계:
                out(상승시간초과)
        if 하강명령 and not 하강확인:
            out(하강지령한계, 동작제한시간)
            if 하강지령한계:
                out(하강시간초과)

        # 램프
        if ((not 구역.비상정지 and (
                상승확인
                or (상승지령 and 보통깜빡이)
                or (상승명령 and not 상승지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(상승램프)
        if ((not 구역.비상정지 and (
                하강확인
                or (하강지령 and 보통깜빡이)
                or (하강명령 and not 하강지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(하강램프)

        # 동작완료
        # 동작이 완료되면 자동에서만 명령을 죽인다.
        if 구간수동금지:  # 자동
            if 상승확인: rst(상승명령)
            if 하강확인: rst(하강명령)

    # 중간정지 밸브를 사용하는 경우나 기타 필요해 의해
    # 명령이 완료되어도 출력을 계속 유지하고 싶은 경우 사용한다.
    # 명령이 없더라도 해당 방향의 센서가 들어오면 출력이 유지된다.
    @logic
    def emit_retain_output(self, code):
        if 상승지령 or (not 상승명령 and not 하강명령 and 상승확인):
            out(상승출력)
        if 하강지령 or (not 상승명령 and not 하강명령 and 하강확인):
            out(하강출력)

    @logic
    def emit_normal_output(self, code):
        if 상승지령:
            out(상승출력)
        if 하강지령:
            out(하강출력)

    def emit_output(self, code):
        if self.retain_output:
            self.emit_retain_output(code)
        else:
            self.emit_normal_output(code)

    @logic
    def emit_alarm(self, code):
        if( 상승시간초과 or 하강시간초과) and not 알람금지:
            raise 시간초과알람 from ('이상', '동작시간초과')
        if not 상승명령 and not 하강명령 and not 알람금지 and (제어전원확인 and not 상승확인 and not 하강확인 and not 하강감지):
            out(센서이상_T, 센서이상시간)
            if 센서이상_T:
                raise 감지이상알람 from ('이상', '센서감지이상')
        if ((상승금지 and 상승명령) or (하강금지 and 하강명령)):
            out(알람지연, 10)
            if 알람지연 and not 알람금지:
                raise 동작금지알람 from ('경고', '동작금지')


    def emit_main(self, code):
        with code.target('inout'):
            self.emit_statement(code)
            self.emit_sensor(code)
            self.emit_control(code)
            self.emit_output(code)


class CylinderMixin_set(FaToolUnit):
    상승감지지연 = Variable('TIMER')
    하강감지지연 = Variable('TIMER')
    상승지령한계 = Variable('TIMER')
    하강지령한계 = Variable('TIMER')
    센서이상_T = Variable('TIMER')
    알람지연 = Variable('TIMER')

    상승지령 = Variable('BOOL', 'id[D1.0]')
    하강지령 = Variable('BOOL', 'id[D1.1]')
    상승시간초과 = Variable('BOOL', 'id[D1.2]')
    하강시간초과 = Variable('BOOL', 'id[D1.3]')

    시간초과알람 = Variable('ALARM')
    감지이상알람 = Variable('ALARM')
    동작금지알람 = Variable('WARNING')

    @logic
    def emit_sensor(self, code):
        # 센서
        if 상승센서:
            out(상승감지지연, 감지지연시간)
            if 상승감지지연:
                out(상승확인)
        if 하강센서:
            out(하강감지지연, 감지지연시간)
            if 하강감지지연:
                out(하강확인)

    @logic
    def emit_control(self, code):
        # 두 상태가 동시에 감지되면 둘 모두를 취소한다.
        if 상승확인 and 하강확인:
            rst(상승확인)
            rst(하강확인)
    
        # 버튼
        if not 구간수동금지:
            if p(상승버튼): set(상승명령)
            if f(상승버튼): rst(상승명령)
            if p(하강버튼): set(하강명령)
            if f(하강버튼): rst(하강명령)
        # OP 버튼
        #if p(OP상승버튼): set(상승명령)
        #if f(OP상승버튼): rst(상승명령)
        #if p(OP하강버튼): set(하강명령)
        #if f(OP하강버튼): rst(하강명령)
        if 구역.비상정지 or p(구간수동금지):
            rst(상승명령)
            rst(하강명령)

        # 인터락
        if p(상승명령):
            rst(하강명령)
        if p(하강명령) :
            rst(상승명령)

        # 제어
        if 상승명령 and not 상승금지:
            out(상승지령)
        if 하강명령 and not 하강금지:
            out(하강지령)

        # 동작시간초과
        if 상승명령 and not 상승확인:
            out(상승지령한계, 동작제한시간)
            if 상승지령한계:
                out(상승시간초과)
        if 하강명령 and not 하강확인:
            out(하강지령한계, 동작제한시간)
            if 하강지령한계:
                out(하강시간초과)

        # 램프
        if ((not 구역.비상정지 and (
                상승확인
                or (상승지령 and 보통깜빡이)
                or (상승명령 and not 상승지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(상승램프)
        if ((not 구역.비상정지 and (
                하강확인
                or (하강지령 and 보통깜빡이)
                or (하강명령 and not 하강지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(하강램프)

        # 동작완료
        # 동작이 완료되면 자동에서만 명령을 죽인다.
        if 구간수동금지:  # 자동
            if 상승확인: rst(상승명령)
            if 하강확인: rst(하강명령)

    # 중간정지 밸브를 사용하는 경우나 기타 필요해 의해
    # 명령이 완료되어도 출력을 계속 유지하고 싶은 경우 사용한다.
    # 명령이 없더라도 해당 방향의 센서가 들어오면 출력이 유지된다.
    @logic
    def emit_retain_output(self, code):
        if 상승지령 or (not 상승명령 and not 하강명령 and 상승확인):
            set(상승출력)
            rst(하강출력)
        if 하강지령 or (not 상승명령 and not 하강명령 and 하강확인):
            set(하강출력)
            rst(상승출력)

    @logic
    def emit_normal_output(self, code):
        if 상승지령:
            set(상승출력)
            rst(하강출력)
        if 하강지령:
            set(하강출력)
            rst(상승출력)

    def emit_output(self, code):
        if self.retain_output:
            self.emit_retain_output(code)
        else:
            self.emit_normal_output(code)

    @logic
    def emit_alarm(self, code):
        if( 상승시간초과 or 하강시간초과) and not 알람금지:
            raise 시간초과알람 from ('이상', '동작시간초과')
        #if not 상승명령 and not 하강명령 and not 알람금지 and (제어전원확인 and not 상승확인 and not 하강확인 and not 하강감지):
        if not 상승명령 and not 하강명령 and not 알람금지 and (제어전원확인 and not 상승확인 and not 하강확인):
            out(센서이상_T, 센서이상시간)
            if 센서이상_T:
                raise 감지이상알람 from ('이상', '센서감지이상')
        if ((상승금지 and 상승명령) or (하강금지 and 하강명령)):
            out(알람지연, 10)
            if 알람지연 and not 알람금지:
                raise 동작금지알람 from ('경고', '동작금지')


    def emit_main(self, code):
        with code.target('inout'):
            self.emit_statement(code)
            self.emit_sensor(code)
            self.emit_control(code)
            self.emit_output(code)
class CylinderMixin_전공(FaToolUnit):
    상승감지지연 = Variable('TIMER')
    하강감지지연 = Variable('TIMER')
    상승지령한계 = Variable('TIMER')
    하강지령한계 = Variable('TIMER')
    센서이상_T = Variable('TIMER')
    알람지연 = Variable('TIMER')

    상승지령 = Variable('BOOL', 'id[D1.0]')
    하강지령 = Variable('BOOL', 'id[D1.1]')
    상승시간초과 = Variable('BOOL', 'id[D1.2]')
    하강시간초과 = Variable('BOOL', 'id[D1.3]')

    시간초과알람 = Variable('ALARM')
    감지이상알람 = Variable('ALARM')
    동작금지알람 = Variable('WARNING')

    @logic
    def emit_sensor(self, code):
        # 센서
        if 상승센서:
            out(상승감지지연, 감지지연시간)
            if 상승감지지연:
                out(상승확인)
        if 하강명령 and not 상승센서:
            out(하강감지지연, 감지지연시간)
            if 하강감지지연:
                out(하강확인)

    @logic
    def emit_control(self, code):
        # 두 상태가 동시에 감지되면 둘 모두를 취소한다.
        if 상승확인 and 하강확인:
            rst(상승확인)
            rst(하강확인)
    
        # 버튼
        if not 구간수동금지:
            if p(상승버튼): set(상승명령)
            if f(상승버튼): rst(상승명령)
            if p(하강버튼): set(하강명령)
            if f(하강버튼): rst(하강명령)
        # OP 버튼
        #if p(OP상승버튼): set(상승명령)
        #if f(OP상승버튼): rst(상승명령)
        #if p(OP하강버튼): set(하강명령)
        #if f(OP하강버튼): rst(하강명령)
        if 구역.비상정지 or p(구간수동금지):
            rst(상승명령)
            rst(하강명령)

        # 인터락
        if p(상승명령):
            rst(하강명령)

        if p(하강명령) :
            rst(상승명령)

        # 제어
        if 상승명령 and not 상승금지:
            out(상승지령)
        if 하강명령 and not 하강금지:
            out(하강지령)

        # 동작시간초과
        if 상승명령 and not 상승확인:
            out(상승지령한계, 동작제한시간)
            if 상승지령한계:
                out(상승시간초과)
        if 하강명령 and not 하강확인:
            out(하강지령한계, 동작제한시간)
            if 하강지령한계:
                out(하강시간초과)

        # 램프
        if ((not 구역.비상정지 and (
                상승확인
                or (상승지령 and 보통깜빡이)
                or (상승명령 and not 상승지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(상승램프)
        if ((not 구역.비상정지 and (
                하강확인
                or (하강지령 and 보통깜빡이)
                or (하강명령 and not 하강지령 and 빠른깜빡이)))
                or (구역.비상정지 and 빠른깜빡이)):
            out(하강램프)

        # 동작완료
        # 동작이 완료되면 자동에서만 명령을 죽인다.
        #if 구간수동금지:  # 자동
        #    if 상승확인: rst(상승명령)
        #    if 하강확인: rst(하강명령)

    # 중간정지 밸브를 사용하는 경우나 기타 필요해 의해
    # 명령이 완료되어도 출력을 계속 유지하고 싶은 경우 사용한다.
    # 명령이 없더라도 해당 방향의 센서가 들어오면 출력이 유지된다.
    @logic
    def emit_retain_output(self, code):
        if 상승지령 or (not 상승명령 and not 하강명령 and 상승확인):
            out(상승출력)
        if 하강지령 or (not 상승명령 and not 하강명령 and 하강확인):
            out(하강출력)

    @logic
    def emit_normal_output(self, code):
        if 상승지령:
            out(상승출력)
        if 하강지령 :
            out(하강출력)

    def emit_output(self, code):
        if self.retain_output:
            self.emit_retain_output(code)
        else:
            self.emit_normal_output(code)

    @logic
    def emit_alarm(self, code):
        if( 상승시간초과 or 하강시간초과) and not 알람금지:
            raise 시간초과알람 from ('이상', '동작시간초과')
        if not 상승명령 and not 하강명령  and not 알람금지 and (제어전원확인 and not 상승확인 and not 하강확인 ):
            out(센서이상_T, 센서이상시간)
            if 센서이상_T:
                raise 감지이상알람 from ('이상', '센서감지이상')
        if ((상승금지 and 상승명령) or (하강금지 and 하강명령)):
            out(알람지연, 10)
            if 알람지연 and not 알람금지:
                raise 동작금지알람 from ('경고', '동작금지')


    def emit_main(self, code):
        with code.target('inout'):
            self.emit_statement(code)
            self.emit_sensor(code)
            self.emit_control(code)
            self.emit_output(code)


#==============================================================

    
class BaseCylinder(FaActionRenameTool, CylinderMixin):
    상승명령 = Variable('BOOL', 'id[M0]')
    하강명령 = Variable('BOOL', 'id[M1]')
    상승확인 = Variable('BOOL', 'id[L0]')
    하강확인 = Variable('BOOL', 'id[L1]')

    상승금지 = Variable('BOOL', 'id[D0.0]')
    하강금지 = Variable('BOOL', 'id[D0.1]')

    상승버튼 = Variable('BOOL', 'id[R0.0]')
    하강버튼 = Variable('BOOL', 'id[R0.1]')
    OP상승버튼 = Variable('BOOL', 'id[R0.2]')
    OP하강버튼 = Variable('BOOL', 'id[R0.3]')
    상승램프 = Variable('BOOL', 'id[R1.0]')
    하강램프 = Variable('BOOL', 'id[R1.1]')
    
class BaseCylinder1(FaActionRenameTool, CylinderMixin):
    상승명령 = Variable('BOOL', 'id[M0]')
    하강명령 = Variable('BOOL', 'id[M1]')
    상승확인 = Variable('BOOL', 'id[L0]')
    하강확인 = Variable('BOOL', 'id[L1]')

    상승금지 = Variable('BOOL', 'id[D0.0]')
    하강금지 = Variable('BOOL', 'id[D0.1]')

    상승버튼 = Variable('BOOL', 'id[R0.0]')
    하강버튼 = Variable('BOOL', 'id[R0.1]')
    OP상승버튼 = Variable('BOOL', 'id[R0.2]')
    OP하강버튼 = Variable('BOOL', 'id[R0.3]')
    상승램프 = Variable('BOOL', 'id[R1.0]')
    하강램프 = Variable('BOOL', 'id[R1.1]')
class 실린더일반(BaseCylinder):
    pass
class 실린더일반1(BaseCylinder1):
    상승센서 = Variable('BOOL', 'x[0]')
    하강센서 = Variable('BOOL', 'x[1]')
    상승출력 = Variable('BOOL', 'y[0]')
    하강출력 = Variable('BOOL', 'y[1]')

class Cylinder(실린더일반):
    상승센서 = Variable('BOOL', 'x[0]')
    하강센서 = Variable('BOOL', 'x[1]')
    상승출력 = Variable('BOOL', 'y[0]')
    하강출력 = Variable('BOOL', 'y[1]')


class 복동실린더(실린더일반):
    상승센서 = Variable('BOOL', 'x[0]')
    하강센서 = Variable('BOOL', 'x[1]')
    상승출력 = Variable('BOOL', 'y[0]')
    하강출력 = Variable('BOOL', 'y[1]')

class 단동실린더(실린더일반):
    #상승센서 = Variable('BOOL', 'x[0]')
    하강센서 = Variable('BOOL', 'x[1]')
    상승출력 = Variable('BOOL', 'y[0]')
    #하강출력 = Variable('BOOL', 'y[0]')

    # 실린더는 단동이지만 명령체계는 복동을 그대로 유지한다.
    # 따라서 출력부분만 다르다.
    @logic()
    def emit_output(self, code):
        if 상승지령:
            set(상승출력)
        if 하강지령:
            rst(상승출력)
class 단동실린더1(실린더일반1):
    상승센서 = Variable('BOOL', 'x[0]')
    하강센서 = Variable('BOOL', 'x[1]')
    상승출력 = Variable('BOOL', 'y[0]')
    #하강출력 = Variable('BOOL', 'y[0]')

    # 실린더는 단동이지만 명령체계는 복동을 그대로 유지한다.
    # 따라서 출력부분만 다르다.
    @logic()
    def emit_output(self, code):
        if 상승지령:
            set(상승출력)
        if 하강지령:
            rst(상승출력)


class Stopper(실린더일반):
    상승센서 = Variable('BOOL', 'x[0]')
    하강센서 = Variable('BOOL', 'x[1]')
    #상승출력 = Variable('BOOL', 'y[0]')
    하강출력 = Variable('BOOL', 'y[0]')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def emit_sensor(self, code):
        code.logic('''
            if 상승센서:
                out(상승확인)
            if not 상승확인:
                out(하강감지지연, 하강확인시간)
                if 하강감지지연:
                    out(하강확인)
        ''', self)

    def emit_button(self, code):
        code.logic('''
            if 하강버튼:
                ff(하강명령)
        ''', self)

    def emit_interlock(self, code):
        code.logic('''
            if 구역.비상정지:
                rst(하강명령)
        ''', self)

    def emit_action(self, code):
        code.logic('''
            if 하강명령 and not 하강금지:
                out(하강지령)
        ''', self)

    def emit_timeout(self, code):
        code.logic('''
            if not 하강명령 and not 상승확인:
                out(상승지령한계, 동작제한시간)
                if 상승지령한계:
                    out(상승시간초과)
            if 하강명령 and not 하강확인:
                out(하강지령한계, 동작제한시간)
                if 하강지령한계:
                    out(하강시간초과)
        ''', self)

    def emit_lamp(self, code):
        code.logic('''
            if ((not 하강지령 and 상승확인)
                    or (하강지령 and 보통깜빡이)
                    or (하강명령 and not 하강지령 and 빠른깜빡이)):
                out(하강램프)
        ''', self)

    def emit_command_done(self, code):
        code.logic('''
            if 구간수동금지 or not 하강버튼:
                if 하강확인: rst(하강명령)
        ''', self)

    def emit_output(self, code):
        code.logic('''
            if 하강지령:
                out(하강출력)
        ''', self)

    def emit_main(self, code):
        with code.target('inout'):
            self.emit_statement()
            self.emit_sensor()
            self.emit_button()
            self.emit_interlock()
            self.emit_action()
            self.emit_timeout()
            self.emit_lamp()
            self.emit_command_done()
            #self.emit_op_button(il)
            #self.emit_timeout_alarm(il)
            #self.emit_op_lamp(il)
            self.emit_output()


class TwinCylinder(실린더일반):
    상승센서1 = Variable('BOOL', 'x[0]')
    상승센서2 = Variable('BOOL', 'x[1]')
    하강센서1 = Variable('BOOL', 'x[2]')
    하강센서2 = Variable('BOOL', 'x[3]')
    상승출력 = Variable('BOOL', 'y[0]')
    하강출력 = Variable('BOOL', 'y[1]')

    @logic()
    def emit_sensor(self, code):
        if 상승센서1 and 상승센서2:
            out(상승감지지연, 감지지연시간)
            if 상승감지지연:
                out(상승확인)
        if 하강센서1 and 하강센서2:
            out(하강감지지연, 감지지연시간)
            if 하강감지지연:
                out(하강확인)
              
class FourCylinder(실린더일반):
    상승센서1 = Variable('BOOL', 'x[0]')
    상승센서2 = Variable('BOOL', 'x[1]')
    상승센서3 = Variable('BOOL', 'x[2]')
    상승센서4 = Variable('BOOL', 'x[3]')
    하강센서1 = Variable('BOOL', 'x[4]')
    하강센서2 = Variable('BOOL', 'x[5]')
    하강센서3 = Variable('BOOL', 'x[6]')
    하강센서4 = Variable('BOOL', 'x[7]')
    상승출력 = Variable('BOOL', 'y[0]')
    하강출력 = Variable('BOOL', 'y[1]')

    @logic()
    def emit_sensor(self, code):
        if 상승센서1 and 상승센서2 and 상승센서3 and 상승센서4:
            out(상승감지지연, 감지지연시간)
            if 상승감지지연:
                out(상승확인)
        if 하강센서1 and 하강센서2 and 하강센서3 and 하강센서4:
            out(하강감지지연, 감지지연시간)
            if 하강감지지연:
                out(하강확인)

class 다중명령(FaToolUnit):
    명령 = Variable('BOOL', 'id[M0]', 8)
    청소명령 = Variable('BOOL', 'id[M8]')
    상태 = Variable('BOOL', 'id[L0]', 8)
    
    명령마스크 = Variable('INT', 'H0FF') # 기본으로 8개의 명령을 모두 사용한다.
    유효명령 = Variable('INT', 'id[D4]')
    직전명령 = Variable('INT', 'id[D5]')
    유효상태 = Variable('INT', 'id[D6]')
    직전버튼 = Variable('INT', 'id[D7]')
    버튼 = Variable('INT', 'id[D8]')
    램프 = Variable('INT', 'id[D9]')
    
    @logic()
    def emit_control(self, code):
        # 버튼
        if not 구간수동금지:
            # 버튼은 누르는 동작만 의미가 있다.
            wxor(버튼, 직전버튼) # 변화가 있는 버튼만 골라진다.
            wand(버튼, 직전버튼) # 그중에서 눌러진 버튼만 골라진다.
            # 지금 막 눌러진 버튼에 대응하는 명령을 토글시킨다.
            wxor(직전버튼, 명령[K2M0])
            # 현재의 버튼 상태를 저장한다.
            mov(버튼, 직전버튼)
            
        if true:
            wand(명령[K2M0], 명령마스크, 유효명령)
            wxor(유효명령, 직전명령) # 마찬가지로 변화가 있는 명령을 찾는다.
            # 변화가 있는데, 그것이 모두 꺼지는 것이라면
            if 직전명령 != 0 and 유효명령 == 0: # 명령이 모두 꺼졌다.
                out(청소명령)
            wand(유효명령, 직전명령)
            if 직전명령 != 0:
                mov(직전명령, 명령[K2M0])
            mov(유효명령, 직전명령) # 명령을 저장한다.
            
        # 명령
        if true:
            wxor(상태[K2M0], HFF, 유효상태) # not
            wand(유효상태, 명령[K2M0]) # 상태 만족하는 명령을 끈다.
            
        if 명령[K2M0] != 0:
            set(청소명령)
            enco(명령, 유효명령, K3) #
            deco(유효명령, 명령, K3) # 결과적으로 한 비트만 살아 남는다.
        if 구역.비상정지:
            mov(0, 명령[K2M0])
            
        # 램프
        if not 구역.비상정지:
            if not 보통깜빡이:
                mov(0, 램프)
            if 보통깜빡이:
                mov(H0FF, 램프)
            wand(명령[K2M0], 램프)
            wor(상태[K2L0], 램프)
        
        if 구역.비상정지:
            if not 빠른깜빡이:
                mov(0, 램프)
            if 빠른깜빡이:
                mov(H0FF, 램프)

                
class CCLinkInverter(FaToolUnit):
    정회전버튼 = Variable('BOOL', 'id[R0.0]')
    역회전버튼 = Variable('BOOL', 'id[R0.1]')
    저속선택버튼 = Variable('BOOL', 'id[R0.2]')
    전원버튼 = Variable('BOOL', 'id[R0.8]')
    정회전램프 = Variable('BOOL', 'id[R1.0]')
    역회전램프 = Variable('BOOL', 'id[R1.1]')
    저속선택램프 = Variable('BOOL', 'id[R1.2]')
    전원램프 = Variable('BOOL', 'id[R1.8]')
    정회전명령 = Variable('BOOL', 'id[M0]')
    역회전명령 = Variable('BOOL', 'id[M1]')
    정회전금지 = Variable('BOOL', 'id[M2]')
    역회전금지 = Variable('BOOL', 'id[M3]')
    저속선택 = Variable('BOOL', 'id[M4]')
    명령실행_요청 = Variable('BOOL', 'id[M5]')
    중속선택 = Variable('BOOL', 'id[M7]')
    전원명령 = Variable('BOOL', 'id[M8]')
    정회전 = Variable('BOOL', 'id[L0]')
    역회전 = Variable('BOOL', 'id[L1]')
    정회전지령 = Variable('BOOL', 'id[L2]')
    역회전지령 = Variable('BOOL', 'id[L3]')
    명령실행_선택 = Variable('BOOL', 'id[L4]')
    명령실행_완료 = Variable('BOOL', 'id[L5]')
    전원출력 = Variable('BOOL', 'id[L8]')
    전원확인 = Variable('BOOL', 'id[L9]')
    속도_설정값 = Variable('INT', 'id[D0]')
    속도_현재값 = Variable('INT', 'id[D1]')
    저속속도_설정값 = Variable('INT', 'id[D2]')
    응답코드 = Variable('INT', 'id[D4]')
    결과값 = Variable('INT', 'id[D5]')
    중속속도_설정값 = Variable('INT', 'id[D7]')
    터치_선택버튼 = Variable('BOOL')
    터치_선택램프 = Variable('BOOL')
    내정속도 = Variable('INT', 'K6000')

    # ------------------------------------

    RX = Variable('BOOL', 'X1000')
    RY = Variable('BOOL', 'Y1000')
    RWr = Variable('INT', 'W1000')
    RWw = Variable('INT', 'W1100')

    정회전신호 = Variable('INT', 'RX[X0]')
    역회전신호 = Variable('INT', 'RX[X1]')
    모니터링_완료신호 = Variable('BOOL', 'RX[X0c]')
    속도설정_완료신호 = Variable('BOOL', 'RX[X0d]')
    명령실행_완료신호 = Variable('BOOL', 'RX[X0f]')
    에러신호 = Variable('BOOL', 'RX[X1a]')
    정회전출력신호 = Variable('BOOL', 'RY[Y0]')
    역회전출력신호 = Variable('BOOL', 'RY[Y1]')
    모니터링_요청신호 = Variable('BOOL', 'RY[Y0c]')
    속도설정_요청신호 = Variable('BOOL', 'RY[Y0d]')
    명령실행_요청신호 = Variable('BOOL', 'RY[Y0f]')
    에러리셋신호 = Variable('BOOL', 'RY[Y1a]')

    읽기_모니터링값 = Variable('INT', 'RWr[0]')
    읽기_출력속도   = Variable('INT', 'RWr[1]')
    읽기_응답코드   = Variable('INT', 'RWr[2]')
    읽기_결과값     = Variable('INT', 'RWr[3]')
    쓰기_모니터링코드 = Variable('INT', 'RWw[0]')
    쓰기_설정속도     = Variable('INT', 'RWw[1]')
    쓰기_명령코드     = Variable('INT', 'RWw[2]')
    쓰기_인수값       = Variable('INT', 'RWw[3]')

    명령실행_요청지연 = Variable('TIMER')

    def __init__(self, *args, stationNo=1, xy='X1000', rw='W1000', selectNo=0, reverse=False, **kwargs):
        self.reverse사용 = reverse

        stno = stationNo - 1
        self.replace('RX', '{}[X0{:X}]'.format(xy, stno * 32))
        self.replace('RY', '{}[Y0{:X}]'.format(xy, stno * 32))
        self.replace('RWr', '{}[W0{:X}]'.format(rw, stno * 4))
        self.replace('RWw', '{}[W0{:X}]'.format(rw, 0x100 + stno * 4))

        d = (selectNo // 16)
        b = (selectNo % 16)
        터치_선택번호 = (selectNo)
        self.터치_선택버튼.set('인버터_선택버튼[D{0}.{1:X}]'.format(d, b))
        self.터치_선택램프.set('인버터_선택램프[D{0}.{1:X}]'.format(d, b))


        super().__init__(*args, **kwargs)
    def 회전방향입력(self, code, 정, 역):
        @logic()
        def 회전방향입력(self, code, 정, 역):

            if 정:
                out(정회전)
            if 역:
                out(역회전)
        if not self.reverse:
            회전방향입력(self, code, '정회전신호', '역회전신호')
        else:
            회전방향입력(self, code, '역회전신호', '정회전신호')
    @logic
    def 회전방향출력(self, code, 정, 역):
        if 정회전지령:
            out(정방향)
        if 역회전지령:
            out(역방향)

        if not self.reverse:
            회전방향출력(self, code, '정회전출력신호', '역회전출력신호')
        else:
            회전방향출력(self, code, '역회전출력신호', '정회전출력신호')


    @logic()
    def emit_control(self, code):
        #회전방향입력()
        # 전원
        if 전원버튼 and not 구간수동금지 :
            ff(전원명령)
        if p(구역.운전준비요청):
            set(전원명령)
        if p(제어전원확인):
            set(전원명령)
        if 전원명령 :
            out(전원출력)
        if 전원출력 or (전원명령 and 보통깜빡이):
            out(전원램프)


        if not 구간수동금지 and 정회전버튼:
            ff(정회전명령)
        if not 구간수동금지 and 역회전버튼:
            ff(역회전명령)
        if not 구간수동금지 and 저속선택버튼:
            ff(저속선택)
        if (정회전명령 and not 정회전금지) or (정회전명령 and 정회전금지 and 빠른깜빡이):
            out(정회전램프)
        if ( 역회전명령 and not 역회전금지) or (역회전명령 and 역회전금지 and 빠른깜빡이):
            out(역회전램프)
        if 저속선택 :
            out(저속선택램프)
        # 속도

        if true:
            mov(H5, 쓰기_모니터링코드)
            out(모니터링_요청신호)

        if 모니터링_완료신호:
            mov(읽기_모니터링값, 속도_현재값)
        if 속도_설정값 <= 0:
            mov(내정속도, 속도_설정값)
        if true :
            if 중속속도_설정값 <= 0:
                mov(3000, 중속속도_설정값)
            if 저속속도_설정값 <= 0:
                mov(1000, 저속속도_설정값)
            if not 저속선택 and not 중속선택:
                mov(속도_설정값, 쓰기_설정속도)
            if 중속선택:
                mov(중속속도_설정값, 쓰기_설정속도)
            if 저속선택:
                mov(저속속도_설정값, 쓰기_설정속도)
            if 속도_현재값 != 쓰기_설정속도 and not 속도설정_완료신호:
                out(속도설정_요청신호)

        # 파라메터 설정
        if 터치_선택버튼:
            out(명령실행_선택)
        if 인버터명령실행버튼 and 명령실행_선택:
            set(명령실행_요청)

        if 명령실행_완료신호:
            out(명령실행_완료)
            dmov(읽기_응답코드, 응답코드)
            rst(명령실행_요청)
            rst(터치_선택버튼)
        if 명령실행_요청:
            out(명령실행_요청지연, 1)
            dmov(인버터_명령코드,  쓰기_명령코드)
            if not 명령실행_요청지연:
                mov(0,  응답코드)
        if 명령실행_요청지연 and not 명령실행_완료:
            out(명령실행_요청신호)
        if 명령실행_선택:
            dmov(응답코드, 인버터_응답코드)
        if 명령실행_완료:
            out(터치_선택램프)

        # 인터락
        if p(정회전명령):
            rst(역회전명령)
        if p(역회전명령):
            rst(정회전명령)

        # 에러
        #self.vars["ALARM"] = alarm = _alarm.alloc(1)
        if 에러신호:
            out(명령실행_완료)
            #out(알람)
        if 구역.리셋 and 에러신호 :
            out(에러리셋신호)
        #_alarm.log(alarm, self, INVERTER_ALARM)

        # 출력
        if 정회전명령 and not 정회전금지:
            out(정회전지령)
        if 역회전명령 and not 역회전금지:
            out(역회전지령)
        if 정회전지령:
            out(정회전출력신호)
        if 역회전지령:
            out(역회전출력신호)


'''
class 다단모터(FaToolUnit):
    Manual = Variable('INT', 'id[L16]')
    AnyButton = Variable('INT', 'id[L17]')
    MoveStepStop = Variable('INT', 'id[L18]')
    ManualStopRequest = Variable('INT', 'id[L19]')

    Command = Variable('INT', 'id[D1]')
    Running = Variable('INT', 'id[D2]')
    Button = Variable('INT', 'id[D2]') # K2M3556 D2818

    @logic()
    def emit_control(self, code):
        # 버튼 입력
        if Button[[0]]:
            out(Manual)
        if Button[[1]]
                or Button[[2]]
                or Button[[3]]
                or Button[[4]]
                or Button[[5]]
                or Button[[6]]
                or Button[[7]]:
            out(AnyButton)


        if Running == 0:
            out(MoveStepStop)
        if Manual and p(AnyButton) and not MoveStepStop:
            out(ManualStopRequest)
        if ManualStopRequest or p(Manual) or f(Manual):
            mov(0, Command)
        if ManualStopRequest
            mov(0, K2M4490) # 0F Command

        if Manual:
            if p(Button[[1]]) and MoveStepStop:
                mov(10, Command)
            if p(Button[[2]]) and MoveStepStop:
                mov(20, Command)
            if p(Button[[3]]) and MoveStepStop:
                mov(30, Command)
            if p(Button[[4]]) and MoveStepStop:
                mov(40, Command)
            if p(Button[[5]]) and MoveStepStop:
                mov(50, Command)

            if Button[[6]] or Button[[7]]: # 수동버튼
                set(LoSpeed) # 모터/인버터 저속 선택
            if Button[[6]]:
                out(Forward) # 정방향
            if Button[[7]]:
                out(Backward) # 역방향


            if true:
                mov( # K5L3300 K4M2800
                M2820 전방향 회전중
                M2821 역방향 회전중

            INOUT, 2451 스텝

            L2801...L2805
            # 어느 단이든 정위치에 있는 경우 out(INV WorkBits.B)
            L2800 Any.Pos
            # out(INV WorkBits.D)

            if not (Lifter.LimitHi and LF.Safe):
                out(INV.FowardLock)
            if not (Lifter.LimitLo and LF.Safe):
                out(INV.BackardLock)

            if LF.PosOK:
                PosOK
            if LF.F2Command and LF.F2Pos and MoveStepNo == 0:
                out(M0)
            if Command != Running:
                set(LF.MoveStep.Run)
            if LF.MoveStep.Run or f(LF.MoveStep.Run):
                mov(200, Z10)
                call(LF.MoveStep)

            if true:
                mov(LF.INV.HiSpeed, INV.HiSpeed) # R1012, D4392
                mov(LF.INV.LoSpeed, INV.LoSpeed) # R1012, D4392

            if Pos.OK:
                out(LF.PosOK)


            # 위치확인
            if true:
                mov(0, 검출위치)

            if 하강감속1:
                mov(13, 검출위치)
            if 하강정위치1:
                mov(10, 검출위치)
                out(정위치1)

            if not 하강회전 and 상승감속2:
                mov(17, 검출위치)
            if not 상승회전 and 하강감속2:
                mov(23, 검출위치)
            if 하강회전 and 상승정위치2:
                mov(21, 검출위치)
            if 상승회전 and 하강정위치2:
                mov(19, 검출위치)
            if (not 하강회전 and 상승정위치2) \
                    or (not 상승회전 and 하강정위치2):
                mov(20, 검출위치)
                out(정위치2)

            if not 하강한계:
                mov(7, 검출위치)
            if not 상승한계:
                mov(53, 검출위치)

            if 검출위치 != 0:
                mov(검출위치, 위치)
            else:
                if 직전검출위치 != 0:
                    if 상승회전:
                        add(1, 위치)
                    if 하강회전:
                        sub(1, 위치)
            if true:
                mov(검출위치, 직전검출위치)
            if true:
                wand(K4M2800, HAAAA, 임의위치)
            if 임의위치 != 0
                out(임의위치)


            Lifter.1F.Dec
            Lifter.1F.Pos
            Lifter.2F.UpDec
            Lifter.2F.UpPos
            Lifter.2F.DownDec
            Lifter.2F.DownPos
            Lifter.3F.UpDec
            Lifter.3F.UpPos
            Lifter.3F.DownDec
            Lifter.3F.DownPos
            Lifter.4F.UpDec
            Lifter.4F.UpPos
            Lifter.4F.DownDec
            Lifter.4F.DownPos
            Lifter.5F.Dec
            Lifter.5F.Pos


            if 위치 >= 10 and 위치 < 20: out(램프1)
            if 위치 >= 10 and 위치 < 20: out(램프1)
            if 위치 >= 10 and 위치 < 20: out(램프1)
            if 위치 >= 10 and 위치 < 20: out(램프1)
            if 위치 >= 10 and 위치 < 20: out(램프1)

            if Running == 10: out(명령중)

            if (not 명령중 and (램프1 or ((위치 < 10 or not 하강한계) and 빠른깜빡이))) \
                    or (명령중 and 보통깜빡이):
                out(램프1)

            if Running == 20: out(명령중)

            if (not 명령중 and 램프2) or (명령중 and 보통깜빡이): out(램프2)

'''


class 다단스텝(FaStep):
    @logic()
    def step(self, code):
        if 스텝[1]:
            mov(명령위치, 동작위치)
            rst(동작완료)
            if 현재위치 < 동작위치:
                스텝변경(10)
            if 현재위치 > 동작위치:
                스텝변경(20)
            if 현재위치 == 동작위치:
                스텝변경(30)
            if 현재위치 == 0:
                스텝변경(2)
                
        # 위치를 모르는 경우
        if 스텝[2]:
            # 저속으로 상승하면서 위치를 찾는다.
            set(상승명령)
            rst(저속선택)
            if 현재위치 != 0:
                스텝변경(1)
              
        # ----------------------------------------
        # 상승
        # ----------------------------------------
        if 스텝[10]:
            set(상승명령)
            rst(저속선택)
            sub(동작위치, 3, 감속위치)
            if 현재위치 >= 감속위치:
                스텝변경(11)
            # 고속으로 위치에 들어왔다면
            # 저속으로 위치를 다시 잡아야 한다.
            if 현재위치 == 동작위치:
                스텝변경(30)
            
        if 스텝[11]:
            set(상승명령)
            set(저속선택)
            if 현재위치 > 동작위치:
                스텝변경(20)
            if 현재위치 == 동작위치:
                스텝변경(50)
                # 상승으로 1단 위치를 잡을 수는 없다.
                # 다시 잡아야 한다.
                if 동작위치 < 20:
                    스텝변경(30)
            
        # ----------------------------------------
        # 하강
        # ----------------------------------------
        if 스텝[20]:
            set(하강명령)
            rst(저속선택)
            add(동작위치, 3, 감속위치)
            if 현재위치 <= 감속위치:
                스텝변경(21)
            if 현재위치 == 동작위치:
                스텝변경(30)
            
        if 스텝[21]:
            set(하강명령)
            set(저속선택)
            if 현재위치 < 동작위치:
                스텝변경(10)
            if 현재위치 == 동작위치:
                스텝변경(50)
                # 하강으로 5단 위치를 잡을 수는 없다.
                # 다시 잡아야 한다.
                if 동작위치 > 40:
                    스텝변경(30)
        
        # ----------------------------------------
        # 재위치
        # ----------------------------------------
        # 이미 명령위치에 있다면 일단 벗어났다가 다시 한다.
        if 스텝[30]:
            # 기본적으로는 하강으로 위치를 벗어났다.
            스텝변경(31)
            # 1단은 예외로 상승으로 위치를 벗어난다.
            if 동작위치 == 10:
                스텝변경(32)
        # 하강으로 위치를 벗어났다가 다시 상승한다.
        if 스텝[31]:
            set(하강명령)
            set(저속선택)
            if 현재위치 < 명령위치:
                스텝변경(11)
        # 상승으로 위치를 벗어났다가 다시 하강한다.
        if 스텝[32]:
            set(상승명령)
            set(저속선택)
            if 현재위치 > 명령위치:
                스텝변경(21)
                
        # ----------------------------------------
        # 종료
        # ----------------------------------------
        if 스텝[50]:
             set(동작완료)
             스텝변경(60)
        if 스텝[60]:
            if 현재위치 == 명령위치:
                mov(0, 명령위치)
            mov(0, 동작위치)
        if 스텝[61]:
            rst(상승명령)
            rst(하강명령)
            rst(저속선택)
