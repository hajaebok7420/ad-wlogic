from collections import defaultdict, namedtuple, OrderedDict
from functools import wraps, partial
from .core import Variable, VariableRef, FaUnit
from .compiler import LogicSymbol
from .device import DEV


def wrap_logic_with_locals(f):
    @wraps(f)
    def new_f(*args, **kwargs):
        return f(*args, **kwargs)
    new_f.locals = {}
    return new_f


class FaUnitFactory:
    pass


class StepVariable:
    def __init__(self, generator):
        self.generator = generator
        # 비트 디바이스로 바꾼다.
        self.count = 0
        self.base = self.generator.basedev + '.0'

    def next(self, name):
        variable = Variable('BOOL', 'd')#f'id[{self.base}]')
        vref = VariableRef(self.generator.unit, name, variable)
        self.count += 1
        self.base = self.base + 1
        return vref

    def end(self):
        # 필요한 스텝수의 워드 크기만큼 basedev를 증가 시킨다.
        #print(repr(self.generator.basedev))
        m = (self.count + 15) // 16
        #print(type(m), repr(m))
        self.generator.basedev += m


class Step:
    def __init__(self, name, method):
        self.name = name
        self.method = method
        self.index = None


class StepBlock(FaUnit):
    def __init__(self):
        pass


class StepList:
    def __init__(self):
        self._list = []
        self._dict = {}

    def __iter__(self):
        return (self._dict[x] for x in self._list)

    def __getitem__(self, key):
        if isinstance(key, int):
            key = self._list[key]
        return self._dict[key]

    def __setitem__(self, key, value):
        value.index = len(self._list)
        self._list.append(key)
        self._dict[key] = value

    def __len__(self):
        return len(self._list)


class StepGeneratorBase:
    def __init_subclass__(cls, **kwargs):
        cls._emit_methods = [x for x in cls.__dict__.items() if x[0][:5] == 'emit_']


class StepBlockDict(defaultdict):
    pass


class StepGenerator(StepGeneratorBase):
    def __init__(self, unitcls, use_shift=False):
        self.unitcls = unitcls
        self.use_shift = use_shift

    def run(self):
        # step_으로 시작하는 메소드를 모두 모은다.
        step_blocks = StepBlockDict(StepList)
        for name, method in self.unitcls.__dict__.items():
            if name[:5] == 'step_' and callable(method):
                fullname = name[5:]
                block_name, sep, step_name = fullname.rpartition('_')
                if not block_name:
                    block_name = self.unitcls.__name__
                step_blocks[block_name][step_name] = Step(fullname, method)

        # step_control과 step_subroutine에서 코드 만들려면 필요하다.
        self.unitcls._step_blocks = step_blocks
        self.unitcls._step_use_shift = self.use_shift

        # 스텝관련 메소드들을 밀어 넣는다.
        for name, method in self.__class__._emit_methods:
            setattr(self.unitcls, name, method)

        # 블록별로 스텝을 만든다.
        for block_name, step_list in step_blocks.items():
            self.create_step_block(block_name, step_list)

    def _helper_add_variable(self, name, type, expr, count=1):
        self.unitcls.vars.append(name)
        setattr(self.unitcls, name, Variable(type, expr, count))

    def create_step_block(self, block_name, step_list):
        # TODO: 상속해서 재정의하는 것을 구별하고, 앞 정의를 고쳐야 한다.
        count = len(step_list)
        devs_count = (count + 15) // 16 + 1

        self._helper_add_variable(block_name, 'INT', 'd', devs_count)
        step_state = f'{block_name}[0]'
        step_bits = f'{block_name}[1]'
        self._helper_add_variable(f'{block_name}_stepword', 'INT', f'{step_bits}')
        self._helper_add_variable(f'{block_name}_running', 'BOOL', f'{step_state}.0')

        for step in step_list:
            dev = f'{block_name}[1].0[{step.index}]'
            # 유닛에 변수를 등록한다. 코멘트가 만들어진다.
            self.unitcls.vars.append(step.name)
            variable = step.variable = Variable('BOOL', dev)
            setattr(self.unitcls, step.name, variable)

        for step in step_list:
            thisstep = step.name
            try:
                nextstep = step_list[step.index + 1].name
            except IndexError:
                nextstep = None

            method = step.method
            if not hasattr(method, 'locals'):
                # @logic이 적용되지 않은 메소드에 locals를 한다.
                method_name = method.__name__
                method = step.method = wrap_logic_with_locals(method)
                setattr(self.unitcls, method_name, method)

            method.locals['thisstep'] = thisstep
            method.locals['nextstep'] = nextstep

    # ---------------------------------------------------------------

    @staticmethod
    def _iter_steps(unit):
        for cls in reversed(unit.__class__.__mro__):
            # if not hasattr(cls, '_step_blocks'):
            #     continue
            # step_generate가 적용되지 않은 클래스는
            # 실제로 _step_blocks가 없고, 없는 것으로 판단되어야 하지만,
            # hasattr로 확인하게 되면 hasattr은 mro를 참조해서 찾기 때문에
            # step_generate가 적용된 상위 클래스가 있는 경우 있다고 판단하게 된다.
            # 그래서 hasattr로 확인하고 진행하면,
            # 하위클래스가 상위클래스의 값을 끌어와서 한번,
            # 다시 해당 상위클래스가 한번, 
            # 그렇게 동일한 것을 두번 순회하게 된다.
            # 그러므로 클래스마다 따로인 __dict__에서 확인해야 한다.
            step_blocks = cls.__dict__.get('_step_blocks', None)
            if isinstance(step_blocks, StepBlockDict):
                for block_steps in step_blocks.items():
                    yield block_steps

    @staticmethod
    def _get_step_count(unit, block_name):
        for cls in reversed(unit.__class__.__mro__):
            step_blocks = cls.__dict__.get('_step_blocks', None)
            if isinstance(step_blocks, StepBlockDict):
                step_list = step_blocks.get(block_name, None)
                if isinstance(step_list, StepList):
                    return len(step_list)
        return None

    # 이하 메소드는 유닛에서 동작하므로
    # self는 StepGenerator가 아니라 FaUnit이다.

    def emit_step_goto(self: FaUnit, code, *targets):
        if 'thisstep' not in code.locals:
            raise TypeError('클래스에 @step_generator가 적용되지 않았습니다')
        thisstep = code.locals['thisstep']
        nextstep = code.locals['nextstep']
        targets = list(targets)

        use_shift = self._step_use_shift
        # target과 nextstep이 같아야 SFT 명령을 사용할 수 있다.
        if not targets:
            if nextstep:
                targets = [nextstep]
        elif use_shift:
            use_shift = nextstep == targets[0]

        # 스텝의 문자열 이름을 유닛과 묶어 심볼로 만든다.
        # TODO: code.locals의 self와 인수로 주어진 self의 차이를 확인할 것
        unit = code.locals['self']
        thisstep = LogicSymbol(thisstep, unit)
        for i, target in enumerate(targets):
            targets[i] = LogicSymbol(target, unit)

        if use_shift and len(targets) == 1:
            # TODO: 워드 경계를 넘는 경우에 대한 처리가 필요하다.
            code.newline()
            code.append('(', 'SFT', targets[0], ')')
        else:
            code.newline()
            code.append('(', 'RST', thisstep, ')')
            for target in targets:
                code.newline()
                code.append('(', 'SET', target, ')')

    def emit_step_clear(self: FaUnit, code, block_name=None):
        if block_name is None:
            if 'thisstep' not in code.locals:
                raise TypeError('클래스에 @step_generator가 적용되지 않았습니다')
            block_name, sep, step_name = code.locals['thisstep'].rpartition('_')
        step_count = StepGenerator._get_step_count(self, block_name)
        if step_count is not None:
            inst = 'MOV' if step_count <= 16 else 'DMOV'
            stepword_symbol = LogicSymbol(f'{block_name}_stepword', self)
            code.append('(', inst, '%K0', stepword_symbol, ')')

    emit_gotostep = emit_step_goto
    emit_clearstep = emit_step_clear

    def emit_step_running(self: FaUnit, code, **kwargs):
        self.emit_statement(code, 'step running')

        def running(block_name, op):
            with code:
                if [op, block_name[1], 0]:
                    out, block_name[0][[0]]

        for block_name, step_list in StepGenerator._iter_steps(self):
            op = '<>' if len(step_list) <= 16 else 'd<>'
            running(block_name, op)

    def emit_step_control(self: FaUnit, code, **kwargs):
        self.emit_statement(code, 'step control')

        for block_name, step_list in StepGenerator._iter_steps(self):
            #running(block_name)
            for step in step_list:
                step.method(self, code, **kwargs)

    def emit_step_subroutine(self: FaUnit, code, **kwargs):
        self.emit_statement(code, 'step subroutine')
        #StepGenerator.emit_test(self, code)


def step_generate(cls=None, *, use_shift=False):
    if cls is None:
        return partial(step_generate, use_shift=use_shift)

    # g = StepGenerator(cls, use_shift=use_shift)
    # g.run()
    return cls


class FaTinyStep(FaUnit):
    pass
