from .core import *
from io import StringIO


# 번호가 문자열로 취급되어 '10'이 '2'보다 앞서는 현상을 없애기 위해
# 문자열에 숫자를 분리해서 문자와 번호가 뒤섞인 tuple로 key로 한다.
def natural_key(string_):
    return [int(s) if s.isdigit() else s for s in re.split(r'(\d+)', string_)]


class FaStep(FaUnit):
    실행 = Variable('BOOL', 'id[M0]')
    정지요청 = Variable('BOOL', 'id[L0]')
    현재스텝 = Variable('BOOL', 'id[D0]')
    직전스텝 = Variable('BOOL', 'id[ZR0]')
    Sbrt = Variable('BOOL', 'id[P0]')
    동작시간 = Variable('BOOL', 'id[T0]')

    #스텝번호 = Variable('INT', 'D180', local=False)
    스텝번호 = Variable('INT', 'id[D0]')
    스텝워드 = Variable('INT', 'id[D0]')
    홀수스텝 = Variable('BOOL', '스텝번호.0', local=False)
    스텝 = Variable('BOOL', 'M100', local=False)
    대기스텝 = Variable('BOOL', 'M100', local=False)
    시작스텝 = Variable('BOOL', 'M101', local=False)
    종료스텝 = Variable('BOOL', 'M140', local=False)
    정리스텝 = Variable('BOOL', 'M141', local=False)

    스텝조건 = Variable('BOOL', 'M149', local=False)
    설비조건 = Variable('BOOL', 'M150', local=False)

    시간초과 = Variable('ALARM')


    def __init__(self, *args, **kwargs):
        self._exclude = None
        self.exclude = []
        super().__init__(*args, **kwargs)

    @logic
    def emit_스텝변경(self, code, 번호):
        mov(번호, 스텝번호)
#===== 스텝 RST 조건으로 다른 동작 중이면 리셋함.
    def emit_step_exclude(self, code):
        # 충돌스텝이 이미 실행중인 경우 실행을 취소한다.
        if self._exclude == None:
            self._exclude = sorted(set(self.exclude) - set((self.name,)))
        if self._exclude:
            src = StringIO()
            src.write('if')
            if len(self._exclude) > 1:
                #code.append('LDI', self._exclude[0] + '.실행')
                src.write(f' not {self._exclude[0]}.실행')
                for exclude in self._exclude[1:]:
                    #code.append('ANI', exclude + '.실행')
                    src.write(f' and not {exclude}.실행')
                #code.append('INV')
                src.write(f' and i()')
            else:
                #code.append('LD', self._exclude[0] + '.실행')
                src.write(f' {self._exclude[0]}.실행')
            #code.append('AND=', '현재스텝', 'K0')
            src.write(f' and 현재스텝 == 0:\n')
            #code.append('RST', '실행')
            src.write(f'    rst, 실행\n')
            code.logic(src.getvalue(), self)

    @logic
    def emit_step_call(self, code):
        step_exclude()
        if 구역.강제정지:
            rst(실행)
        if 실행 or f(실행):
            call(Sbrt)
        if 실행:
            inc(구역.실행스텝수)
            if 구역.정지요청:
                set(정지요청)
        if not 실행:
            rst(정지요청)

    #def emit_step_condition(self, code):
    #    # 충돌스텝이 실행중이면 종료한다.
    #    # emit_step_exclude와 중복인 것 같은데....
    #    # 뭐 어쨌든 지금은 고고씽
    #    if self._exclude == None:
    #        self._exclude = sorted(set(self.group) - set((self.name,)))
    #    if self._exclude:
    #        if len(self._exclude) > 1:
    #            code.append('LDI', self._exclude[0] + '.실행')
    #            for exclude in self._exclude[1:]:
    #                code.append('ANI', exclude + '.실행')
    #        else:
    #            code.append('LDI', self._exclude[0] + '.실행')
    #    else:
    #        code.append('LD', 'true')
    #    code.append('OUT', '스텝조건')

    #@logic
    #def emit_unit_condition(self, code):
    #    if true:
    #        out(설비조건)

    def emit_step_begin(self, code):
        if hasattr(self, 'emit_unit_condition'):
            @inline
            def logic():
                #step_condition()
                unit_condition()
                if 스텝[0] and 실행:
                    mov(40, 스텝번호)
                    #if 스텝조건 and 설비조건:
                    if 설비조건:
                        mov(1, 스텝번호)
            logic()
        else:
            @inline
            def logic():
                if 스텝[0] and 실행:
                    mov(1, 스텝번호)
            logic()

    def emit_step_body(self, code):
        # steps = [fn for fn in dir(self) if fn.startswith('step')]
        steps = [fn for fn in dir(self) if re.match(r'^step\d+', fn)]
        for fn in sorted(steps, key=natural_key):
            getattr(self, fn)(code)

    def emit_step_clear(self, code):
        pass

    @logic
    def emit_control(self, code):
        Sbrt
        if 실행 and 현재스텝 == 직전스텝:
            out(동작시간, 스텝제한시간)
        if true:
            mov(현재스텝, 직전스텝)
            #mov(현재스텝, 스텝번호)
        if not 실행 : #or (정지요청 and (동작시간 or not 홀수스텝 and not true ))  :
            mov(40, 스텝번호)
        if true:# and not 긴급정지:
            #deco(스텝번호, 스텝, 6)
            deco(스텝번호, 스텝워드, 6)
        step_begin()
        step_body()
        if 스텝[40]:
            rst(실행)
            rst(정지요청)
            mov(0, 스텝번호)
            set(스텝[41])
        #if true:
        #    mov(스텝번호, 현재스텝)
        step_clear()
        ret()

    @logic
    def emit_alarm(self, code):
        if 동작시간:
            raise 시간초과 from ('경고', '스텝시간초과')

    def emit_main(self, code):
        with code.target('step'):
            self.emit_statement(code)
            self.emit_step_call(code)
        with code.target('step_sbrt'):
            self.emit_statement(code, '- 서버루틴')
            self.emit_control(code)


class FaTestStep(FaStep):
    시간초과 = None

    def emit_alarm(self, code):
        pass
