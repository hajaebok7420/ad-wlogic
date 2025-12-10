"""
"""

from sys import maxsize
import re
from itertools import islice
from typing import Type
import operator
from collections import namedtuple
from io import StringIO
from pathlib import Path

from toml import dumps as toml_dumps, loads as toml_loads, TomlEncoder
# from natsort import natsorted

from .basics import _pack, _to_range, attribute_error, _get_caller_code, CODE, isiterable
from .device_ex import DeviceSpec, DeviceValue, DEVICE


__all__ = [
    "TYPE_CLASS",
    "TYPE",
    "PRIMITIVE",
    "BOOL",
    "INT",
    "DINT",
    "REAL",
    "FLOAT",
    "TIMER",
    "COUNTER",
    "LABEL",
    "ARRAY",
    "STRUCT",
    "UNION",
    "BITS",
    "LIST",
    "ALIAS",
]


class LazyExpr:
    def value(self):
        raise NotImplementedError()

    # def __getattr__(self, name):
    #     print(f"{self.qualname}.{name}", self, name)
    #     if name == "_attributes":
    #         breakpoint()
    #         pass
    #     return LazyAttr(f"{self.qualname}.{name}", self, name)

    # def __getitem__(self, index):
    #     return LazyItem(f"{self.qualname}[{index}]", self, index)

    # def __call__(self, *args, **kwds):
    #     return LazyCall(f"{self.qualname}()", self, args, kwds)

    # def __add__(self, other):
    #     return LazyOperator(f"{self.qualname} + {other!s}", operator.add, self, other)


class LazyValue(LazyExpr):
    def __init__(self, qualname, value):
        self.qualname = qualname
        self._value = value

    def value(self):
        return self._value


class LazyEval(LazyExpr):
    def __init__(self, qualname, expr):
        self.qualname = qualname
        self.expr = expr

    def value(self):
        return eval(self.expr)


class LazyAttr(LazyExpr):
    def __init__(self, qualname, obj, attr):
        self.qualname = qualname
        self.obj = obj
        self.attr = attr

    def value(self):
        return getattr(self.obj.value(), self.attr)


class LazyItem(LazyExpr):
    def __init__(self, qualname, obj, index):
        self.qualname = qualname
        self.obj = obj
        self.index = index

    def value(self):
        return self.obj.value()[self.index]


class LazyCall(LazyExpr):
    def __init__(self, qualname, obj, args, kwds):
        self.qualname = qualname
        self.obj = obj
        self.args = args
        self.kwds = kwds

    def value(self):
        return self.obj.value()(*self.args, **self.kwds)


class LazyOperator(LazyExpr):
    def __init__(self, qualname, op, a, b):
        self.qualname = qualname
        self.op = op
        self.a = a
        self.b = b

    def value(self):
        return self.op(self.a.value(), self.b.value())


class TYPE_CLASS(type):
    def __getitem__(cls, index):
        """자료형에 대한 배열 표현을 가능하게 한다.
            ex) my: MyStruct[10]
        """
        if cls is LIST:
            return LIST.define(index)
        else:
            return ARRAY.define(cls, index)


class TYPE(LazyExpr, metaclass=TYPE_CLASS):
    _device_class_ = DEVICE
    _is_bit_ = False
    owner = None
    symmngr = None
    fields = None
    data = "auto"
    _device = None
    _size_ = 1

    @classmethod
    def calcsize(cls, units=1):
        if units > 1:
            return (cls._size_ + (units - 1)) // units
        return cls._size_

    @classmethod
    def wordsize(cls):
        return cls.calcsize(16)

    @classmethod
    def cast(cls, variable):
        if not isinstance(variable, TYPE):
            raise TypeError(f"형변환할 수 없습니다: {variable.__class__.__qualname__!r}")
        if cls._size_ > variable.__class__._size_:
            raise TypeError(f"형변환할 수 없습니다: {cls.__qualname__}가 {variable.__class__.__qualname__}보다 큽니다")
        return cls(variable.qualname, variable.data, owner=variable.owner, manager=variable.symmngr)

    def __init__(self, qualname, data=None, *, owner=None, manager=None):
        if qualname.startswith("%"):
            if data is None:
                data = qualname
            qualname = f"__direct__.{qualname[1:]}"
        self.qualname = qualname
        if data is not None:
            self.data = data
        if owner is not None:
            self.owner = owner
            if manager is None and hasattr(owner, "get_project"):
                project = owner.get_project()
                if project is not None:
                    manager = project.symmngr
        if manager is not None:
            self.symmngr = manager
            manager._add(qualname, self)

    def device(self):
        if self._device is None:
            if isinstance(self.data, str):
                if self.data[:2] == "$(":  # expression
                    expr = self.data[2:-1]
                    if self.owner is None:
                        self._device = expr
                    else:
                        self._device = self.owner.eval(expr)
                elif self.data[:1] == "$":  # string
                    self._device = self.data[1:]
                else:  # segment
                    if self.symmngr is None:
                        self._device = self.data
                    else:
                        self._device = self.symmngr.allocate(self)
            else:
                self._device = self.data
        return self._device

    def reset(self, data=None):
        if data is not None:
            self.data = data
        else:
            try:
                del self.data
            except AttributeError:
                pass
        try:
            del self._device
        except AttributeError:
            pass

    def to_device(self):
        device = self.device()
        if isinstance(device, DeviceValue):
            devspec = device.devspec
            device = devspec.to_device(devspec.name, device.begin, self._is_bit_)
            return self._device_class_(device)
        else:
            return device

    def value(self):
        return self.to_device()

    def isymbols(self):
        yield self.qualname, self

    def clear(self, code, value=0):
        size = self.wordsize()
        with code:
            fmov, 0, self, size

    def moveto(self, code, dest):
        size = self.wordsize()
        with code:
            bmov, self, dest, size


class PRIMITIVE(TYPE):
    def __getitem__(self, index):
        if isinstance(index, str) and index.startswith("%Z"):
            return LazyItem(f"{self.qualname}[{index[1:]}]", self, index)
        else:
            raise IndexError(f"{index}")

        if isinstance(name, int):
            m = name
        else:
            try:
                # _0 처럼 앞에 밑줄이 있을 수 있으므로
                # 0을 추가해서 숫자로 변환을 시도한다.
                # 숫자가 아니면 AttribueError를 발생시킨다
                m = int(f"0{name}", 16)
            except ValueError:
                raise attribute_error(self, name)
        return self.to_bit(m)


class BOOL(PRIMITIVE):
    _is_bit_ = True
    _size_ = 1
    _pack_ = 1


class INTEGER(PRIMITIVE):
    def to_bit(self, m):
        qualname = f"{self.qualname}.{m:X}"
        device = self.device()
        if isinstance(device, DeviceValue):
            device = device.offset(m, 1, 1)
        return BOOL(qualname, device)

    to_bool = to_bit

    def __getattr__(self, name):
        if isinstance(name, int):
            m = name
        else:
            try:
                # _0 처럼 앞에 밑줄이 있을 수 있으므로
                # 0을 추가해서 숫자로 변환을 시도한다.
                # 숫자가 아니면 AttribueError를 발생시킨다
                m = int(f"0{name}", 16)
            except ValueError:
                raise attribute_error(self, name)
        return self.to_bit(m)


class INT(INTEGER):
    _size_ = 16
    _pack_ = 16


class DINT(INTEGER):
    _size_ = 32
    _pack_ = 16


class REAL(PRIMITIVE):
    _size_ = 32
    _pack_ = 16


class FLOAT(PRIMITIVE):
    _size_ = 32
    _pack_ = 16


class TIMER(PRIMITIVE):
    _size_ = 1
    _pack_ = 1
    data = "timer"


class COUNTER(PRIMITIVE):
    _size_ = 1
    _pack_ = 1
    data = "counter"


class LABEL(PRIMITIVE):
    _size_ = 1
    _pack_ = 1
    data = "label"


class SLICE:
    def __init__(self, array, slice_):
        self.array = array
        self.start = slice_.start

    def __getitem__(self, index):
        return self.array[self.start + index]


class ARRAY(TYPE):
    __cache__ = {}

    _item_type_ = None
    _count_ = 1

    @classmethod
    def define(cls, tp, count=1):
        assert count > 0
        assert issubclass(tp, TYPE)
        name = f"{tp.__name__}_{cls.__name__}_{count}"
        cache_key = (tp, name)
        cache = cls.__cache__
        if cache_key not in cache:
            cache[cache_key] = type(name, (cls,), dict(
                _item_type_ = tp,
                _count_ = count))
        return cache[cache_key]

    def __init_subclass__(cls):
        tp = cls._item_type_
        if tp is None:
            raise TypeError(f"배열 항목의 자료형을 알 수 없습니다")
        cls._pack_ = tp._pack_
        cls._stride_ = _pack(tp._size_, tp._pack_)
        cls._size_ = cls._stride_ * cls._count_
        cls._is_bit_ = tp._is_bit_

    def __init__(self, *args, **kwds):
        super().__init__(*args, **kwds)
        self._items = {}

    def __getitem__(self, index):
        if isinstance(index, slice):
            return SLICE(self, index)

        if index not in self._items:
            if index >= self._count_:
                raise IndexError()
            qualname = f"{self.qualname}[{index}]"
            device = self.device()
            if isinstance(device, DeviceValue):
                device = device.offset(index, self._stride_, self._item_type_._size_)
            self._items[index] = self._item_type_(qualname, device)
        return self._items[index]

    def isymbols(self):
        for i in range(self._count_):
            value = self.__getitem__(i)
            yield from value.isymbols()

    def resize(self, count):
        if count == self._count_:
            return self
        tp = ARRAY.define(self._item_type_, count)
        return tp(self.qualname, self.data, owner=self.owner, manager=self.symmngr)


class FIELDDEF:
    __slots__ = ["name", "offset", "type"]

    def __init__(self, name, offset, tp):
        self.name = name
        self.offset = offset
        self.type = tp


class STRUCT(TYPE):
    _pack_ = 1
    _size_ = 0
    _fields_ = {}
    _anonymous_ = ()

    def __init_subclass__(cls, **kwds):
        annotations = getattr(cls, "__annotations__", None)
        #if annotations is None:
        if not annotations: #3.10
            return
        cls._copy_fields()
        cls._init_fields(annotations)


    @classmethod
    def _copy_fields(cls):
        fields = cls._fields_.copy()
        cls._fields_ = fields

    @classmethod
    def _init_fields(cls, _fields):
        fields = cls._fields_
        for name, tp in _fields.items():
            assert issubclass(tp, TYPE)
            fields[name] = FIELDDEF(name, 0, tp)  # offset is filled by _update_fields
        cls._fields_ = fields
        cls._update_fields()
        cls._init_is_bit()

    @classmethod
    def _init_is_bit(cls):
        first_field = cls._get_first_field()
        cls._is_bit_ = first_field.type._is_bit_

    @classmethod
    def _get_first_field(cls):
        return next(iter(cls._fields_.values()))

    @classmethod
    def _get_field_names(cls):
        return list(cls._fields_.keys())

    @classmethod
    def _update_fields(cls):
        pack = 1
        size = 0
        for field in cls._fields_.values():
            tp = field.type
            pack = max(pack, tp._pack_)
            field.offset = _pack(size, tp._pack_)
            size = field.offset + tp._size_
        cls._pack_ = pack
        cls._size_ = size

    @classmethod
    def offsetof(cls, field_name, units=1):
        offset = cls._fields_[field_name].offset
        if units > 1:
            return offset // units
        return offset

    @classmethod
    def ifields(cls):
        return cls._fields_.keys()

    def __init__(self, *args, **kwds):
        super().__init__(*args, **kwds)
        self.fields = {}

    def __contains__(self, item):
        return item in self._fields_

    def __getitem__(self, key):
        if key not in self._fields_:
            for owner_name in self._anonymous_:
                try:
                    return self.__getitem__(owner_name)[key]
                except KeyError:
                    pass
            raise KeyError(f"{key}")
        if key not in self.fields:
            qualname = f"{self.qualname}.{key}"
            field = self._fields_[key]
            index = field.offset
            tp = field.type
            device = self.device()
            if isinstance(device, DeviceValue):
                device = device.offset(index, 1, tp._size_)
            self.fields[key] = tp(qualname, device)
        return self.fields[key]

    def __getattr__(self, name):
        try:
            return self.__getitem__(name)
        except KeyError:
            raise attribute_error(self, name)

    def isymbols(self):
        for key in self._fields_.keys():
            value = self.__getitem__(key)
            yield from value.isymbols()


class UNION(STRUCT):
    @classmethod
    def _update_fields(cls):
        pack = 1
        size = 0
        for field in cls._fields_.values():
            tp = field.type
            pack = max(pack, tp._pack_)
            size = max(size, tp._size_)
        cls._pack_ = pack
        cls._size_ = size


class BITS(STRUCT):
    _b_alias_ = "b_"
    _w_alias_ = "w_"
    # 필드를 정의하지 않더라도 항상 1워드를 확보한다.
    _fields_ = {
        "b_": FIELDDEF("b_", 0, ARRAY.define(BOOL, 16)),
        "w_": FIELDDEF("w_", 0, ARRAY.define(INT, 1)),
    }
    _pack_ = 16
    _size_ = 16

    def __init_subclass__(cls, **kwds):
        annotations = getattr(cls, "__annotations__", None)
        #if annotations is not None:
        if annotations: #3.10
            super().__init_subclass__(**kwds)
        else:
            # 필드의 구성으로 보면 변화가 없더라도
            # 배열 필드 별명이 바뀌었을 수 있으므로
            # 제거했다가 다시 만든다.
            cls._copy_fields()
            cls._add_array_field()

    @classmethod
    def _remove_array_fields(cls, fields):
        # `b_` 필드 이후는 배열 필드다.
        names = list(fields.keys())
        try:
            array_names = names[names.index("b_"):]
        except ValueError:
            return fields
        # 배열 필드를 제거한다.
        for name in array_names:
            value = fields.pop(name)
            assert issubclass(value.type, ARRAY)
        return fields

    @classmethod
    def _copy_fields(cls):
        cls._fields_ = cls._remove_array_fields(cls._fields_.copy())

    @classmethod
    def _update_fields(cls):
        super()._update_fields()
        cls._add_array_field()

    @classmethod
    def _add_array_field(cls):
        b_ = cls._b_alias_
        w_ = cls._w_alias_
        fields = cls._fields_
        for reserved_name in ("b_", "w_", b_, w_):
            if reserved_name in fields:
                raise ValueError(f"{reserved_name!r} is reserved by array")
        words = (cls._size_ + 15) // 16
        if words == 0:
            words = 1
        bits = words * 16
        fields["b_"] = FIELDDEF(b_, 0, ARRAY.define(BOOL, bits))
        fields["w_"] = FIELDDEF(w_, 0, ARRAY.define(INT, words))
        if b_ not in fields:
            fields[b_] = FIELDDEF(b_, 0, ARRAY.define(BOOL, bits))
        if w_ not in fields:
            fields[w_] = FIELDDEF(w_, 0, ARRAY.define(INT, words))
        cls._pack_ = 16
        cls._size_ = bits

    @classmethod
    def _init_is_bit(cls):
        cls._is_bit_ = False

    @classmethod
    def ifields(cls):
        # 정의된 필드만 열거한다.
        for key in cls._fields_.keys():
            # 자동으로 추가된 비트 필드에서 중단한다.
            if key == "b_":
                break
            yield key

    def to_bit(self, i):
        # index에 해당하는 필드를 찾고, 그 값을 돌려준다.
        field_name = list(self._fields_)[i]
        return self[field_name]


def create_bits_type(base, bits):
    class _BITS(base):
        bits_count = len(bits)
    fields = {name: BOOL for name in bits}
    _BITS._copy_fields()
    _BITS._init_fields(fields)
    return _BITS


class STEPS_TYPE(BITS):
    def is_running(self, dst=None, *, code=None):
        op = "<>" if self.bits_count <= 16 else "d<>"
        with code:
            running = if_([op, self.w_, 0])
        if dst is None:
            return running
        else:
            with code:
                if running:
                    out, dst
            return dst

    def clear(self, *, code=None):
        _mov = "mov" if self.bits_count <= 16 else "dmov"
        with code:
            _mov, 0, self.w_

    def move(self, target, *, code=None):
        _mov = "mov" if self.bits_count <= 16 else "dmov"
        with code:
            _mov, self.w_, target

    def compare(self, op, other, *, code=None):
        if self.bits_count > 16:
            op = f"d{op}"
        with code:
            return if_([op, self.w_, other])

    def first_step(self, *, code=None):
        first_field = self.__class__._get_first_field()
        return self.__getattr__(first_field.name)


def create_steps_type(steps):
    tp = create_bits_type(STEPS_TYPE, steps)
    return tp


class COMMANDS_TYPE(STEPS_TYPE):
    has_command = STEPS_TYPE.is_running
    first_command = STEPS_TYPE.first_step


def create_commands_type(commands):
    tp = create_bits_type(COMMANDS_TYPE, commands)
    return tp


def to_device_list(lst):
    # 빈문자열("")로 값을 적지 않으면 연번으로 처리한다.
    newlist = []
    last = None
    DEVICE = TYPE._device_class_
    for i in range(len(lst)):
        x = lst[i]
        if isinstance(x, DEVICE):
            pass
        elif isinstance(x, str):
            if x:
                x = DEVICE(x)
            else:
                # 값을 적지 않았으면 연번으로 처리한다.
                if last:
                    x = last[1]
                else:
                    raise ValueError(f"{x!r}은 디바이스가 아닙니다")
        else:
            raise TypeError("DEVICE 형이거나 디바이스 표현 문자열이여야 합니다")
        newlist.append(x)
        last = x
    return newlist


class LIST(TYPE):
    __cache__ = {}

    _item_type_ = None

    @classmethod
    def define(cls, tp):
        name = f"{cls.__name__}[{tp.__name__}]"
        cache_key = (tp, name)
        cache = cls.__cache__
        if cache_key not in cache:
            cache[cache_key] = type(name, (cls,), dict(
                _item_type_ = tp,
            ))
        return cache[cache_key]

    def __init__(self, qualname, lst, *, owner=None, manager=None):
        items = {}
        tp = self._item_type_
        if issubclass(tp, BOOL) and lst and not isinstance(lst[0], BOOL):
            lst = to_device_list(lst)
        for i, device in enumerate(lst):
            items[i] = tp(f"{qualname}[{i}]", device)
        self._items = items
        self.owner = owner
        self.symmngr = manager

    def __getitem__(self, index):
        return self._items[index]

    def __len__(self):
        return len(self._items)

    def values(self):
        return self._items.values()

    def to_list(self):
        return list(self._items.values())

    def __iter__(self):
        return iter(self._items.values())

    def isymbols(self):
        for name, value in self._items.items():
            yield from value.isymbols()


class ALIAS(TYPE):
    def device(self):
        target = self.data
        return target.device()

    def value(self):
        target = self.data
        if isinstance(target, LazyExpr):
            return target.value()
        return target

    def isymbols(self):
        if isinstance(self.data, str):
            # 문자열은 이름이 그대로 남은 경우이고,
            # 대상을 찾을 수 없을 때 그렇게 된다.
            # 이 경우에는 심볼이 없는 것으로 처리한다.
            return
        yield from self.data.isymbols()


def split_qualname(qualname):
    names = []
    for name in re.split(r"[\.\[]", qualname):
        name = name.strip()
        if name == "":
            continue
        if "]" in name:
            name = int(name.replace("]", ""), 0)
        names.append(name)
    return tuple(names)


def get_by_qualname(obj, qualname):
    for name in split_qualname(qualname):
        if obj is None:
            raise KeyError(f"{qualname}")
        obj = obj[name]
    return obj


def has_by_qualname(obj, qualname):
    try:
        get_by_qualname(obj, qualname)
        return True
    except:
        return False


def set_by_qualname(obj, qualname, value):
    names = split_qualname(qualname)
    names_n = len(names)
    if names_n > 1:
        for name in islice(names, names_n - 1):
            try:
                obj = obj[name]
            except KeyError as exc:
                newtbl = SymbolTable()
                obj[name] = newtbl
                obj = newtbl
    obj[names[-1]] = value


class Namespace(dict):
    def __getattr__(self, name):
        return self[name]

    def __setattr__(self, name, value):
        self[name] = value


class SymbolTable(Namespace):
    def isymbols(self):
        for name, value in self.items():
            if not isinstance(value, (TYPE, SymbolTable)):
                breakpoint()
                raise TypeError()
            yield from value.isymbols()


LIMIT = namedtuple("limit", "begin end".split())


SEGMENTDEF = namedtuple("SEGMENTDEF", "dev limit".split())


def _dump_DeviceValue(v):
    devspec = v.devspec
    return f'"{devspec.to_device("", v.begin)}"'

def _to_io(s):
    # 앞에 "%"을 붙인다.
    if not isinstance(s, str):
        s = str(s)
    if s[:1] == "%":
        return s
    else:
        return f"%{s}"


class MyTomlEncoder(TomlEncoder):
    def __init__(self):
        super().__init__()
        self.dump_funcs[DeviceValue] = _dump_DeviceValue


class SymbolManager:
    devmngr = None
    project = None

    def __init__(self, devmngr=None, *, project=None):
        self.symtbl = SymbolTable()
        self.cache = {}
        self.assign_cache = {}
        self.local_number = {}
        if devmngr is not None:
            self.devmngr = devmngr
        if project is not None:
            self.project = project
        self.segments = {}

    def reset_cache(self, save_to_assign=False):
        if save_to_assign:
            self.assign_cache.update(self.cache)
        self.cache.clear()

    def clear(self):
        self.symtbl.clear()

    def _add(self, qualname, variable):
        set_by_qualname(self.symtbl, qualname, variable)

    def new(self, qualname, tp, data=None, owner=None):
        if has_by_qualname(self.symtbl, qualname):
            if qualname[:1] == "_" and qualname[1:].isdigit():
                pass
            else:
                raise KeyError(f"이미 등록되었습니다: {qualname}")
        variable = tp(qualname, data, owner=owner, manager=self)
        self._add(qualname, variable)
        return variable

    def let(self, qualname, tp, data=None, owner=None):
        if isinstance(data, str) or data is None:
            symbol = self.new(qualname, tp, data, owner=owner)
            symbol.value()
            return symbol
        elif isinstance(data, list):
            variable = LIST[tp](qualname, data)
            self._add(qualname, variable)
            return variable
        else:
            raise TypeError()

    def let_io(self, qualname, io, owner=None):
        if not isinstance(io, str) and isiterable(io):
            io = [_to_io(x) for x in io]
            # if len(io) == 1:
            #     io = io[0]
        else:
            io = _to_io(io)
        return self.let(qualname, BOOL, io, owner=owner)

    def next_local_number(self, qualname):
        number = self.local_number.get(qualname, 0)
        self.local_number[qualname] = number + 1
        return number

    def local(self, name_or_tp, tp=None, data=None, owner=None):
        if isinstance(name_or_tp, TYPE_CLASS):
            qualname = "_"
            if data is None:
                data = tp
            tp = name_or_tp
        else:
            qualname = name_or_tp
        if data is None:
            data = "local"
        number = self.next_local_number(qualname)
        qualname = f"{qualname}{number}"
        symbol = tp(qualname, data, owner=owner, manager=self)
        return symbol

    def let_local(self, name_or_tp, tp=None, data=None, owner=None):
        symbol = self.local(name_or_tp, tp, data, owner=owner)
        symbol.value()
        return symbol

    def get_segment(self, segment):
        return self.segments[segment]

    def _to_segment(self, dev, begin=None, end=None):
        if isinstance(begin, str) and end is None:
            if self.devmngr is None:
                devspec = DeviceSpec("_", 10, 16)
            else:
                devspec = self.devmngr.get_devspec(dev)
            begin, end = _to_range(begin, devspec)
        if begin is None:
            begin = 0
        if end is None:
            end = maxsize
        return SEGMENTDEF(dev, LIMIT(begin, end))

    def set_segment(self, segment, dev, begin=None, end=None):
        self.segments[segment] = self._to_segment(dev, begin, end)

    def alias_segment(self, alias, segment):
        self.segments[alias] = self.get_segment(segment)

    def allocate(self, symbol):
        segment = symbol.data
        if self.devmngr is None:
            return segment
        if segment.startswith("%"):
            size = symbol.__class__._size_
            cache_key = f"{symbol.qualname};{segment};;{size}"
            device = self.devmngr.assign_device(segment[1:], size)
            self.assign_cache[cache_key] = device
            return device
        else:
            dev, limit = self.get_segment(segment)
            size = symbol.__class__._size_
            cache_key = f"{symbol.qualname};{segment};{dev};{size}"
            if cache_key not in self.cache:
                self.cache[cache_key] = self.devmngr.allocate(size, dev, limit)
            return self.cache[cache_key]

    def dumps_cache(self, cache=None):
        if cache is None:
            cache = self.cache
        return toml_dumps(cache, MyTomlEncoder())

    def dumps_assign_cache(self, cache=None):
        # cache = dict(natsorted(self.assign_cache.items(), key=lambda x: x[0]))
        cache = self.assign_cache
        return self.dumps_cache(cache)

    def loads_cache(self, s, *, remap=False, reset_alarm=False):
        assert self.devmngr is not None
        cache = {}
        if not remap:
            for cache_key, begin in toml_loads(s).items():
                if reset_alarm and cache_key.startswith("__ALARM__."):
                    # 알람 관련된 캐쉬를 제외시킨다.
                    # 결과적으로 다시 할당된다.
                    continue
                qualname, segment, dev, size = cache_key.split(";")
                devspec = self.devmngr.get_devspec(dev)
                size = int(size)
                begin, _ = _to_range(begin, devspec)
                end = begin + size
                cache[cache_key] = self.devmngr.assign_range(devspec.name, begin, end)
        self.cache = cache
        return cache

    def load_iomap(self, path=None):
        if path is None:
            if self.project is not None:
                path = self.project.options.get("iomap")
                if path is not None:
                    path = Path(path)
                    if not path.is_absolute():
                        path = self.project.project_path(path).resolve()
        if path is None:
            raise ValueError("IO 데이터 파일의 경로가 필요합니다")
        from .tools.iomap import load_iomap
        return load_iomap(path)

    def new_variable(self, qualname, type_name, data=None, owner=None):
        if type_name == "TIMER":
            tp = TIMER
        elif type_name == "ALARM" or type_name == "WARNING":
            tp = BOOL
            data = "alarm"
        elif type_name == "MESSAGE":
            tp = BOOL
            data = "message"
        elif type_name == "POINTER":
            tp = LABEL
        elif type_name == "INT":
            tp = INT
            data = "auto"
        elif type_name == "DINT":
            tp = DINT
            data = "auto"
        else:
            raise TypeError(f"{type_name!r} 자료형은 지원하지 않습니다")
        variable = self.new(qualname, tp, data, owner)
        return str(variable.value())
