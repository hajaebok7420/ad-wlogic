import io
from io import StringIO
import logging
import ast
import astunparse
from ast import *
from functools import lru_cache

logger = logging.getLogger(__name__)

# ===------------------------------------------------------------===
#    Logic AST
# ===------------------------------------------------------------===

def _repr_node(self):
    stream = StringIO()
    stream.write(f'{self.__class__.__name__}(')
    for field in self._fields:
        value = getattr(self, field)
        stream.write(f'{field}={value!r}, ')
    stream.seek(stream.tell() - 2)
    stream.write(f')')
    stream.truncate()
    return stream.getvalue()

class LogicStmt(stmt):
    def __repr__(self):
        return _repr_node(self)

class LogicExpr(expr):
    def __repr__(self):
        return _repr_node(self)

class Logic(LogicStmt):
    _fields = ('body',)
    def __init__(self, body=None):
        if body is None:
            body = []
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

class Block(LogicStmt):
    _fields = ('test', 'body')
    def __iter__(self):
        return iter(self.body)

class LineStatement(LogicStmt):
    _fields = ('value',)

class JumpLabel(LogicStmt):
    _fields = ('id',)

class Command(LogicStmt):
    _fields = ('mnemonic', 'args')
    def __init__(self, mnemonic, args=None):
        self.mnemonic = mnemonic
        self.args = list(args) if args else []

class CommandGroup(LogicStmt):
    _fields = ('body',)

class ILBlock(LogicStmt):
    _fields = ('s',)

class Symbol(LogicExpr):
    _fields = ('name', 'value')

class Contact(LogicExpr):
    _fields = ('op', 'symbol')

class BoolCmp(LogicExpr):
    _fields = ('op', 'left', 'right')

class BoolAnd(LogicExpr):
    _fields = ('values',)

class BoolOr(LogicExpr):
    _fields = ('values',)

class BoolNot(LogicExpr):
    _fields = ('operand',)

class Inversion(LogicExpr):
    _fields = ()

class UnaryContact(LogicExpr):
    _fields = ('op', 'symbol')

class StrValue(LogicExpr):
    _fields = ('s',)

# ===------------------------------------------------------------===
#    helper
# ===------------------------------------------------------------===

def make_traceback(lineno=1, funcname='<module>', filename='<string>'):
    """ 주어진 모듈, 함수, 라인이 적용된 traceback을 만든다.
    예외가 발생한 위치를 다르게 하고 싶을 때
    이렇게 만들어진 traceback을 with_traceback에 전달함으로써
    출력되는 예외 정보에 필요로 하는 것이 나오도록 할 수 있다.
        raise Exception().with_traceback(make_traceback(100, 'function', 'module.py'))
    """
    attributes = {'lineno': lineno, 'col_offset': 0}
    body = [
        FunctionDef(funcname, arguments([], None, [], [], None, []),
            [Raise(Name('Exception', Load(), **attributes), None, **attributes)],
            [], None, **attributes),
        Expr(Call(Name(funcname, Load(), **attributes), [], [], **attributes), **attributes)
        ]
    code = compile(Module(body), filename, 'exec')
    try:
        exec(code)
    except Exception as exc:
        tb = exc.__traceback__
        while tb.tb_next is not None:
            tb = tb.tb_next
        return tb

def append_traceback(base_tb, append_tb):
    tb = base_tb
    while tb.tb_next is not None:
        tb = tb.tb_next
    last_code = tb.tb_frame.f_code
    append_code = append_tb.tb_frame.f_code
    if not (last_code.co_filename == append_code.co_filename
            and last_code.co_name == append_code.co_name
            and tb.tb_lineno == append_tb.tb_lineno):
        tb.tb_next = append_tb
    return base_tb

def get_attributes(node):
    attributes = {}
    for attr in node._attributes:  # ('lineno', 'col_offset')
        value = getattr(node, attr, None)
        if value is not None:
            attributes[attr] = value
    if logger.isEnabledFor(logging.DEBUG):
        logger.debug(f'{node}, {attributes}')
    return attributes

def search_attributes(node):
    if isinstance(node, AST):
        attributes = get_attributes(node)
        if not attributes:
            for name, child in iter_fields(node):
                attributes = search_attributes(child)
                if attributes:
                    break
    elif isinstance(node, list):
        for child in node:
            attributes = search_attributes(child)
            if attributes:
                break
        else:
            attributes = {}
    else:
        attributes = {}
    return attributes

def search_child_node(node, goal):
    def _search(node):
        if isinstance(node, goal):
            return True
        for child in iter_child_nodes(node):
            if _search(child):
                return True
        return False
    return _search(node)

# ===------------------------------------------------------------===
#    owner가 전달되는 Visitor
# ===------------------------------------------------------------===

class NodeOwnerVisiter:
    @lru_cache()
    def _get_method(self, name):
        return getattr(self, f'visit_{name}', self.generic_visit)
    def visit(self, node, owner):
        return self._get_method(node.__class__.__name__)(node, owner)
    def generic_visit(self, node, owner):
        for field, value in iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, AST):
                        self.visit(item, node)
            elif isinstance(value, AST):
                self.visit(value, node)

class NodeOwnerTransformer(NodeOwnerVisiter):
    def generic_visit(self, node, owner):
        for field, old_value in iter_fields(node):
            if isinstance(old_value, list):
                new_values = []
                for value in old_value:
                    if isinstance(value, AST):
                        value = self.visit(value, node)
                        if value is None:
                            continue
                        if isinstance(value, list):
                            new_values.extend(value)
                            continue
                    new_values.append(value)
                old_value[:] = new_values
            elif isinstance(old_value, AST):
                new_node = self.visit(old_value, node)
                if new_node is None:
                    delattr(node, field)
                else:
                    setattr(node, field, new_node)
        return node

# ===------------------------------------------------------------===
#    owner가 전달되는 Visitor
# ===------------------------------------------------------------===

class LogicUnparser(astunparse.Unparser):
    def _Contact(self, t):
        value = t.value
        if isinstance(value, FaBaseDevice):
            if value.varname:
                self.write(value.qualname())
            else:
                self.write(str(t.value))
        else:
            self.write(repr(t.value))
    def _BoolAnd(self, t):
        self.write('(')
        op = lambda: self.write(' and ')
        interleave(op, self.dispatch, t.values)
        self.write(')')
    def _BoolOr(self, t):
        self.write('(')
        op = lambda: self.write(' or ')
        interleave(op, self.dispatch, t.values)
        self.write(')')
    def _BoolNot(self, t):
        self.write('(not ')
        self.dispatch(t.operand)
        self.write(')')
    def _BoolCmp(self, t):
        self.write('(')
        self.dispatch(t.op)
        self.write(' ')
        self.dispatch(t.left)
        self.write(' ')
        self.dispatch(t.right)
        self.write(')')
    def _LineStatement(self, t):
        self.fill(';')
        self.write(str(t.value))
    def _JumpLabel(self, t):
        self.fill('; ')
        self.dispatch(t.id)
    def _Command(self, t):
        self.fill('')
        self.write(t.mnemonic)
        self.write(' ')
        sp = lambda: self.write(', ')
        interleave(sp, self.dispatch, t.args)
    def _Rung(self, t):
        self.fill('ld ')
        self.dispatch(t.test)
        self.enter()
        self.dispatch(t.body)
        self.leave()
    def _Logic(self, t):
        self.dispatch(t.body)

def logic_unparse(tree):
    v = io.StringIO()
    LogicUnparser(tree, file=v)
    return v.getvalue()
