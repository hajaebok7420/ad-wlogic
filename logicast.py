from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from dataclasses import dataclass
from ast import (
    parse as ast_parse, dump as ast_dump, unparse as ast_to_source,
    AST, iter_fields, copy_location, fix_missing_locations)
from .device import DEVICE
from .error import make_traceback


__all__ = [
    'ast_parse', 'ast_dump', 'ast_to_source', 'copy_location', 'fix_location', 'AST',
    'ModeNodeVisitor', 'ModeNodeGenerator', 'ModeNodeTransformer',
    'LogicError', 'AbandonVisit',
    'LyAST', 'LyTarget', 'LyBlock', 'LyRung', 'LyRungX', 'LyInclude',
    'LyCommand', 'LyComment', 'LyLabel', 'LyEmitBegin', 'LyEmitEnd',
    'LyAnd', 'LyOr', 'LyNot', 'LyContact', 'LyCompare', 'LyPulseContact', 'LyAt',
    'LySymbolValue', 'LyStr']


class LogicError(Exception):
    pass


class AbandonVisit(Exception):
    """현재의 방문을 포기한다.
    중단되는 것이 아니다. 다음 모드로 계속된다.

    `node`은 다음 방문부터 사용할 노드다. None이면 현재 노드를 유지한다.
    `skip`은 다음 방문 모드를 주어진 만큼 건너뛴다.
    """
    def __init__(self, node=None, skip=0):
        self.node = node
        self.skip = skip


class NodeVisitError(Exception):
    pass


@dataclass
class EmitInfo:
    filename: str = '<string>'
    funcname: str = '<module>'
    lineno: int = 1

    def full(self):
        return f'{self.filename} {self.lineno} {self.funcname}'

    def short(self):
        return f'{Path(self.filename).stem} {self.lineno} {self.funcname}'


class ModeNodeVisitor:
    def __init__(self, *, options=None):
        self.modes = ['visit']
        self.holds = []
        self.options = options if options is not None else {}
        self.emit_stack = [EmitInfo()]

    def emit_begin(self, *args, **kwds):
        emitinfo = EmitInfo(*args, **kwds)
        self.emit_stack.append(emitinfo)
        return emitinfo

    def emit_end(self):
        return self.emit_stack.pop()

    @contextmanager
    def mode(self, mode):
        self.modes.insert(0, f'visit_{mode}' if mode else 'visit')
        try:
            yield self
        finally:
            self.modes.pop(0)

    @contextmanager
    def upto(self, n):
        assert 0 < n < len(self.modes)
        self.holds.append(self.modes[:n])
        self.modes = self.modes[n:]
        try:
            yield self
        finally:
            self.modes = self.holds.pop() + self.modes

    @lru_cache()
    def _get_visitor(self, mode, node_name):
        return getattr(self, f'{mode}_{node_name}', None)

    @lru_cache()
    def _get_generic(self, mode):
        return getattr(self, f'{mode}_generic', None)

    def _get_node_name(self, node):
        return node.__class__.__name__

    def visit(self, node):
        """`self.modes`의 모드로 차례로 방문한다."""
        node_name = self._get_node_name(node)
        imodes = iter(self.modes)
        for mode in imodes:
            visitor = self._get_visitor(mode, node_name)
            if visitor is None:
                visitor = self._get_generic(mode)
                if visitor is None:
                    continue
            try:
                return visitor(node)
            except AbandonVisit as exc:
                if exc.node is not None:
                    node = exc.node
                if exc.skip > 0:
                    for _ in range(exc.skip):
                        try:
                            next(imodes)
                        except StopIteration:
                            break
            except NodeVisitError as ex:
                raise ex
            except:
                emitinfo = self.emit_stack[-1]
                lineno = node.lineno if hasattr(node, 'lineno') else emitinfo.lineno
                tb = make_traceback(lineno, emitinfo.funcname, emitinfo.filename)
                raise NodeVisitError('로직 처리중 예외가 발생했습니다').with_traceback(tb)
        return self.default_visit(node)

    def default_visit(self, node):
        return self.generic_visit(node)

    def _list(self, lst):
        for item in lst:
            if isinstance(item, AST):
                self.visit(item)

    def generic_visit(self, node):
        """정의된 방문자가 없을 때 호출된다."""
        for _, value in iter_fields(node):
            if isinstance(value, list):
                self._list(value)
            elif isinstance(value, AST):
                self.visit(value)


class ModeNodeGenerator(ModeNodeVisitor):
    def __init__(self, *, output=None, **kwds):
        super().__init__(**kwds)
        if output is not None:
            self.reset_output(output)

    def reset_output(self, output):
        self.output = output
        self._indent = 0

    @contextmanager
    def indent(self):
        self._indent += 1
        try:
            yield self
        finally:
            self._indent -= 1

    def write(self, text):
        newline = '\n' + '    '*self._indent
        self.output.write(text.replace('\n', newline))

    def newline(self):
        self.output.write('\n' + '    '*self._indent)

    def back(self, n=1):
        self.output.seek(self.output.tell() - n)


class ModeNodeTransformer(ModeNodeVisitor):
    def _list(self, lst):
        new_lst = []
        for value in lst:
            if isinstance(value, AST):
                value = self.visit(value)
                if value is None:
                    continue
                elif isinstance(value, (list, tuple)):
                    new_lst.extend(value)
                    continue
            new_lst.append(value)
        return new_lst

    def generic_visit(self, node):
        for field, old_value in iter_fields(node):
            if isinstance(old_value, list):
                old_value[:] = self._list(old_value)
            elif isinstance(old_value, AST):
                new_node = self.visit(old_value)
                if new_node is None:
                    delattr(node, field)
                else:
                    setattr(node, field, new_node)
        return node


def fix_location(new_node, old_node):
    return fix_missing_locations(copy_location(new_node, old_node))


def search_lastnode(node):
    lastnode = node
    while hasattr(lastnode, 'body'):
        lastnode = lastnode.body[-1]
    return lastnode


class LyAST(AST):
    _field_types = {}

    def __repr__(self):
        return ast_dump(self)


class LyBlock(LyAST):
    _fields = ('body',)


class LyTarget(LyAST):
    _fields = ('name', 'body')


class LyRung(LyAST):
    _fields = ('test', 'body')


class LyRungX(LyAST):
    """MPS, MRD, MPP를 추가한 컴파일된 렁"""
    _fields = ('test', 'body')


class LyAnd(LyAST):
    _fields = ('values',)


class LyOr(LyAST):
    _fields = ('values',)


class LyNot(LyAST):
    _fields = ('operand',)


class LyCompare(LyAST):
    _fields = ('op', 'left', 'right')


class LyContact(LyAST):
    _fields = ('op', 'value')


class LyPulseContact(LyAST):
    _fields = ('op', 'value')


class LyCommand(LyAST):
    _fields = ('mnemonic', 'operands')


class LyStr(LyAST):
    _fields = ('s',)


class LyComment(LyAST):
    _fields = ('text',)


class LyLabel(LyAST):
    _fields = ('id',)


class LyAt(LyAST):
    _fields = ('value',)


class IValueWrapper:
    pass


class LySymbolValue(LyAST, IValueWrapper):
    _fields = ('expr', 'value', 'type')

    def __init__(self, expr, value, type_=None):
        if isinstance(value, LySymbolValue):
            self.expr = value.expr
            self.value = value.value
            self.type = value.type_
        else:
            self.expr = expr
            self.value = value
            self.type = type_

    def __getattr__(self, name):
        value = getattr(self.value, name)
        return self.__class__(f'{self.expr}.{name}', value)

    def __getitem__(self, index):
        if isinstance(index, IValueWrapper):
            index = index.value
        value = self.value[index]
        return self.__class__(f'{self.expr}[{index}]', value)

    def __add__(self, other):
        if isinstance(other, IValueWrapper):
            other = other.value
        value = self.value + other
        return self.__class__(f'{self.expr}+{other}', value)

    def __call__(self, *args, **kwds):
        return self.value(*args, **kwds)

    @classmethod
    def from_(cls, obj, name, value, type_):
        qualname = obj.qualname()
        if qualname:
            qualname = qualname + '.'
        return cls(f'{qualname}{name}', value, type_)

    @classmethod
    def from_device(cls, device):
        return cls('', DEVICE(device))


class LyEmitBegin(LyAST):
    _fields = ('filename', 'funcname')


class LyEmitEnd(LyAST):
    _fields = ()


class LyInclude(LyAST):
    _fields = ('target',)

