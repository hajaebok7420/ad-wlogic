import logging
import warnings
import re

from .symmngr import TYPE
from .basics import make_traceback, lookup_attr
from .logicast import *


log = logging.getLogger(__name__)


DEVICE = TYPE._device_class_


class LookupWrapper:
    def __init__(self, obj):
        self.obj = obj

    def __getattr__(self, name):
        owner, value = lookup_attr(self.obj, name)
        return value
        # try:
        # except AttributeError:
        #     # 속성이 아니면 디바이스인지 시도해 본다.
        #     try:
        #         device = DEVICE(name)
        #         warnings.warn(f"디바이스는 '%'으로 시작해야 합니다: '%{name}'")
        #         return device
        #     except DeviceValueError:
        #         pass
        #     raise

    def __getitem__(self, index):
        if isinstance(self.obj, DEVICE) or isinstance(index, DEVICE):
            # 디바이스에 값을 더하면
            # 디바이스에 따라 값이 더해지는 곳이 워드 혹은 비트로 달라진다.
            # 하지만 '값 + 디바이스' 처럼 더할 값이 앞에 올 때는
            # 항상 워드에 더해지도록 비트부를 생략한 'n.' 표현을 사용한다.
            if isinstance(self.obj, int):
                return index + f'{self.obj}.'
            return self.obj + index

        # 워드의 비트자리지정은 파이썬 문법이 허용하지 않으므로
        # 대신 리스트로 표현되어 있다. 즉, D0.0는 D0[[0]]로 표현된다.
        if isinstance(index, list):
            return DEVICE(f'{self.obj}.{index[0]}')

        # 버퍼디바이스의 '\'는 파이썬에서 라인 연결용이기 때문에
        # 둘을 분리해서 튜플 형태로 표현한다. U0\G0은 (U0,G0)으로 표현된다.
        if isinstance(self.obj, tuple):
            breakpoint()
            last = self.obj[-1]
            last = DEVICE(last) + index
            return self.obj[:-1] + (str(last),)

        # if isinstance(self.obj, LookupList):
        #     return self.obj[index]
        if isinstance(self.obj, list):
            raise Exception(f'리스트 형태는 미리 LookupList로 변경되어야 합니다')
            # name = self.obj[index]
            # if isinstance(name, core.FaUnit):
            #     return name
            # return self.unit.lookup_value(name)

        return self.obj[index]

    @classmethod
    def make(cls, node):
        return Call(Name('LW', Load()), [node], [])


class Device(expr):
    _fields = ('value',)


class DevExprCompiler(ModeNodeTransformer):
    wrapper = LookupWrapper

    def __init__(self):
        super().__init__()

    def _unit(self):
        return Name('unit', Load())

    def _Attribute(self, value, attr):
        return Attribute(self.wrapper.make(value), attr, Load())

    def _Subscript(self, value, index):
        return Subscript(self.wrapper.make(value), index, Load())

    def _Device(self, dev):
        return Call(Name('DEVICE', Load()), [Constant(dev.value)], [])

    def _BinAdd(self, left, right):
        return BinOp(left, Add(), right)

    def _CallGetPool(self, name):
        return Call(Attribute(self._unit(), '_get_pool', Load()), [Constant(name)], [])

    def visit_Name(self, node):
        name = node.id
        if name[:7] == '__dev__':
            return Device(name[7:])
        else:
            return self._Attribute(self._unit(), node.id)

    def visit_Attribute(self, node):
        value = self.visit(node.value)
        if isinstance(value, Device):
            # 워드디바이스 비트표현인지 확인한다.
            m = re.compile('^(_[0-9]|[A-F])$', re.I).match(node.attr)
            if m:
                bit = node.attr.replace('_', '')
                return Device(f'{value.value}.{bit}')
            value = self._Attribute(self._unit, value.dev)
        return self._Attribute(value, node.attr)

    def visit_Index(self, node):
        return self.visit(node.value)

    def visit_Tuple(self, node):
        self.generic_visit(node)
        if len(node.elts) == 2:
            u, g = node.elts
            return Device(f'{u.value}\\{g.value}')
        raise ValueError(f'디바이스 튜플 표현 이상: {node.elts}')

    def visit_Subscript(self, node):
        value = self.visit(node.value)
        index = self.visit(node.slice)
        if isinstance(value, Device):
            value = self._Device(value)
        if isinstance(index, Device):
            index = self._Device(index)
        return self._Subscript(value, index)

    def visit_body(self, body):
        if isinstance(body, Name):
            name = body.id
            if len(name) == 1 and name in _pool_bank_:
                return self._CallGetPool(name)
            if name[:8] == '__bank__':
                return self._CallGetPool(name[8:])
        body = self.visit(body)
        if isinstance(body, Device):
            return self._Device(body)
        return body

    def visit_Expression(self, node):
        node.body = self.visit_body(node.body)
        return node

    @staticmethod
    def _replace(s, i, x):
        if i == 0:
            return x + s[1:]
        return s[:i] + x + s[i+1:]

    _ns_style_bank = re.compile(r'\w*(?:\:\:\w*)+')

    @staticmethod
    def _ns_to_bank(m):
        return f'__bank__{m.group().replace("::", "__ns_sep__")}'

    def correct_syntax_error(self, expr, errinfo):
        filename, line, column, source = errinfo
        assert filename == '<devexpr>' and line == 1
        assert expr == source

        i = column - 1
        c = source[i]
        if c == '%':
            # %M0
            return DevExprCompiler._replace(source, i, '__dev__')
        elif c == ':' and source[i + 1] == ':':  # ::
            # touch::d
            return self._ns_style_bank.sub(self._ns_to_bank, source)
        elif c == '!':
            # !touch
            return DevExprCompiler._replace(source, i, '__bank__')
        elif c == '.':  # 비트지정
            # 3.8 
            i = i + 1
            if source[i] in '0123456789':
                return source[:i] + '_' + source[i:]
        elif c == '@':  # 간접지정
            return DevExprCompiler._replace(source, i, '__at__.')
        elif c in '0123456789' and i > 0 and source[i - 1] == '.':  # 비트지정
            # 3.7
            return source[:i] + '_' + source[i:]
        # elif c == '$':
        #     raise Exception('뱅크 표시는 $가 아니라 !로 바꿔야 합니다')
        #     # return DevExprCompiler._replace(source, i, '__bank__')

        raise SyntaxError()

    def compile(self, expr, unit=None):
        filename = '<devexpr>'
        while True:
            try:
                node = ast_parse(expr, filename, 'eval')
                break
            except SyntaxError as e:
                try:
                    expr = self.correct_syntax_error(expr, e.args[1])
                    continue
                except SyntaxError:
                    pass
                raise e
        node = fix_missing_locations(self.visit(node))
        filename = ast_to_source(node).strip()
        return compile(node, filename, 'eval')


class DevExprExecuter:
    def __init__(self):
        self.compiler = DevExprCompiler()
        self._expr_cache = {}

    def eval(self, unit, expr):
        if expr:
            cache = self._expr_cache
            if expr not in cache:
                cache[expr] = x = self.compiler.compile(expr)
            code = cache[expr]
            LW = self.compiler.wrapper
            DEVICE = TYPE._device_class_
            value = eval(code, globals(), locals())
            return value
        else:
            return expr
