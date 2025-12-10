import sys
import os
import io
from io import StringIO
import textwrap
import inspect
import re
import logging
from itertools import repeat, chain
from functools import wraps, lru_cache
from pprint import pformat
from pathlib import Path
import ast
from ast import (AST, iter_fields, copy_location, fix_missing_locations,
    expr, stmt, arguments, parse as ast_parse, unparse as ast_to_source,
    NodeVisitor, NodeTransformer, If, Call, Constant,
    List, Tuple, Name, Attribute, Subscript,
    Load, BoolOp, And, Or, UnaryOp, Not, BinOp, Add)
from . import core
from .error import LogicError, make_traceback, append_traceback
from .device import DEVICE, DeviceValueError, isdevice
from .manager import AddressPool, _pool_bank_
import marshal


log = logging.getLogger(__name__)

def _get_builder():
    from .core import FaObject
    return FaObject.__builder__


class ModeNodeVisitor(NodeVisitor):
    def __init__(self):
        self.modes = ['common']
        self.filename = '<string>'
        self.firstlineno = 0
        self.lineno = 1

    def mode_push(self, mode):
        self.modes.insert(0, mode)

    def mode_pop(self):
        if len(self.modes) == 1:
            raise ValueError('mode의 push/pop 쌍이 맞지 않습니다')
        self.modes.pop(0)

    def mode(self, mode):
        self.mode_push(mode)
        return self

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.mode_pop()

    @lru_cache()
    def _get_visitor(self, nodetype, mode):
        mode = f'{mode}_' if mode != 'common' else ''
        return getattr(self, f'visit_{mode}{nodetype.__name__}', None)

    def visit(self, node):
        """Visit a node."""
        try:
            # lineno 0은 소스 파일이 없는 경우다.
            # 실행중에 만들어진 소스의 줄번호를 쫓아가는 것은 의미가 없다.
            # 차라리 lineno은 0으로 그대로 두고 대신
            # firstlineno가 소스가 만들어진 곳을 가리키게 하는 것이 훨씬 의미있다.
            # TODO: sys.excepthook를 통해
            # 생성 소스의 경우에도 정보를 제공할 수 있도록 할 것.
            if self.lineno > 0 and hasattr(node, 'lineno'):
                self.lineno = node.lineno
            nodetype = node.__class__
            for mode in self.modes:
                visitor = self._get_visitor(nodetype, mode)
                if visitor is not None:
                    return visitor(node)
            return self.generic_visit(node)
        except Exception as e:
            # TODO: '@logic'이 아니라 실제 함수 이름을 반영할 것
            if self.lineno == 0:
                lineno = self.firstlineno
            else:
                # 둘 다 시작값 1이므로 1을 빼준다.
                lineno = self.firstlineno + self.lineno - 1
            raise e.with_traceback(append_traceback(e.__traceback__,
                make_traceback(lineno, '@logic', self.filename)))

    def generic_visit(self, node):
        """Called if no explicit visitor function exists for a node."""
        for field, value in iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, AST):
                        self.visit(item)
            elif isinstance(value, AST):
                self.visit(value)


class ModeNodeTransformer(ModeNodeVisitor):
    def generic_visit(self, node):
        for field, old_value in iter_fields(node):
            if isinstance(old_value, list):
                new_values = []
                for value in old_value:
                    if isinstance(value, AST):
                        value = self.visit(value)
                        if value is None:
                            continue
                        #elif not isinstance(value, AST):
                        elif isinstance(value, (list, tuple)):
                            new_values.extend(value)
                            continue
                    new_values.append(value)
                old_value[:] = new_values
            elif isinstance(old_value, AST):
                new_node = self.visit(old_value)
                if new_node is None:
                    delattr(node, field)
                else:
                    setattr(node, field, new_node)
        return node


class VisitorExceptionWrap(Exception):
    pass


# state 값에 따라 처리를 다르게 할 수 있다.
class ConditionalVisitor(object):
    def _visit(self, node, *, state=None):
        visitor = None
        clsname = node.__class__.__name__
        if state:
            method = 'visit_{}_{}'.format(state, clsname)
            visitor = getattr(self, method, None)
        if not visitor:
            method = 'visit_{}'.format(clsname)
            visitor = getattr(self, method, None)
        if visitor:
            if 'state' in visitor.__code__.co_varnames:
                return visitor(node, state=state)
            return visitor(node)
        method = 'generic_{}_visit'.format(state)
        visitor = getattr(self, method, None)
        if visitor:
            return visitor(node, state=state)
        return self.generic_visit(node, state=state)
    def visit(self, node, *, state=None):
        # if isinstance(node, FaDevice):
        #     visitor = getattr(self, 'visit_FaDevice', None)
        #     if visitor:
        #         return visitor(node)
        #     return node
        try:
            return self._visit(node, state=state)
        except VisitorExceptionWrap as e:
            raise e from None
        except Exception as e:
            log.exception(('except', ast.dump(node)))
            raise VisitorExceptionWrap(e) from e
    def visit_list(self, node, *, state=None):
        for item in node:
            if isinstance(item, AST):
                self.visit(item, state=state)
    def generic_visit(self, node, *, state=None):
        for field, value in iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, AST):
                        self.visit(item, state=state)
            elif isinstance(value, AST):
                self.visit(value, state=state)


class ConditionalTransformer(ConditionalVisitor):
    def visit_list(self, node, *, state=None):
        new_values = []
        for value in node:
            if isinstance(value, AST):
                value = self.visit(value, state=state)
                if value is None:
                    continue
                elif not isinstance(value, AST):
                    if isinstance(value, (list, tuple)):
                        new_values.extend(value)
                        continue
            new_values.append(value)
        return new_values
    def generic_visit(self, node, *, state=None):
        for field, old_value in iter_fields(node):
            if isinstance(old_value, list):
                #new_values = []
                #for value in old_value:
                #    if isinstance(value, AST):
                #        value = self.visit(value, state=state)
                #        if value is None:
                #            continue
                #        elif not isinstance(value, AST):
                #            if isinstance(value, (list, tuple)):
                #                new_values.extend(value)
                #                continue
                #    new_values.append(value)
                old_value[:] = self.visit_list(old_value, state=state)
            elif isinstance(old_value, AST):
                new_node = self.visit(old_value, state=state)
                if new_node is None:
                    delattr(node, field)
                else:
                    setattr(node, field, new_node)
        return node


# ============================================================================


stmt.__repr__ = expr.__repr__ = lambda self: ast.dump(self)

class LogicNum(expr):
    _fields = ('n',)


class LogicString(expr):
    _fields = ('s',)


class LogicSymbol(expr):
    _fields = ('name', 'owner', 'value')

    def __init__(self, name, owner, value=None):
        if value is None:
            value = LogicNone()
        super().__init__(name, owner, value)

    def __str__(self):
        if isinstance(self.owner, core.FaUnit):
            owner_name = self.owner.qualname()
        else:
            owner_name = repr(self.owner)
        return f'( . {owner_name} {self.name} )'


class LogicAtSymbol(expr):
    _fields = ('value',)


class LogicNone(expr):
    _fields = ()


class LogicExpr(expr):
    _fields = ('value',)


class QualName(expr):
    _fields = ('id',)

    def __add__(self, other):
        return QualName(self.id + str(other))


class SymbolName(expr):
    _fields = ('id',)


class CommandName(expr):
    _fields = ('id',)


class Contact(expr):
    _fields = ('op', 'symbol')

    def __init__(self, op, symbol):
        self.op = op
        self.symbol = symbol


class Inversion(expr):
    _fields = ()


class UnaryContact(expr):
    _fields = ('op', 'symbol')

    def __init__(self, op, symbol=None):
        self.op = op
        self.symbol = symbol


class BoolCmp(expr):
    _fields = ('op', 'left', 'right')


class BoolAnd(expr):
    _fields = ('values',)


class BoolOr(expr):
    _fields = ('values',)


class BoolNot(expr):
    _fields = ('operand',)


class Command(expr):
    _fields = ('mnemonic', 'args')  #, 'keywords')

    def __init__(self, mnemonic, args=None, keywords=None):
        self.mnemonic = mnemonic
        self.args = list(args) if args else []
        #self.keywords = list(keywords) if keywords else []


MPS = Command('MPS')
MRD = Command('MRD')
MPP = Command('MPP')


class Logic(stmt):
    _fields = ('body',)
    def __init__(self, body):
        self.body = body
    def __iter__(self):
        return iter(self.body)


class Block(stmt):
    _fields = ('test', 'body')

    #_attributes = ('lineno', 'col_offset')
    def __init__(self, test, body=None):
        if isinstance(test, If):
            body = test.body
            test = test.test
        self.test = test
        self.body = body

    def __iter__(self):
        return iter(self.body)

    # Logic인 경우에는 항상 확장을 한다.
    def append(self, v):
        if isinstance(v, Logic):
            self.body.extend(v.body)
        elif isinstance(v, (list, tuple)):
            self.body.extend(v)
        else:
            self.body.append(v)

    def extend(self, v):
        if isinstance(v, Logic):
            self.body.extend(v.body)
        else:
            self.body.extend(v)


class LineStatement(stmt):
    _fields = ('value',)


class JumpLabel(stmt):
    _fields = ('id',)


# ============================================================================


class LogicWriter:
    def __init__(self):
        self.f = StringIO()
        self._indent = 0

    def indent(self):
        self._indent += 1

    def dedent(self):
        assert self._indent > 0
        self._indent -= 1

    def write(self, data):
        indent_spaces = ' '*(self._indent * 4)
        self.f.write(data.replace('\n', '\n' + indent_spaces))

    def getvalue(self):
        return self.f.getvalue()


# ============================================================================

dotnum_re = re.compile(r'\.([0-9]+|[a-fA-F](?=(\W|$)))')

def listnum(m):
    n = m.group(1)
    if n.upper() in 'ABCDEF':
        n = int(n, 16)
    return '._{}'.format(n)

def replace_dotnum(s):
    return dotnum_re.sub(listnum, s)


class LookupWrapper:
    def __init__(self, unit, obj, level=0):
        self.unit = unit
        if isinstance(obj, core.VariableRef):
            self.obj = obj.lookup_value(level+1)
        else:
            self.obj = obj

    def getvalue(self, obj, name):
        try:
            owner, value = obj.lookup_variable(name)
            if isinstance(value, core.Variable):
                return core.VariableRef(owner, name, value)
            return value
        except AttributeError:
            # 속성이 아니면 디바이스인지 시도해 본다.
            try:
                return DEVICE(name)
            except DeviceValueError:
                pass
            raise

        # if isinstance(value, core.Variable):
        #     var, value = value, value.get()
        #     if not value:
        #         value = var.new()
        #         if not value:
        #             return name
        #         if var.local:
        #             # 로칼인 경우에는 멤버변수로 다시 등록한다.
        #             setattr(obj, name, var.copy(value))
        #         else:
        #             # 전역이면 값만 고친다.
        #             var.set(value)
        #     value = obj.lookup_value(value)

        #     if isinstance(value, AddressPool):
        #         return obj._mapping(name, value)

        # if isinstance(value, str):
        #     # 문자열이면 디바이스를 시도해 본다.
        #     try:
        #         return DEVICE(value)
        #     except DeviceValueError:
        #         pass

        # return value

    def __getattr__(self, name):
        # D0._4 새로운 비트표현, D0[[0]]을 대신한다.
        if len(name) == 2 and name[0] == '_' and name[1] in '0123456789':
            assert isinstance(self.obj, DEVICE)
            return self.obj + f'.{name[1]}'
        if len(name) == 1 and name in 'ABCDEFabcdef':
            assert isinstance(self.obj, DEVICE)
            #return f'{self.obj}.{name.upper()}'
            return self.obj + f'.{name}'
        return self.getvalue(self.obj, name)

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
            last = self.obj[-1]
            last = DEVICE(last) + index
            return self.obj[:-1] + (str(last),)

        if isinstance(self.obj, list):
            name = self.obj[index]
            if isinstance(name, core.FaUnit):
                return name
            return self.unit.lookup_value(name)

        return self.obj + index

    @classmethod
    def make(cls, node):
        return Call(Name('LW', Load()), [Name('unit', Load()), node, Name('level', Load())], [])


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

    #def visit_Name(self, node):
    #    name = node.id
    #    if name[:7] == '__dev__':
    #        return Device(name[7:])
    #    elif isdevice(name):
    #        return Device(name)
    #    else:
    #        return self._Attribute(self._unit(), node.id)
    
    # 201.03.07
    # 단별 확인을 위하여 수정.
    # F는 디바이스로 거의 사용하지 않으니까 F로 시작하는 것은 device로 해석하지 않도록 수정
    def visit_Name(self, node):
        name = node.id
        if name[:7] == '__dev__':
            return Device(name[7:])
        elif name[:1] != "F" and isdevice(name):
            return Device(name)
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

    def correct_syntax_error(self, expr, errinfo):
        #filename, line, column, source = errinfo
        #assert filename == '<devexpr>' and line == 1
        #assert expr == source
        #==================================================================
        # 3.10
        #==================================================================
        if len(errinfo) == 6:  # 3.10
            filename, line, column, source, end_line, end_column = errinfo
            error_source = source[column-1:end_column-1]
            if "." in error_source:
                column = column + error_source.rindex(".")
        else:
            filename, line, column, source = errinfo
        assert filename == '<devexpr>' and line == 1
        assert expr == source
        #==================================================================

        i = column - 1
        c = source[i]
        if c == '%':
            return DevExprCompiler._replace(source, i, '__dev__')
        elif c == '.':  # 3.8 
            i = i + 1
            if source[i] in '0123456789':
                return source[:i] + '_' + source[i:]
        elif c == '!':
            return DevExprCompiler._replace(source, i, '__bank__')
        elif c == '@':
            return DevExprCompiler._replace(source, i, '__at__.')
        elif c in '0123456789' and i > 0 and source[i - 1] == '.':
            return source[:i] + '_' + source[i:]
        elif c == '$':
            raise Exception('뱅크 표시가 $가 아니라 !로 바뀌었습니다')
            # return DevExprCompiler._replace(source, i, '__bank__')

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
        #print(filename)
        #print(ast_dump_tree(node))
        return compile(node, filename, 'eval')


class DevExprCache(dict):
    def __init__(self):
        self.load()

    @property
    def _cache_path(self) -> Path:
        _dir = core.FaObject.__builder__.output_dir / '.cache'
        os.makedirs(_dir, exist_ok=True)
        return _dir / 'devexpr'

    def load(self):
        # _cache_path = self._cache_path
        # if _cache_path.exists():
        #     with open(_cache_path, 'rb') as f:
        #         self.update(marshal.load(f))
        pass

    def save(self):
        # with open(self._cache_path, 'wb') as f:
        #     marshal.dump(dict(self), f)
        pass


class DevExprExecuter:
    def __init__(self):
        self.compiler = DevExprCompiler()
        self.expr_cache = DevExprCache()

    def eval(self, expr, unit=None, level=0):
        if expr not in self.expr_cache:
            self.expr_cache[expr] = self.compiler.compile(expr)
        code = self.expr_cache[expr]
        LW = self.compiler.wrapper
        return expr, eval(code, globals(), locals())


# ----------------------------------------------------------------------------


def iter_code(code):
    global iter_code
    from . import core
    iter_code = core.iter_code
    return iter_code(code)


class HyLogicCompiler:
    def visit_COMMENT(self, args):
        return LineStatement(args[0][1:-1])  # 따옴표 제거

    def visit_AND(self, args):
        return BoolAnd(args)

    def visit_OR(self, args):
        return BoolOr(args)

    def visit_NOT(self, args):
        return BoolNot(*args)

    def visit_CONTACT(self, args):
        return Contact(*args)

    def visit_PCONTACT(self, args):
        return UnaryContact(*args)

    def visit_INV(self, args):
        return UnaryContact('INV')

    def visit_MEP(self, args):
        return UnaryContact('MEP')

    def visit_MEF(self, args):
        return UnaryContact('MEF')

    def visit_COMPARE(self, args):
        return BoolCmp(*args)

    def visit_RUNG(self, args):
        return Block(args[0], args[1:])

    def visit_LABEL(self, args):
        return JumpLabel(*args)

    def visit_AT(self, args):
        assert len(args) == 1
        return f'@{args[0]}'

    def visit_COMMAND(self, mnemonic, args):
        return Command(mnemonic, args)

    def visit_do(self, args):
        return Logic(args)

    def visit_HyString(self, node):
        return f'"{node}"'

    def visit_HySymbol(self, node):
        return str(node)
        
    # def visit_HyList(self, node):
    #     #print(node)
    #     return f'list {node}'

    def visit_HyExpression(self, node):
        assert isinstance(node[0], HySymbol)
        symbol = self.visit_HySymbol(node[0])
        method_name = f'visit_{symbol}'
        method = getattr(self, method_name, None)
        args = [self.visit(x) for x in node[1:]]
        if method is not None:
            return method(args)
        return self.visit_COMMAND(symbol, args)

    def visit(self, node):
        method_name = f'visit_{node.__class__.__name__}'
        method = getattr(self, method_name)
        return method(node)

    # -----------------------------------------------------

    # 이미 만들어질 때부터 어휘 구분은 되어 있으므로
    # 굳이 문자열을 거치지 않고, 리스트를 바로 파싱한다.

    def compile_list(self, source):
        stack = [HyExpression([HySymbol('do')])]

        for token in iter_code(source):
            if isinstance(token, LogicSymbol):
                # link를 하지 않은 경우 그대로 전달된다.
                stack[-1].append(HySymbol(token.name))
                continue
            
            if not isinstance(token, str):
                # 현재 모든 token은 문자열이다.
                # 향후에는 Expression을 직접 표현하는 쪽으로....
                raise TypeError(f'처리할 수 없는 토큰입니다: {token!r}')

            token = token.strip()
            if not token:
                # newline()으로 추가된 줄바꿈이 대표적으로 이에 해당한다.
                continue

            if token == '(':  # Expression 시작
                newexp = HyExpression()
                stack[-1].append(newexp)
                stack.append(newexp)
            elif token == ')':  # Expression 끝
                stack.pop()
            elif token[:1] == '"':  # String 시작
                # 따옴표는 포함하지 않는다.
                stack[-1].append(HyString(token[1:-1]))
            else:
                stack[-1].append(HySymbol(token))

        assert len(stack) == 1
        logic = self.visit(stack[0])
        #print(logic)
        return logic

    # -----------------------------------------------------

    # 문자열로부터의 파싱

    def read(self, n=1):
        s = self.index
        e = self.index = s + n
        return self.data[s:e]

    def parse_string(self):
        s = self.index
        while True:
            e = self.data.find('"', self.index)
            self.index = e + 1
            if self.data[e - 1] == '\\':
                continue
            return HyString(self.data[s:e])

    sp = re.compile(r'[ \t\r\n\(\)]')

    def parse_symbol(self):
        s = self.index - 1
        m = self.sp.search(self.data, self.index)
        if m:
            e = self.index = m.start()
            return HySymbol(self.data[s:e])
        return HySymbol(self.data[s:])

    def compile_string(self, source):
        self.data = source
        self.index = 0
        stack = [HyExpression([HySymbol('do')])]
        while True:
            c = self.read()
            if not c:
                break
            if c in ' \t\r\n':  # SPACE
                continue
            if c == '(':  # Expression 시작
                newexp = HyExpression()
                stack[-1].append(newexp)
                stack.append(newexp)
            elif c == ')':  # Expression 끝
                stack.pop()
            elif c == '"':  # String 시작
                stack[-1].append(self.parse_string())
            else:
                stack[-1].append(self.parse_symbol())
        assert len(stack) == 1
        logic = self.visit(stack[0])
        #print(logic)
        return logic

    # -----------------------------------------------------

    # Hy의 파서 사용
    # 너무 느리다.

    def compile_hy(self, source):
        from hy.lex import hy_parse

        node = hy_parse(source)
        assert isinstance(node, HyExpression)
        assert isinstance(node[0], HySymbol) and node[0] == 'do'
        logic = self.visit(node)
        return logic


# ============================================================================


class NotToInvCompiler(ModeNodeTransformer):
    def visit_BoolNot(self, node):
        self.generic_visit(node)
        if not isinstance(node.operand, (BoolAnd, BoolOr)):
            return node
        return BoolAnd([node.operand, UnaryContact('INV')])


class OuterConditionNote:
    pass


class ILCompiler(ConditionalTransformer):
    def visit_str(self, node):
        return node

    # def visit_BoolOp(self, node):
    #     self.generic_visit(node)
    #     cls = BoolAnd if isinstance(node.op, And) else BoolOr
    #     return copy_location(cls(node.values), node)

    _cmpop_re_ = re.compile(r'(.*?)(<>|<=|>=|<|>|=)')
    _cmpop_not_ = {'=': '<>', '<>': '=', '<': '>=', '>': '<=', '<=': '>', '>=': '<'}
    def visit_BoolNot(self, node):
        # Not이 없어지도록 논리를 뒤집는다.
        # if log.is_debug:
        #     log.debug('다음의 Not을 제거한다.\n%s', util.astdump(node))
        # 복사본을 반환해야 한다.
        # 주어진 객체에 직접 Not을 하면
        # 그것이 또 다른 곳에서 참조되고 있을 수 있기 때문에
        # 그곳에서 논리가 반대가 되는 문제가 생긴다.
        def _not(operand):
            # not에 not은 하나마나
            # if isinstance(operand, UnaryOp) and isinstance(operand.op, Not):
            #     return operand.operand
            # not에 not은 하나마나
            if isinstance(operand, BoolNot):
                return operand.operand
            # 논리식이면 내부를 모두 not시키고, 자신은 반대로 된다.
            elif isinstance(operand, (BoolAnd, BoolOr)):
                # if log.is_debug:
                #     log.debug('식을 반대로 한다.')
                # 논리식을 반대로 한다.
                op = BoolOr if isinstance(operand, BoolAnd) else BoolAnd
                # 모든 값에 not을 적용시킨다.
                values = [_not(value) for value in operand.values]
                new_operand = op(values)
                # if log.is_debug:
                #     log.debug('뒤집은 결과\n%s', util.astdump(new_operand))
                return copy_location(new_operand, operand)
            elif isinstance(operand, Contact):
                op = operand.op.lower()
                if op in 'pf':
                    #op = 'p' if op == 'f' else 'f'
                    raise ValueError('not으로 묶인 펄스는 아직 지원하지 못한다.')
                elif op in 'i':
                    op = '' if op == 'i' else 'i'
                new_operand = Contact(op, operand.value)
                return copy_location(new_operand, operand)
            elif isinstance(operand, BoolCmp):
                m = self._cmpop_re_.match(operand.op)
                assert m != None
                op = m.group(1) + self._cmpop_not_[m.group(2)]
                new_operand = BoolCmp(op, operand.left, operand.right)
                return copy_location(new_operand, operand)
            else:
                if isinstance(operand, str):
                    operand = fix_missing_locations(Str(operand))
                return copy_location(Contact('i', operand), operand)
        remove_not = _not(node.operand)
        new_node = self.visit(remove_not)
        # if log.is_debug:
        #     log.debug('Not 제거 결과\n%s', dump(remove_not) if isinstance(remove_not, AST) else remove_not)
        return new_node

    def visit_Block(self, node):
        self.generic_visit(node)
        # test가 논리식이 아니면 And로 처리한다.
        if not isinstance(node.test, (BoolAnd, BoolOr)):
            node.test = BoolAnd([node.test])
        # Block안의 Block은 앞 조건을 이어받기 때문에
        # 앞 조건을 저장, 복구하는 명령(MPS, MRD, MPP)들이 사이사이에 있어야 한다.
        # 연속된 Command를 조건이 없는 Block으로 묶는다.
        # 이것은 저장, 복구 시점을 파악하기 위한 것이므로 나중에 다시 푼다.
        body = []
        cmds = []
        def regroup(stmts):
            nonlocal body, cmds
            for stmt in stmts:
                if isinstance(stmt, Command):
                    # 명령을 모은다.
                    cmds.append(stmt)
                elif isinstance(stmt, LineStatement):
                    # 블록안에는 주석을 둘 수 없으므로 제외시킨다.
                    # TODO: 앞이나 뒤의 명령 주석으로 처리할 것
                    pass
                elif isinstance(stmt, Logic):
                    regroup(stmt.body)
                elif isinstance(stmt, (list, tuple)):
                    regroup(stmt)
                elif isinstance(stmt, Block):
                    # 명령이 아닌 블록이므로
                    # 이제까지 모아진 명령을 조건없는 블록으로 묶는다.
                    if cmds:
                        body.append(Block(None, cmds))
                        cmds = []
                    # 블록의 조건에 OuterConditionNote을 추가해서
                    # 다른 블록에 포함됨을 표시한다.
                    # IL로 바꿀 때 'LD' 부분이 빠지도록 유도한다.
                    test = stmt.test
                    if isinstance(test, BoolAnd):
                        if isinstance(test.values[0], OuterConditionNote):
                            raise RuntimeError('컴파일된 것을 다시 컴파일하고 있습니다')
                        test.values.insert(0, OuterConditionNote())
                    else:
                        stmt.test = BoolAnd([OuterConditionNote(), test])
                    # 내용이 있는 블록만 포함시킨다.
                    if stmt.body:
                        body.append(stmt)
                else:
                    raise ValueError(f'로직에 사용할 수 없는 것입니다: {stmt!r}')
        regroup(node.body)
        if cmds:
            body.append(Block(None, cmds))

        # 조건없는 블록에 이어지는 블록을 하나로 합친다.
        # if m0:
        #     out, m0       <- ①
        #     if m1:        <- ②
        #         out, m1
        #     out, m2       <- ③
        #     if m3:        <- ④
        #         out, m3
        #     if m4:
        #         out, m4
        # ①과 ③은 자기 조건이 없기 때문에, ①과 ②, ③과 ④의 실행 조건이 같다.
        # 이런 것들을 찾아 ②는 ①, ④는 ③의 끝에 넣어서 하나로 만든다.
        stem_body = []
        no_condition_block = None
        for block in body:
            if not no_condition_block:
                if block.test == None:
                    no_condition_block = block
                stem_body.append(block)
            else:
                # 앞선 블록에 조건이 없으면 실행 조건에 변화가 없으므로
                # 앞 블록에 포함시켜서 stem_body에서는 보이지 않게 한다.
                no_condition_block.body.append(block)
                # 조건을 가진 블록이 포함되었으므로 더 이상 조건없는 블록이 아니다.
                no_condition_block = None

        # 블록이 비어 있는 경우 Noen을 돌려줘서 제거되게 한다.
        # 단 조건이라도 있다면 더미 명령을 넣어서라도 유지는 한다.
        mcount = len(stem_body)
        if mcount == 0:
            if node.test is None:
                return None
            body = stem_body = [Block(None, [Command('OUT', ['M0'])])]
            raise Exception('여기에 들어오는 건가?')
            mcount = 1

        # 결합명령을 끼워넣은 새로운 블록을 만든다.

        new_body = []
        def new_body_block_append(block):
            if block.test is None:
                # 조건이 없는 것은 다시 풀어 놓는다.
                new_body.extend(block)
            else:
                new_body.append(block)

        # 조건이 없는 첫 블록과 결합명령과의 관계
        # if m0:
        #                   <- ①
        #     out, m0       <- ②
        #                   <- ③
        #     if m1:        <- ④
        #         out, m1
        # ②는 조건이 없기 때문에 앞선 작업으로 ④가 ②의 끝에 붙어 있다.
        # 이 상태로 결합명령 처리를 하면  MPS는 ①에 들어가게 된다.
        # 이게 쉽다.
        # 하지만 멜섹개발툴은 MPS를 ③에 넣는다.
        # MPS의 위치가 어디든 실행 결과는 차이가 없다.

        # 아래 코드는 MPS를 ③에 넣기 위해 첫 블록의 결합을 푼다.
        if (mcount > 1 and _get_builder().use_insert_mps_after_command):
            first = stem_body[0]
            if first.test is not None and isinstance(first[-1], Block):
                stem_body[0] = first.pop()  # 합친 것을 꺼낸다.
                new_body_block_append(first)

            # stem_body = iter(stem_body)
            # if body[0].test is None:
            #     # 조건이 없는 블록이므로 풀어서 추가한다.
            #     new_body.extend(next(stem_body))
            #     mcount -= 1

        # # ①에 넣기
        # else:
        #     if stem_body[0].test is None:
        #         if mcount == 2:
        #             new_body.extend(stem_body[0])
        #             new_body.append(stem_body[1])
        #             #new_body_block_append(next(stem_body))
        #             mcount = 0
        #         elif mcount > 2:
        #             #
        #             stem_body[0].body.append(stem_body[1])
        #             mcount -= 1
        #     stem_body = iter(stem_body)

        # 결합명령을 끼워 넣는다.
        stem_body = iter(stem_body)
        if mcount == 1:
            # 남은게 하나 뿐이라면 그냥 추가하고 끝낸다.
            new_body_block_append(next(stem_body))
        elif mcount > 1:
            # 처음에 MPS, 끝에 MPP, 그 사이는 MRD를 넣는다.
            mcmds = chain((MPS,), repeat(MRD, mcount - 2), (MPP,))
            for mcmd, block in zip(mcmds, stem_body):
                new_body.append(mcmd)
                new_body_block_append(block)

        return Block(node.test, new_body)


class ILGenerator(ConditionalVisitor):
    def __init__(self, fileobj=sys.stdout):
        self._f = fileobj
        self._indent = 0

    def write(self, *args, **kwds):
        self._f.write(*args, **kwds)

    def newline(self):
        INDENT = '    '
        self._f.write('\n' + INDENT*self._indent)

    def enter(self):
        self._indent += 1

    def leave(self):
        self._indent -= 1

    def back(self, n=1):
        self._f.seek(self._f.tell() - n)

    def visit_Name(self, node):
        self.write(node.id)

    def visit_Num(self, node):
        self.write(f'K{str(node.n)}')

    def visit_int(self, node):
        self.write(f'K{str(node)}')

    def visit_Str(self, node):
        self.visit(node.s)

    def visit_Constant(self, node):  # 3.8
        # 3.8에서 Num, Str, Bytes, NameConstant Ellipsis를 대체한다.
        self.write(node.value)

    def visit_StrValue(self, node):
        self.write(f'"{node.s}"')

    def visit_str(self, node):
        if node[:1] == '%':
            self.write(node[1:].upper())
        else:
            self.write(node)

    def visit_Attribute(self, node):
        self.visit(node.value)
        self.write('.')
        self.write(node.attr)

    def visit_Index(self, node):
        self.visit(node.value)

    def visit_Subscript(self, node):
        self.visit(node.value)
        self.write('[')
        self.visit(node.slice)
        self.write(']')

    def visit_SymbolValue(self, node):
        self.write(node.value)

    def visit_Contact(self, node):
        self.visit(node.symbol)

    def visit_BoolCmp(self, node):
        self.visit(node.left)
        self.write(', ')
        self.visit(node.right)

    def visit_BoolOp(self, node):
        raise ValueError('not allowed node', node)

    def _BoolOp(self, node, op):
        values = node.values
        # 처음은 'LD', 나머지는 'AND' 혹은 'OR'다.
        ops = chain(('LD',), repeat(op, len(values) - 1))
        op_values = zip(ops, values)
        has_outer_condition = isinstance(values[0], OuterConditionNote)
        if has_outer_condition:
            # 외부 조건이 있다면 더미로 채워진 처음을 뺀다.
            next(op_values)
        for op, value in op_values:
            if isinstance(value, (BoolAnd, BoolOr)):
                self.visit(value)
                if op != 'LD':
                    self.newline()
                    self.write(op[:2] + 'B')
            elif isinstance(value, UnaryContact):
                if not (has_outer_condition or op == 'AND'):
                   raise LogicError('i(), p(), f()는 and의 두번째 이후에 와야 한다. 예) m0.0 and i()')
                self.newline()
                # UnaryContact의 심볼만 출력한다.
                # 자체가 AND 역할을 겸하므로 main op는 출력하지 않는다.
                self.visit(value.op)
                if value.symbol is not None:
                    self.write(' ')
                    self.visit(value.symbol)
            else:
                self.newline()
                self.write(op)
                # i f p = <> ... 등의 부가적인 op를 처리한다.
                if isinstance(value, (Contact, BoolCmp)):
                    subop = value.op.upper()
                    if op == 'AND' and subop == 'I':
                        self.back(1)  # ANDI가 아니라 ANI가 되도록 한다.
                    self.write(subop)
                self.write(' ')
                self.visit(value)

    def visit_BoolAnd(self, node):
        return self._BoolOp(node, 'AND')

    def visit_BoolOr(self, node):
        return self._BoolOp(node, 'OR')

    def visit_Command(self, node):
        self.newline()
        self.visit(node.mnemonic)
        #commas = chain(repeat(', ', len(node.args) - 1), ('',))
        #for arg, comma in zip(node.args, commas):
        if node.args:
            self.write(' ')
            for arg in node.args:
                self.visit(arg)
                self.write(', ')
            self.back(2)  # 마지막 쉼표를 지운다.

    def visit_LineStatement(self, node):
        comment = node.value
        if comment[:1] == ';':
            comment = comment[1:]
        star = comment[:1]
        if star == '*':
            comment = comment[1:]
        else:
            star = ''
        for line in comment.splitlines():
            self.newline()
            self.write(f';{star}')
            self.write(line)

    def visit_JumpLabel(self, node):
        self.newline()
        p = node.id
        if p[:1] == '%':
            p = p[1:]
        self.write(p)
        #self.write(':')

    def visit_Symbol(self, node):
        if node.value is None:
            self.write(node.name.upper())
        else:
            self.visit(node.value)

    def visit_Variable(self, node):
        self.write(node.get())

    def visit_VariableRef(self, node):
        #self.write(node.value)
        self.visit(node.value)

    def visit_FaDevice(self, node):
        comment = getattr(node, 'comment', '')
        device = '$({}:{})'.format(comment, node)
        self.write(device)

    def visit_DEVICE(self, node):
        self.write(str(node))

    def visit_Block(self, node):
        self.visit(node.test)
        self.enter()
        for cmd in node.body:
            self.visit(cmd)
        self.leave()


def toIL(logiclst):
    if not isinstance(logiclst, list):
        logiclst = [logiclst]

    f = io.StringIO()
    compiler = ILCompiler()
    generator = ILGenerator(f)

    # Not에 대해 INV로 변환할지 논리를 뒤집을지 고른다.
    use_not_to_inv = _get_builder().use_not_to_inv
    if use_not_to_inv:
        nottoinv_compiler = NotToInvCompiler()

    for i, logic in enumerate(logiclst):
        if use_not_to_inv:
            logic = nottoinv_compiler.visit(logic)
        logic = compiler.visit(logic)
        generator.visit(logic)

    f.truncate()
    il = f.getvalue()
    return il
