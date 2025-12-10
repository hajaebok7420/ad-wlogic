from .error import attribute_error
from .manager import AddressPool
from .device import DEVICE
from .logicast import LySymbolValue


__all__ = [
    'FaSymbol',
    'FaSymbolFactory',
    'FaUnitFactory',
    'FaLookupValueDescriptor',
    'LookupList',
    'FaLookupListDescriptor']


class FaSymbol:
    def __init__(self, owner, name, desc):
        self.owner = owner
        self.name = name
        if desc.expr is None:
            self.type, self.expr = self._default_expr(desc.type)
        else:
            self.type = desc.type
            self.expr = desc.expr
        self.count = desc.count
        self.align = desc.align
        self._value = None

    def _default_expr(self, type_):
        if type_ == 'TIMER':
            return 'BOOL', '__bank__timer'
        if type_ in ('LABEL', 'POINTER'):
            return 'LABEL', '__bank__label'
        if type_ in ('ALARM', 'WARNING'):
            return 'BOOL', '__bank__alarm'
        return type_, '__bank__auto'

    def value(self):
        value = self._value
        if value is None:
            value = self._value = self._lookup()
        return value

    def update(self, expr):
        self._value = None
        self.expr = expr

    def _lookup(self):
        value = self.owner.lookup_value(self.expr)
        if isinstance(value, AddressPool):
            value = value.allocate(self.type, self.count, self.align)
        # return value
        return LySymbolValue.from_(self.owner, self.name, value)

    def qualname(self):
        return f'{self.owner.qualname()}.{self.name}'

    def lookup_attr(self, name):
        return self, getattr(self, name)

    def __repr__(self):
        qualname = self.owner.qualname()
        if not qualname:
            qualname = self.owner.name
        return f'{self.__class__.__name__}({qualname}, {self.name!r}, {self.expr!r}, {self._value!r})'


class FaFactoryBase:
    def __init__(self, *, name=None):
        self._name = name

    def __set_name__(self, owner, name):
        self._name = name

    def get_name(self):
        if self._name is None:
            raise ValueError('이름이 지정되지 않았습니다')
        return self._name

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.__getattr__(self.get_name())

    # def __set__(self, instance, value):
    #     print(self._name, instance, owner)
    #     instance.__dict__[self.get_name()] = value
    #     # setattr(instance, self.get_name(), value)
    #     # raise NotImplementedError()

    # def __delete__(self, instance):
    #     # del instance.__dict__[self.get_name()]
    #     raise NotImplementedError()


class FaSymbolFactory(FaFactoryBase):
    def __init__(self, type_, expr=None, count=1, align=None, *, name=None):
        assert isinstance(type_, str)
        super().__init__(name=name)
        if '[' in type_:
            type_, count = type_.split('[')
            count = int(count.replace(']', ''), 0)
        self.type = type_
        self.expr = expr
        self.count = count
        self.align = align

    # def _get_symbol(self, instance, new=False):
    #     name = self.get_name()
    #     ns = instance.__symbols__
    #     if new or name not in ns:
    #         symbol = ns[name] = FaSymbol(instance, name, self)
    #         return symbol
    #     return ns[name]

    # def _set_symbol(self, instance, value):
    #     instance.__symbols__[self.get_name()] = value

    # def __get__(self, instance, owner):
    #     if instance is None:
    #         return self
    #     symbol = self._get_symbol(instance)
    #     return symbol.value()

    # def __set__(self, instance, value):
    #     if isinstance(value, FaSymbol):
    #         self._set_symbol(instance, value)
    #     elif isinstance(value, (int, str)):
    #         symbol = self._get_symbol(instance)
    #         symbol.update(value)
    #     else:
    #         raise ValueError(f'심볼에 할당할 수 없는 값입니다: {value!r}')

    # def __delete__(self, instance):
    #     del instance.__symbols__[self.get_name()]

    def __call__(self, instance, name):
        return FaSymbol(instance, name, self)

    # def copy(self):
    #     return self.__class__(self.type, self.expr, self.count, name=self._name)

    def __repr__(self):
        return f'{self.__class__.__name__}({self._name!r}, {self.type!r}, {self.expr!r}, {self.count!r})'


class FaUnitFactory(FaFactoryBase):
    def __init__(self, unit, *args, **kwds):
        super().__init__()
        self.unit = unit
        self.args = args
        self.kwds = kwds

    # def __get__(self, instance, owner):
    #     if instance is None:
    #         return self
    #     name = self.get_name()
    #     ns = instance.__dict__
    #     if name not in ns:
    #         value = ns[name] = self.unit(*self.args, **self.kwds, name=name, parent=instance)
    #         return value
    #     return ns[name]

    # def __set__(self, instance, value):
    #     name = self.get_name()
    #     ns = instance.__dict__
    #     if name not in ns:
    #         value.set_parent(instance)
    #     ns[name] = value

    def __call__(self, instance, name):
        return self.unit(*self.args, **self.kwds, name=name, parent=instance)


class FaBaseDescriptor:
    def __init__(self):
        self.name = None

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner):
        if instance is None:
            return self
        try:
            expr = instance.__dict__[self.name]
        except KeyError:
            raise attribute_error(instance, self.name)
        return self._check(instance, expr)

    def _check(self, instance, expr):
        return expr

    def __set__(self, instance, value):
        instance.__dict__[self.name] = value

    def __delete__(self, instance):
        del instance.__dict__[self.name]


class FaLookupValueDescriptor(FaBaseDescriptor):
    def _check(self, instance, expr):
        return instance.lookup_value(expr)


class LookupList(list):
    def __init__(self, unit, items):
        super().__init__(items)
        self.unit = unit

    def __getitem__(self, index):
        return self.unit.lookup_value(super().__getitem__(index))

    def __setitem__(self, index, value):
        raise Exception(f'{self!r} 객체는 항목을 고칠 수 없습니다')


class FaLookupListDescriptor(FaBaseDescriptor):
    def _check(self, instance, expr):
        if isinstance(expr, LookupList):
            return expr
        if isinstance(expr, list):
            return LookupList(instance, expr)
        return instance.lookup_value(expr)
