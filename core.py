from __future__ import annotations

import sys
import os
import time
import io
import re
import ast
import csv
import inspect
import textwrap
import builtins
from contextlib import contextmanager
from pprint import pformat, pprint
from ast import (AST, iter_fields, arguments, copy_location,
    NodeVisitor, NodeTransformer, Module, FunctionDef, If, Raise, Expr,
    Name, Attribute, Not, Call, Load, USub, And,
    List, Tuple, Set)
from collections import OrderedDict, defaultdict
from functools import wraps, partial, lru_cache
from types import MethodType
from .device import DEVICE, isdevice, DeviceValueError
from . import proface
from .compiler import (ModeNodeVisitor, ModeNodeTransformer,
    DevExprExecuter, LogicSymbol, LogicString, LogicNum, LogicExpr, LogicAtSymbol)
from .error import LogicError, attribute_error
from .manager import AddressPool, new_address_pool
from .comment import char_width
from .logicast import *
from .preprocess import LogicCompiler
from .symbol import LookupList, FaLookupListDescriptor
from .utils import lookupattr


class CommandLineOptions(dict):
    def __getattr__(self, name: str):
        return self.get(name)


options = CommandLineOptions()


# ===------------------------------------------------------------===
#  Builder Manager
# ===------------------------------------------------------------===


class BuilderManager:
    def __init__(self):
        self.units_db = {}
        self.use_fullname_symbol = False
        self.use_not_to_inv = True
        self.use_insert_mps_after_command = False
        self.use_new_align_comment = False

    def register_unit(self, unit):
        fullname = unit.fullname()
        if fullname in self.units_db:
            old = self.units_db[fullname]
            raise IndexError(f'이미 등록되었습니다: name={fullname} old={old} new={unit}')
        self.units_db[fullname] = unit

    def find_unit(self, fullname):
        # fullname에 해당하는 유닛을 찾는다.
        return self.units_db.get(fullname, None)

# ===------------------------------------------------------------===
#  Logic Compiler
# ===------------------------------------------------------------===


class EmitMethod:
    def __init__(self, method):
        self.method = method


class CallStyleCommand:
    def __init__(self, mnemonic):
        self.mnemonic = mnemonic


def current_lineno(level=0):
    """이 함수를 호출한 곳의 줄번호를 구한다.
    level이 커지면 단계만큼 그 이전의 호출 위치를 구한다.
    """
    return sys._getframe(level + 1).f_lineno


def lineno(f):
    @wraps(f)
    def wrapper(self, *args, lineno=None, **kwds):
        if lineno is None:
            lineno = current_lineno(1)
        return f(self, *args, **kwds, lineno=lineno)
    return wrapper


class FaCode(list):
    _alias_list = []

    def __init__(self, *, unified_target: bool = False):
        super().__init__()
        # self.locals_stack = []
        # self.locals = _locals
        self.data = [[]]
        self.target_stack = []
        self.alarms = []
        self._bind_aliases()
        self.unified_target = unified_target

    @classmethod
    def _get_alias_list(cls):
        _alias_list = cls._alias_list
        if not _alias_list:
            for name in cls.__dict__:
                if name[:3] == 'do_':
                    _alias_list.append(name)
        return _alias_list

    def _bind_aliases(self):
        _aliases = self._aliases = {}
        for alias_name in self.__class__._get_alias_list():
            _aliases[f'_{alias_name[3:]}_'] = getattr(self, alias_name)
        return _aliases

    # def locals_push(self, _locals):
    #     self.locals_stack.append(self.locals)
    #     self.locals = _locals

    # def locals_pop(self):
    #     self.locals = self.locals_stack.pop()

    def append(self, *args):
        self.data[-1].extend(args)

    def extend(self, code):
        if isinstance(code, FaCode):
            assert len(code.data) == 1
            code = code.data[0]
        self.data[-1].extend(code)

    def block_begin(self, node):
        self.append(node)
        self.data.append(node.body)

    def block_end(self):
        if len(self.data) == 1:
            raise Exception('블록의 시작/끝 쌍이 맞지 않습니다.')
        self.data.pop()

    def target_push(self, name: str):
        if self.unified_target:
            # _item을 제외한 모든 타켓을 main으로 통합한다.
            if not name.endswith('_item'):
                if name.endswith('_sbrt'):
                    name = "main_sbrt"
                else:
                    name = "main"
        self.target_stack.append(name)
        self.block_begin(LyTarget(name, []))

    def target_pop(self):
        self.block_end()
        self.target_stack.pop()

    @contextmanager
    def target(self, target):
        self.target_push(target)
        try:
            yield self
        finally:
            self.target_pop()

    @contextmanager
    def subroutine(self, target=None):
        if target is None:
            for prev_target in reversed(self.target_stack):
                tail = prev_target[-5:]
                if tail != '_sbrt' and tail != '_item':
                    target = prev_target
                    break
            else:
                target = ''
        # target의 끝이 _sbrt가 되도록 한다.
        if target[-5:] != '_sbrt':
            target = target + '_sbrt'
        self.target_push(target)
        try:
            yield self
        finally:
            self.target_pop()

    def logic(self, s, unit):
        code = LogicCompiler().compile_string(s)
        lns = dict(self=unit, code=self)  # local namespace
        lns.update(self._aliases)
        exec(code, globals(), lns)
        # node = src_cached_parse(textwrap.dedent(s))

    @classmethod
    def do_SYMDESC(cls, *args, filename, lineno, **kwds):
        return FaSymbolFactory(*args, **kwds)

    @classmethod
    def do_UNITDESC(cls, *args, filename, lineno, **kwds):
        return FaUnitFactory(*args, **kwds)

    @classmethod
    def lookup_expr(cls, obj, expr, *, lineno=None):
        value = obj.lookup_value(expr)
        if isinstance(value, DEVICE):
            value = LySymbolValue.from_(obj, expr, value, "BOOL")
        return value

    @classmethod
    def do_STRING(cls, obj, s, *, lineno):
        if s[:2] == "$(" and s[-1:] == ")":
            return _lookup_expr(obj, s[2:-1])
        if s[:1] == '$':
            return LyStr(s[1:])
        if s[:1] == '%':
            return LySymbolValue.from_device(s)
        # if s[:1] == '#':
        #     return cls.do_LOOKUP(obj, s, lineno=lineno)
        return s

    @classmethod
    def _lookup(cls, obj, name):
        try:
            owner, value = lookupattr(obj, name)
        except AttributeError:
            try:
                return LySymbolValue.from_device(name)
            except DeviceValueError:
                pass
            raise
        type_ = None
        if isinstance(value, Variable):
            type_ = value.type
            value = owner.lookup_value(value.expr)
        if isinstance(value, (DEVICE, LookupList)):
            value = LySymbolValue.from_(owner, name, value, type_)
        return value

    @classmethod
    def do_LOOKUP(cls, obj, name, *, lineno):
        return cls._lookup(obj, name)

    _builtins = dict(
        print=print,
        breakpoint=breakpoint)

    @classmethod
    def do_FLOOKUP(cls, obj, name, *, lineno):
        for prefix in ('emit_', 'step_'):
            try:
                _owner, value = lookupattr(obj, f'{prefix}{name}')
                return EmitMethod(value)
            except AttributeError:
                continue
        if name in cls._builtins:
            return cls._builtins[name]
        return CallStyleCommand(name)
        raise attribute_error(obj, name)

    @classmethod
    def do_ILOOKUP(cls, obj, index, *, lineno):
        return obj[index]

    def do_AND(self, *values, lineno):
        return LyAnd(list(values), lineno=lineno)

    def do_OR(self, *values, lineno):
        return LyOr(list(values), lineno=lineno)

    def do_NOT(self, operand, *, lineno):
        return LyNot(operand, lineno=lineno)

    def _get_size_op(self, *args):
        for arg in args:
            if hasattr(arg, 'type') and 'DINT' in str(arg.type):
                return 'D'
        return ''

    def do_COMPARE(self, op, left, right, *, lineno):
        size_op = self._get_size_op(left, right)
        if size_op == 'D' and op[:1] != 'D':
            op = f'D{op}'
        return LyCompare(op, left, right, lineno=lineno)

    def do_CONTACT(self, op, value, *, lineno):
        return LyContact(op, value, lineno=lineno)

    def do_PCONTACT(self, op, value=None, *, lineno):
        return LyPulseContact(op, value, lineno=lineno)

    def do_AT(self, value, *, lineno):
        return LyAt(value, lineno=lineno)

    def do_SOURCE(self, filename, funcname, *, lineno):
        self.append(LyEmitBegin(filename, funcname, lineno=lineno))

    def do_SRCEND(self, *, lineno):
        self.append(LyEmitEnd(lineno=lineno))

    _logic_test = (LyAnd, LyOr, LyNot)

    def do_RUNG(self, test, *, lineno):
        # if not isinstance(test, (LyAnd, LyOr, LyNot)):
        #     test = self.AND([test])
        test = self.do_AND(test, lineno=lineno)
        self.block_begin(LyRung(test, [], lineno=lineno))

    def do_END(self, **kwds):
        self.block_end()

    def _macro_emit(self, *args, **kwds):
        unit = args[0]
        if not isinstance(unit, FaUnit):
            raise ValueError(f'emit! 명령의 인수는 FaUnit이어야 합니다: {unit!r}')
        emit = getattr(unit, 'EMIT', None)
        if emit:
            emit(code=self)

    _macro_command_table_ = {
        "emit!": _macro_emit,
    }

    def _macro_command(self, macro_name: str, *args, lineno=None, **kwds):
        macro = self._macro_command_table_.get(macro_name, None)
        if not callable(macro):
            raise Exception(f"처리할 수 없는 매크로: {macro_name}")
        return macro(self, *args, **kwds)

    def do_COMMAND(self, mnemonic, *operands, lineno, **kwds):
        if isinstance(mnemonic, str) and mnemonic.endswith('!'):
            return self._macro_command(mnemonic, *operands, lineno=lineno, **kwds)
        self.append(LyCommand(mnemonic, list(operands), lineno=lineno))

    def do_CALL(self, func, *args, lineno, **kwds):
        if isinstance(func, EmitMethod):
            # 첫 인수로 code를 덧붙여서 호출한다.
            return func.method(self, *args, **kwds)
        if isinstance(func, CallStyleCommand):
            return self.do_COMMAND(func.mnemonic, *args, lineno=lineno)
        if callable(func):
            return func(*args, **kwds)
        raise ValueError(f'함수가 아닙니다: {func!r}')

    def do_LABEL(self, label, *, lineno):
        self.append(LyLabel(label, lineno=lineno))

    def do_COMMENT(self, text, *, lineno):
        self.append(LyComment(text, lineno=lineno))

    def do_ALARM(self, unit, exc, cause, *, lineno, **kwds):
        alarm = (unit, exc, cause)
        self.alarms.append(alarm)
        unit.line.add_alarm(alarm)
        self.do_COMMAND('out', exc, lineno=lineno)

    @lineno 
    def lookup(self, obj, name, *, lineno=None):
        return self.do_LOOKUP(obj, name, lineno=lineno)

    @lineno 
    def and_(self, *values, lineno=None):
        if len(values) == 1 and isinstance(values[0], (list, tuple)):
            values = values[0]
        return self.do_AND(*values, lineno=lineno)

    @lineno
    def or_(self, *values, lineno=None):
        if len(values) == 1 and isinstance(values[0], (list, tuple)):
            values = values[0]
        return self.do_OR(*values, lineno=lineno)


class FaCodes(dict):
    def __init__(self, code=None):
        super().__init__()
        self.targets = {}  # main target only
        if code is not None:
            self.append_code(code)

    def get_code(self, name):
        main = self.get(name, None)
        sub = self.get(name + '_sbrt', None)
        return main, sub

    def get_target(self, name):
        try:
            return self[name]
        except KeyError:
            new_target = LyTarget(name, [])
            self[name] = new_target
            suffix = name[-5:]
            if suffix != '_item':
                if suffix == '_sbrt':
                    name = name[:-5]
                self.targets[name] = name
            return new_target

    def append_target(self, target):
        self.get_target(target.name).body.extend(target.body)

    def append_code(self, code, default_target='main'):
        assert isinstance(code, LyBlock)
        def _split(name, lst):
            if name == '':
                name = default_target
            elif name == '_sbrt':
                name = default_target + '_sbrt'
            body = self.get_target(name).body
            for node in lst:
                if isinstance(node, LyTarget):
                    _split(node.name, node.body)
                else:
                    body.append(node)
        _split('', code.body)

    def update_codes(self, codes: FaCodes):
        for name, target in codes.items():
            self.append_target(target)


class FaObjs(list):
    def __init__(self, *args):
        super().__init__(*args)

    def link(self):
        for obj in self:
            obj[0].render()


class Comments(list):
    def __init__(self, *args):
        super().__init__(*args)

    def append(self, *args):
        super().append(list(args))


def let(*args, **kwds):
    first = args[0]
    if isinstance(first, str):
        return Variable(*args, **kwds)
        # return FaSymbolFactory(*args, **kwds)
    if isinstance(first, type) and issubclass(first, FaUnit):
        return FaUnitFactory(*args, **kwds)
    if callable(first):
        return first(*args[1:], **kwds)
    raise TypeError(f'{type(first)!r} 형은 처리할 수 없습니다')


# ===------------------------------------------------------------===
#  Variable
# ===------------------------------------------------------------===


class VariableNotFound(Exception):
    def __init__(self, *args):
        super().__init__('알 수 없는 변수:', *args)


from .symmngr import SymbolManager


class VariableAllocator:
    symmngr = None

    # def __new__(cls, *args, timer=2000, alarm=10100, pointer=1000, **kwargs):
    #     cls.globals = {}
    #     cls.timer = timer
    #     cls.alarm = alarm
    #     # 경고는 알람을 끝에서 1씩 줄이면서 할당한다.
    #     cls.message = alarm + 1000
    #     cls.pointer = pointer
    #     cls.integer = 22000
    #     cls.bits = 22000
    #     cls.bit = 0
    #     return super().__new__(cls)

    # @classmethod
    # def _new(cls, var):
    #     new_var = None
    #     if var.type == 'TIMER':
    #         new_var = 'T%d' % cls.timer
    #         cls.timer += 1
    #     elif var.type == 'ALARM' or var.type == 'WARNING':
    #         new_var = 'M%d' % cls.alarm
    #         cls.alarm += 1
    #     elif var.type == 'MESSAGE':
    #         cls.message -= 1
    #         new_var = 'M%d' % cls.message
    #     elif var.type == 'INT':
    #         new_var = 'D%d' % cls.integer
    #         cls.integer += 1
    #     elif var.type == 'DINT':
    #         new_var = 'D%d' % cls.integer
    #         cls.integer += 2
    #     elif var.type == 'POINTER':
    #         new_var = 'P%d' % cls.pointer
    #         cls.pointer += 1
    #     else:
    #         raise Exception('자동할당할 수 없는 타입입니다.', var)
    #     return new_var

    # @classmethod
    # def new(cls, var, qualname):
    #     try:
    #         return cls._new(var, qualname)
    #     except AttributeError:
    #         raise Exception('{}가 초기화되지 않았습니다.'.format(cls.__name__))

    @classmethod
    def new(cls, var, qualname):
        return cls.symmngr.new_variable(qualname, var.type)


_variable_index_expr_re = re.compile(r'^(\w+)\[(.+)\]$')


class LastVariable:
    def __init__(self, expr, type, count):
        m = _variable_index_expr_re.match(expr)
        if m:  # xxx[yyy]
            if m.group(1) == 'id':  # id[yyy]
                self.fmt = 'id[{}]'
                self.device = DEVICE(m.group(2))
            else:
                raise Exception(f'\'{expr}\' 표현은 점진적 할당의 기준으로 쓸 수 없습니다')
        else:  # 디바이스 자체
            self.fmt = '{}'
            self.device = DEVICE(expr)
        self.type = type
        # 설정된 마지막 디바이스가 점유한 크기
        # 다음 디바이스를 할당할 때 얼마를 진행할지의 기준이 된다.
        self._count_to_size(count)

    def _count_to_size(self, count):
        if self.type.upper() in ('DINT', 'DWORD'):
            self.size = count * 2
        else:
            self.size = count

    def next(self, expr, type, count):
        # TODO: type이 달라진 경우에 대한 처리를 고민할 것!
        if expr == 'next':
            size = self.size
        else:  # last+?
            size = int(expr[4:])
        self.type = type
        self._count_to_size(count)
        # size만큼 더해진 디바이스를 계산해서 돌려준다.
        # 계산된 다음 디바이스는 새로운 기준이 된다.
        self.device = self.device + size
        return self.fmt.format(self.device)


class Variable:
    _count_ = 0
    _last_ = None

    def __new__(cls, *args, **kwds):
        # 모든 변수에 고유번호를 부여한다.
        self = super().__new__(cls)
        self._id_ = Variable._count_
        Variable._count_ += 1
        return self

    def __init__(self, type, expr=None, count=None, local=True):
        self.type = type
        if count is None:
            count = 1
        elif not isinstance(count, int):
            try:
                count = int(count)
            except:
                raise ValueError(f'변수의 count로 사용할 수 없습니다: {count}')
        self.count = count
        if expr is not None:
            expr = self.check_last(expr, type, count)
        self._expr = expr
        self.local = local

        #self._get_declare_lineno()

    def _get_declare_lineno(self):
        # 디버깅을 위해 변수가 선언된 곳을 찾는다.
        deep = 2
        while True:
            caller_frame = sys._getframe(deep)
            # 현 단계가 정보로서의 가치가 없다면 한 단계 더 올라간다.
            f_code = caller_frame.f_code
            if not (f_code.co_name == '__init__'
                    or f_code == FaUnit.replace.__code__
                    or f_code == Variable.copy.__code__):
                break
            deep += 1
        self._filename = caller_frame.f_code.co_filename
        self._lineno = caller_frame.f_lineno

    @property
    def expr(self):
        return self._expr

    @expr.setter
    def expr(self, value):
        self._expr = value

    def check_last(self, expr, type, count):
        if isinstance(expr, str) and len(expr) >= 4 and expr[:4] in ('last', 'next'):
            if not isinstance(self._last_, LastVariable):
                raise ValueError('점진적 할당 표현은 앞 서 기준이 있어야 합니다')
            return self._last_.next(expr, type, count)
        try:
            # 주의: 그냥 self._last_라고 하면 인스턴스 변수가 만들어진다.
            self.__class__._last_ = LastVariable(expr, type, count)
        except:
            self.__class__._last_ = None
        return expr

    def set(self, value):
        self._expr = value

    def get(self, obj=None, name=None):
        if (self._expr is None) and (obj is not None) and (name is not None):
            if obj is None:
                owner_name = ""
            else:
                owner_name = f"{obj.fullname()}."
            if name is None:
                qualname = f"{owner_name}VARIABLE_{self._id_:08d}"
            else:
                qualname = f"{owner_name}{name}"
            value = self.new(qualname)
            if value is not None:
                # return name
                if self.local:
                    # 로칼인 경우에는 멤버변수로 다시 등록한다.
                    obj.replace(name, value)
                    #setattr(obj, name, self.copy(value))
                else:
                    self.set(value)
            return value

        return self._expr

    def new(self, qualname):
        return VariableAllocator.new(self, qualname)

    def copy(self, value=None):
        if not value:
            value = self.expr
        return self.__class__(self.type, value, self.count, self.local)

    def __repr__(self):
        return f'{self.__class__.__name__}(type={self.type!r}, expr={self._expr!r}, count={self.count!r}, local={self.local!r})'

    def __str__(self):
        return repr(self)


class VariableRef:
    def __init__(self, owner, name, variable):
        self.owner = owner
        self.name = name
        self.variable = variable

    def get(self):
        return self.variable.get(self.owner, self.name)

    def lookup_value(self, level=0):
        value = self.owner.lookup_value(self.get(), level)
        if isinstance(value, AddressPool):
            return self.owner._mapping(self.name, value, self.variable)
        return value

    def symbol(self):
        return LogicSymbol(self.name, self.owner)


class VariableDescriptor(Variable):
    def __init__(self, type, expr):
        super().__init__(self, type, expr)
        self.name = None
        self.type = type
        self.expr = expr

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return None

    def __set__(self, instance, value):
        pass

    def __delete__(self, instance):
        pass


class BoolVariable(VariableDescriptor):
    def __init__(self, expr):
        super().__init__('BOOL', expr)


class IntVariable(VariableDescriptor):
    def __init__(self, expr):
        super().__init__('INT', expr)


class DIntVariable(VariableDescriptor):
    def __init__(self, expr):
        super().__init__('DINT', expr)


class 변수(Variable):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


class FaStructure:
    def _embed(self, target):
        vars = []
        for name, variable in self.__class__.__dict__.items():
            if isinstance(variable, Variable):
                if hasattr(target, name):
                    raise ValueError(f'이미 정의되어 있습니다 {target!r} {name!r}')
                vars.append(name)
                setattr(target, name, variable)
        return vars


# ===------------------------------------------------------------===
#  FaObject
# ===------------------------------------------------------------===


class FaObject:
    pass


class FaDevice(FaObject):
    pass


class FaUnitFactory:
    def __init__(self, unitcls, *args, **kwargs):
        self.unitcls = unitcls
        self.args = args
        self.kwargs = kwargs

    def new(self, parent):
        return self.unitcls(*self.args, parent=parent, **self.kwargs)


class UniqueList():
    def __init__(self, symbols):
        self.symbols = symbols

    def __iter__(self):
        return iter(self.symbols.keys())

    def append(self, name):
        if name not in self.symbols:
            self.symbols[name] = name

    def extend(self, names):
        for name in names:
            self.append(name)


class FaMetaClass(type):
    # 3.7 이후 버전은 사전의 순서가 보장되므로 더 이상 필요없다.
    # @classmethod
    # def __prepare__(metacls, name, bases):
    #     return OrderedDict()

    def __new__(metacls, clsname, bases, clsdict):
        symbols = {}
        # factories = {}
        steps = {}
        for base in bases:
            if hasattr(base, '_symbols_'):
                symbols.update(base._symbols_)
            # if hasattr(base, 'factories'):
            #     factories.update(base.factories)
            if hasattr(base, '_steps_'):
                steps.update(base._steps_)
        clsdict['_symbols_'] = symbols
        # clsdict['_factories_'] = factories
        clsdict['_steps_'] = steps
        clsdict['vars'] = UniqueList(symbols)

        for name, value in clsdict.items():
            if value is None or isinstance(value, (Variable, FaObject, FaUnitFactory)):
                symbols[name] = value
                # if isinstance(value, FaUnitFactory):
                #     factories[name] = value
            if name[:5] == 'step_' and callable(value):
                steps[name[5:]] = value

        cls = type.__new__(metacls, clsname, bases, clsdict)

        # __init_subclass__가 type.__new__에서 처리되기 때문에
        # vars를 생성하기 전에 처리되므로 그 상태에서 vars를 다루게 되면
        # 상위의 vars를 조작하게 된다.
        # 그렇다고 이 루틴으로 미루면 __init_class__ 동안 cls에 추가된 것은
        # clsdict가 아니라 c.__dict__에 들어간다.
        # 이래저래 꼬이기 때문에 clsdict가 아니라 c.__dict__를 검사해야 한다.
        #symbols = cls._symbols_
        # factories = cls._factories_
        #steps = cls._steps_
        # cls.vars = UniqueList(symbols)
        # for name, value in cls.__dict__.items():
        #     # if value is None or isinstance(value, (Variable, FaObject, FaUnitFactory)):
        #     #     symbols[name] = value
        #     #     # if isinstance(value, FaUnitFactory):
        #     #     #     factories[name] = value
        #     if name[:5] == 'step_' and callable(value):
        #         steps[name] = value

        cls._step_init(steps)

        return cls

    def _step_init(cls, steps):
        step_count = cls.step_count = len(steps)
        if step_count > 0:
            cls.step_status = let('INT', 'd')
            cls.step_running = let('BOOL', f'step_status.0')
            # cls.step_active = let('BOOL', f'step_status.1')
            # cls.step_check = let('BOOL', f'step_status.2')
            # cls.step_changed = let('BOOL', f'step_status.3')
            # cls.step_timeover = let('BOOL', f'step_status.4')
            # cls.step_timer = let('INT', 'd')
            devs_count = (step_count + 15) // 16
            cls.step_bits = let('INT', 'd', devs_count)
            # cls.step_previous = let('INT', 'd', devs_count)
            for i, (name, method) in enumerate(steps.items()):
                setattr(cls, f'{name}', let('BOOL', f'step_bits[[{i}]]'))

    def __setattr__(cls, name, value):
        # if isinstance(value, (FaSymbolFactory, FaUnitFactory, Variable)):
        if isinstance(value, (Variable, FaObject, FaUnitFactory)):
            if hasattr(value, '__set_name__'):
                value.__set_name__(cls, name)
            cls._symbols_[name] = value
        return super().__setattr__(name, value)

    # def __call__(metacls, *args, **kwargs):
    #     #print('클래스 만들기', metacls, args, kwargs)
    #     obj = super().__call__(*args, **kwargs)
    #     #print(repr(obj))
    #     return obj


class FaObject(metaclass=FaMetaClass):  # pylint: disable=function-redefined
    # __builder__ = BuilderManager()
    # vars = []
    # factories = []
    # _lookup_cache = {}

    def __init__(self, *, parent=None):
        super().__init__()


def is_inclassdef(n=2):
    ''' 클래스 정의 중에 있는지 확인한다.
        보장되는 정확한 방법이 아니다. 버전에 따라 다를 수 있다.

        class Class:
            ...
            여기서 호출되는지 확인한다.
            ...
    '''
    return '__qualname__' in sys._getframe(n).f_locals


class LookupCache(dict):
    pass


class LookupError(AttributeError):
    pass


_lookup_executer = DevExprExecuter()


class StepItem:
    def __init__(self, name, method, index):
        self.name = name
        self.method = method
        self.index = index

    def __repr__(self):
        return f'{self.__class__.__name__}({self.name!r}, {self.method}, {self.index})'


class StepDict(dict):
    def __init__(self):
        super().__init__()
        self.list = []

    def end(self):
        self.list = list(self.values())

    def append(self, name, method, index):
        self[name] = StepItem(name, method, index)

    def thisstep(self, name):
        return self[name]

    def nextstep(self, name):
        thisstep = self[name]
        nextstep_index = thisstep.index + 1
        if nextstep_index < len(self):
            return self.list[nextstep_index]
        return None


class FaUnit(FaObject):
    __pou_type__ = 'UNIT'
    __external_unit__ = False
    _unit_count_ = 0

    #id = FaLookupValueDescriptor()
    x = FaLookupListDescriptor()
    y = FaLookupListDescriptor()

    @classmethod
    def _default_name(cls):
        unitno = FaUnit._unit_count_
        FaUnit._unit_count_ += 1
        return f'{cls.__name__}_{unitno:04d}'

    def __new__(cls, *args, **kwargs):
        self = super().__new__(cls)
        self.parent = None
        self.name = cls._default_name()
        self.symbols = {}
        for name, symbol in cls._symbols_.items():
            if isinstance(symbol, Variable):
                setattr(self, name, symbol.copy())
            if isinstance(symbol, FaUnitFactory):
                setattr(self, name, symbol.new(self))
            if isinstance(symbol, FaUnit):
                symbol.set_parent(self)
                setattr(self, name, symbol)
        steps = self.steps = StepDict()
        for i, (name, method) in enumerate(cls._steps_.items()):
            steps.append(name, method, i)
        steps.end()
        self._lookup_cache = LookupCache()
        return self

    def __init__(self, *args, name=None, parent=None, **kwargs):
        #log.debug(f'init self={self} args={args} parent={parent} kwargs={kwargs}')
        # super().__init__(parent=parent)
        unitname = name
        for name, value in kwargs.items():
            self.replace(name, value)
        if unitname is not None:
            self.name = unitname
        if parent is not None:
            self.set_parent(parent)
        self.comments = Comments()
        # TODO: 상위생성자를 호출하지 않는 객체들이 있다. 동시넘겨주기스텝? 확인요!

    def __setattr__(self, name, value):
        if isinstance(value, (Variable, FaUnit)):
            self.symbols[name] = value
        return super().__setattr__(name, value)

    def set_parent(self, parent):
        self.parent = parent

    def ichildren(self):
        # for name, value in vars(self):
        #     if isinstance(value, FaUnit) and value.parent is self:
        #         yield name, value
        for name in self.vars:
            var = getattr(self, name)
            if isinstance(var, FaUnit):
                var.name = name
                yield name, var

    def _reorder_symbols(self, new_order, remove=False):
        org_symbols = self.symbols
        new_symbols = {}
        for name in new_order:
            new_symbols[name] = org_symbols[name]
        if not remove:
            new_symbols.update(org_symbols)
        self.symbols = new_symbols

    def replace(self, name, value):
        if type(value) == str:
            # TODO: 다시 설정하는 값은 Variable 타입으로 제한되는데....
            # 보강이 필요해 보인다.
            var = getattr(self, name, None)
            # getattr에 Variable를 default로 설정하는 경우
            # 실제로 name이 None인 경우 예외를 발생시킨다.
            # 물론 다른 타입이어도 예외를 발생시키겠지만,
            # None은 굳이 예외를 일으킬 이유가 없을 것 같아서
            # 분리시켜서 없거나 None인 경우에 같이 대응할 수 있도록 했다.
            if not var:
                var = Variable('BOOL')
            # 새로운 Variable을 만들어야 한다.
            # 내부 value만 고치면 변수 자체는 공유되므로 값을 덮어쓰게 된다.
            value = var.copy(value)
        setattr(self, name, value)

    def _get_pool_name(self, bank):
        return f'_pool_{bank}_'

    def _new_pool(self, bank, begin, pool_name=None):
        pool = new_address_pool(bank, begin)
        return self._set_pool(bank, pool, pool_name)

    def _set_pool(self, bank, pool, pool_name=None):
        assert isinstance(pool, AddressPool)
        if pool_name is None:
            pool_name = self._get_pool_name(bank)
        setattr(self, pool_name, pool)
        return pool

    def _get_pool(self, bank):
        ''' 디바이스를 순서대로 할당하는 AddressPool 객체를 얻거나
            필요한 경우 새로 만든다.

            유닛에 id가 있으면,
            우선은 만들어진 것을 찾고, 없으면 id를 기반으로 새로 만든다.
            id가 없으면
            전체 소유 구조에서 해당 풀을 찾고, 없으면 예외를 발생시킨다.
        '''
        pool_name = self._get_pool_name(bank)
        if hasattr(self, 'id') and bank in ('m', 'l', 'd', 'r', 'zr'):
            try:
                return getattr(self, pool_name)
            except AttributeError:
                id = self.lookup_value('id')
                return self._new_pool(bank, id, pool_name)
        else:
            try:
                owner, pool = self.lookup_variable(pool_name)
                return pool
            except AttributeError:
                raise ValueError(f'어드레스풀이 없습니다: {self!r} {bank!r}')
                # return self._new_pool(bank, 0, pool_name)

    def _mapping(self, name, pool, variable=None):
        if variable is None:
            variable = getattr(self.__class__, name)
        assert isinstance(variable, Variable)
        newdev = pool.allocate(variable.type, variable.count)
        # 객체 속성으로 등록해서 값을 고정시킨다.
        setattr(self, name, newdev)
        return newdev

    def qualname(self):
        if self.parent:
            parent_name = self.parent.qualname()
            if parent_name:
                return f'{parent_name}.{self.name}'
        return self.name

    def fullname(self):
        if self.parent:
            parent_name = self.parent.fullname()
            if parent_name:
                return f'{parent_name}.{self.name}'
        return self.name

    def shortname(self):
        if self.parent:
            parent_name = self.parent.shortname()
            if parent_name:
                return '{}.{}'.format(parent_name, self.name)
        return self.name

    @property
    def line(self):
        if isinstance(self, FaBaseLine):
            return self
        if self.parent:
            return self.parent.line
        raise ValueError('FaLine 객체를 찾을 수 없습니다.')

    라인 = line

    pid_offset_re = re.compile(r'pid\[(\d+)\]')
    @property
    def pid(self):
        if not self.parent:
            raise Exception("'pid' is id of parent. therefore we need parent.", self)
        pid = self.parent.id
        # pid가 pid로 정의된 경우
        if 'pid' in pid.get():
            # 상위의 pid를 구한다.
            ppid = self.parent.pid.get()
            offset = self.pid_offset_re.sub(r'\1', pid.get())
            pid = Variable('BOOL', str(int(ppid) + int(offset)))
        return pid

    def emit_statement(self, code, comment=None, write=False):
        if not comment:
            comment = self.qualname()
        elif comment.startswith('-'):
            comment = self.qualname() + ' ' + comment
        write = '' if write else '*'
        lineno = sys._getframe(1).f_lineno  # 호출한 곳의 줄번호
        code.do_COMMENT(f';{write}{comment}', lineno=lineno)

    def emit_title(self, title: str, code: CODE, **kwds):
        comment = f"[Title]{title}"
        self.emit_statement(code, comment, **kwds)

    def emit_main(self, code):
        if hasattr(self, 'emit_control'):
            self.emit_statement(code)
            self.emit_control(code)

    # 최종적으로 라인에 모아진 코드를 끌어와서 출력하는 기능
    def emit_include(self, code, target):
        # code.append(FaCollector(self, target))
        code.append(LyInclude(target))

    emit_collector = emit_include

    def emit_alarm(self, code):
        pass

    def emit(self, code):
        with code.target('main'):
            self.emit_main(code)

        # 알람
        # target이 alarm_item이므로 유닛에 작성하더라도 나중에 한 곳으로 모아진다.
        with code.target('alarm_item'):
            self.emit_alarm(code)

        if hasattr(self, 'emit_autorun'):
            # 코드는 유닛이 포함된 구역의 이름으로 내보낸다.
            구역 = self.lookup_value('구역')
            target = 구역.qualname()
            if not target:
                target = 'main'
            with code.target(f'{target}_autorun_item'):
                self.emit_autorun(code)

    def emit_children(self, code: CODE):
        for name, child in self.ichildren():
            if child.__pou_type__ == 'UNIT' and not child.__external_unit__:
                child.EMIT(code)

    def EMIT(self, code: CODE):
        self.emit(code)
        self.emit_children(code)

    def _comment(self, device, name, local=True):
        if isinstance(device, tuple):
            device = '\\'.join(device)
        device = str(device)

        if device and device[:1] not in 'KH':
            if local:
                parent_name = self.qualname()
            else:
                for cls in self.__class__.__mro__[::-1]:
                    if hasattr(cls, name): # 변수가 정의된 클래스의 이름을 따른다.
                        # 라인인 경우에는 이름이 없다.
                        if issubclass(cls, FaBaseLine):
                            parent_name = ''
                        else:
                            parent_name = cls.__name__
                        break
                else:
                    parent_name = self.__class__.__name__
            isshortname = False
            while True:
                comment = '{}.{}'.format(parent_name, name) if parent_name else name
                comment = self._trans(comment)
                if not local or isshortname or char_width(comment) <= 32:
                    break
                # 32보다 길면 짧은 이름을 시도한다.
                isshortname = True
                parent_name = self.shortname()
                # 모든 이름이 생략되었다면, 바로 위 하나의 이름만 사용한다.
                if not parent_name and parent:
                    parent_name = self.parent.name
            self.comments.append(device, comment)

    def _comment_list(self, devlist, name, local=True):
        for i, dev in enumerate(devlist):
            dev = self.lookup_value(dev)
            if isdevice(dev):
                self._comment(dev, '{}[{}]'.format(name, i), local)

    '''
    중간에 발생하는 변화가 반영되도록 하기 위해 compile 후에 작업을 하도록 했는데
    id[] 이런 형태가 링크까지 내려가면서 정작
    변수는 상위에서 가져오고, id는 하위가 적용되는 문제가 발생한다. 일단 보류!
    컴파일 전에 변수를 확정하도록 한다.
    def comment(self):
        self.iscomment = True
        for name in self.vars:
            var = getattr(self, name)
            if isinstance(var, Variable):
                device = self.lookup_value(name)
                if isinstance(device, list):
                    self._comment_list(device, name)
                elif is_device(device):
                    if var.count and var.count > 1:
                        self._comment_list(device, name, var.count)
                    else:
                        self._comment(device, name)
            elif isinstance(var, list):
                self._comment_list(var, name)
            elif isinstance(var, FaUnit):
                if not var.iscomment:
                    var.name = name
                    var.comment()
    '''
    def comment(self):
        pass

    def pre_comment(self, name, var):
        # 변수형에 '*'은 참조 표시로
        # 다른 변수를 참조하는 것이라 이 이름으로 주석을 붙이면 안된다.
        if isinstance(var, Variable) and var.type[:1] != '*':
            device = self.lookup_value(name)
            if isinstance(device, list) and device:
                self._comment_list(device, name, var.local)
            elif isdevice(device):
                if var.count and var.count > 1:
                    base = DEVICE(device)
                    local = var.local
                    count = var.count
                    if var.type in ('DINT',):
                        count *= 2
                    for i in range(count):
                        self._comment(str(base + i), f'{name}[{i}]', local)
                else:
                    self._comment(device, name, var.local)
            # else:
            #     raise ValueError(f'디바이스가 아닙니다: {device}')
        elif isinstance(var, list):
            self._comment_list(var, name)

    def pre_register(self, **kwargs):
        pass

    def post_register(self, **kwargs):
        pass

    def post_init(self, **kwds):
        return True

    def register(self, objs: list[FaUnit], level=1, **kwargs):
        self.pre_register(objs=objs, level=level, **kwargs)
        try:
            objs.append(self)
        except ValueError as e:
            if self.parent is None:
                raise ValueError(f'parent가 설정되지 않았습니다: {self!r}')
            raise
        for name in self.vars:
            var = getattr(self, name)
            if isinstance(var, FaUnit):
                var.name = name
                var.register(objs, level=level+1, **kwargs)
        self.post_register(objs=objs, level=level, **kwargs)

    # 로직을 컴파일하고, 변수를 할당하고, 주석를 단다.
    def compile(self, level=1):
        #self.iscompile = True
        #self.line.append(self)
        # 컴파일은 모듈 로딩 과정에서 진행되어 파이썬 코드로 변환되므로
        # 여기서는 주석을 정의하는 과정을 통해 변수를 확정하는 일만 한다.
        #self.emit(code)
        for name in self.vars:
            var = getattr(self, name)
            self.pre_comment(name, var)
            #if isinstance(var, Variable):
            #    device = self.lookup_value(name)
            #    if is_device(device):
            #        self.comment(device, name)
            #if isinstance(var, FaUnit):
            #    if not var.iscompile:
            #        var.name = name
            #        var.compile()

    def dump(self):
        return '\n'.join(['\t'.join(inst) for inst in self.codes])

    #def __getattr__(self, name):
    #    try:
    #        # 없는 속성은 parent에서 찾는다.
    #        if self.parent:
    #            return getattr(self.parent, name)
    #    except AttributeError:
    #        # 이렇게 하지 않으면 parent에 대해 예외가 발생하기 때문에
    #        # 진짜 문제가 있는 class가 어느 것인지 예외만으로는 알 수가 없다.
    #        pass
    #    raise AttributeError("'{}' object has no attribute '{}'".format(self, name))

    def lookup_attr(self, name):
        obj = self
        while obj is not None:
            if hasattr(obj, name):
                return obj, getattr(obj, name)
            obj = getattr(obj, 'parent', None)
        raise attribute_error(self, name)

    def lookup_variable(self, name):
        return self.lookup_attr(name)

    def get_symbol(self, name):
        owner, value = self.lookup_attr(name)
        return value

    def __getitem__(self, index):
        return self.get_symbol(index)

    def get_variable(self, name, default=None):
        try:
            owner, value = self.lookup_attr(name)
            return value
        except AttributeError:
            return default

    def has_variable(self, name):
        try:
            self.lookup_attr(name)
            return True
        except AttributeError:
            return False

    # def _lookup_value(self, expr):  #, locals=None):
    #     try:
    #         # 디바이스인지 먼저 검사한다.
    #         if isinstance(expr, str):
    #             first = expr[:1]
    #             # 디바이스 표식.
    #             if first == '%':
    #                 return expr
    #             # 자주사용되는 디바이스
    #             if first in 'KHMLDR' and expr.find('[') == -1:
    #                 device = is_device(expr)
    #                 if device:
    #                     # TODO: 디바이스 표식을 붙여서 내보낸다.
    #                     # 아직 %를 인식하지 못하는 곳이 많아 일단 보류
    #                     #return f'%{device}'
    #                     return device

    #         try:
    #             node = expr
    #             node = ast.parse(node, mode='eval')
    #         except SyntaxError:
    #             node = replace_dotnum(node)
    #             node = ast.parse(node, mode='eval')
    #         except TypeError:
    #             return expr
    #         lookup = LookupVariable(self)  #, locals)
    #         try:
    #             value = lookup.visit(node)
    #         except AttributeError:
    #             device = is_device(expr)
    #             if device:
    #                 return device
    #             raise
    #         if isinstance(value, Variable):
    #             return self.lookup_value(value.get())
    #         return value
    #     except:
    #         raise Exception('lookup_value error', self, expr)

    # 컴파일 버전
    # def _lookup_value(self, expr, level):
    #     try:
    #         _indent = ' '*(level*4)
    #         print(f'{_indent}룩업요청 {level}:', expr)
    #         _expr, value = _lookup_executer.eval(expr, self)
    #         print(f'{_indent}요청결과 {level}:', _expr, value)

    #         if isinstance(value, Variable):
    #             print(f'{_indent}재요청', value)
    #             return self.lookup_value(value.get(), level+1)
    #         return value
    #     except LookupError:
    #         raise
    #     except:
    #         raise LookupError(self, expr)

    #         # if isinstance(expr, DEVICE):
    #         #     print('이건 룩업할 필요가 없지 상순데...')

    #         # # 디바이스인지 먼저 검사한다.
    #         # if isinstance(expr, str):
    #         #     first = expr[:1]
    #         #     # 디바이스 표식.
    #         #     if first == '%':
    #         #         return expr
    #         #     # 자주사용되는 디바이스
    #         #     if first in 'KHMLDR' and expr.find('[') == -1:
    #         #         device = is_device(expr)
    #         #         if device:
    #         #             # TODO: 디바이스 표식을 붙여서 내보낸다.
    #         #             # 아직 %를 인식하지 못하는 곳이 많아 일단 보류
    #         #             #return f'%{device}'
    #         #             return device

    #         # if isinstance(expr, list):
    #         #     return expr

    #         # try:
    #         #     node = expr
    #         #     node = ast.parse(node, mode='eval')
    #         # except SyntaxError:
    #         #     node = replace_dotnum(node)
    #         #     node = ast.parse(node, mode='eval')
    #         # except TypeError:
    #         #     raise
    #         #     return expr
    #         # lookup = LookupVariable(self)  #, locals)
    #         # try:
    #         #     value = lookup.visit(node)
    #         # except AttributeError:
    #         #     device = is_device(expr)
    #         #     if device:
    #         #         return device
    #         #     raise

    # lookup_value는 동일한 조건으로 적어도 2번은 일어난다.
    # 따라서 캐쉬를 해 두는 것은 속도 개선에 상당한 효과가 있다.

    # def lookup_value(self, expr):
    #     if True:
    #         if isinstance(expr, list):
    #             key = (self, tuple(expr))
    #         else:
    #             key = (self, expr)
    #         if key in _lookup_cache:
    #             return _lookup_cache[key]
    #         value = _lookup_cache[key] = self._lookup_value(expr)
    #         return value
    #     else:
    #         return self._lookup_value(expr)

    def lookup_value(self, expr, level=0):
        #print(f"{' '*(level*4)}룩업요청 {level}: {self} {expr}")
        if isinstance(expr, Variable):
            expr = expr.expr
        if isinstance(expr, list):
            if isinstance(expr, LookupList):
                return expr
            return LookupList(self, expr)
        if isinstance(expr, (int, FaUnit, DEVICE)):
            return expr
        if not isinstance(expr, str):
            breakpoint()
            raise TypeError(f'검색에 사용할 수 없는 값입니다: {type(expr)} {expr!r}')

        if expr in self._lookup_cache:
            return self._lookup_cache[expr]
        else:
            try:
                _expr, value = _lookup_executer.eval(expr, self, level)
                if isinstance(value, VariableRef):
                    value = value.lookup_value(level+1)
            except LookupError:
                raise
            except:
                raise LookupError(self, expr)
            self._lookup_cache[expr] = value
            return value

    def lookup_vartype(self, name):
        try:
            owner, value = self.lookup_attr(name)
            if isinstance(value, Variable):
                return value.type
        except AttributeError:
            pass
        return 'BOOL'

    def _trans(self, src):
        return src

    def emit_step_thisstep(self, code, name):
        # owner, self.thisstep = self.lookup_attr(name)
        self.thisstep = code._lookup(self, name)
        return self.thisstep

    def emit_step_nextstep(self, code, name):
        nextstep = self.steps.nextstep(name)
        if nextstep is not None:
            # owner, nextstep = self.lookup_attr(nextstep.name)
            nextstep = code._lookup(self, nextstep.name)
        self.nextstep = nextstep
        return nextstep

    @wlinline
    def emit_step_goto(self, code, *targets):
        if not targets:
            nextstep = self.nextstep
            if nextstep is not None:
                targets = (nextstep,)
        thisstep = self.thisstep
        with code:
            rst, thisstep
        for target in targets:
            with code:
                set, target

    @wlinline
    def emit_step_reset(self, code):
        with code:
            rst, step_active
            rst, step_check
            rst, step_timer

    @wlinline
    def emit_step_next(self, code, *targets):
        """바꿀 스텝이 바로 말고, 다음 스캔에서 실행되도록 한다.
        바꿀 스텝의 처리 코드가 스캔상 아래쪽이면 스텝은 바로 실행된다.
        하지만 때로 한 스캔 후에 실행돼야 할 수 있다.
        step_goto 대신에 step_next를 사용하고,
        다음 스텝에는 step_active를 조건으로 걸면,
        바로 실행되는 것을 막을 수 있다.
        """
        self.emit_step_reset(code)
        self.emit_step_goto(code, *targets)

    @wlinline
    def emit_step_clear(self, code):
        cmd = 'mov' if self.step_count <= 16 else 'dmov'
        with code:
            cmd, 0, step_bits

    @wlinline
    def emit_step_running(self, code):
        op = '<>' if self.step_count <= 16 else 'd<>'
        with code:
            ';*step running'
            if [op, step_bits, 0]:
                out, step_running

    @wlinline
    def emit_step_control(self, code, **kwds):
        # self.emit_statement(code, '- step control')
        self.emit_statement(code, 'step control')
        mov_cmd = 'mov' if self.step_count <= 16 else 'dmov'
        # with code:
        #     step_running()
        #     if step_running:
        #         out, step_active
        #         사용자타이머_적산(step_timer)
        #         mov_cmd, step_bits, step_previous
        #     if not step_running:
        #         rst, step_timer
        for step in self.steps.values():
            step.method(self, code, **kwds)
        # ne_op = '<>' if self.step_count <= 16 else 'd<>'
        # with code:
        #     if [ne_op, step_bits, step_previous]:
        #         out, step_changed
        #         rst, step_check
        #         rst, step_timer

    @wlinline
    def emit_사용자타이머_적산(self, code, timer):
        사용자타이머 = self.lookup_value('사용자타이머')
        with code:
            사용자타이머.적산(timer)


# 이름이 너무 길어지면 자신의 이름을 숨긴다.
class ShortnessMixin(FaUnit):
    def shortname(self):
        if self.parent:
            return self.parent.shortname()
        return ''


# 평소에 자기이름이 없어도 상관없어 보이면 이름을 숨긴다.
class NamelessMixin(ShortnessMixin):
    def qualname(self):
        if self.parent:
            parent_name = self.parent.qualname()
            if parent_name:
                return parent_name
        return self.name


class FaPartUnit(FaUnit):
    def emit_main(self, code):
        with code.target('part'):
            super().emit_main(code)


class FaBasePart(FaPartUnit):
    pass


class FaPart(FaBasePart):
    pass


class FaBaseLine(FaUnit):
    pass


class FRAME:
    def __init__(self, unit, arguments):
        self.unit = unit
        self.arguments = arguments


class CODE(FaCode):
    pass


class CODEs(FaCodes):
    pass


class PROGRAM(FaUnit):
    __pou_type__ = 'PROGRAM'


class PROJECT(FaBaseLine):
    pass
