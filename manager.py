from .device import DEVICE, DEV, DeviceValueError


class AddressPool:
    _size_ = {'DINT': 2}
    _align_ = {}

    def __init__(self, name, begin, base=10):
        self.name = name
        self.begin = begin
        self.next = begin
        self.base = base

    def allocate(self, type, count=1):
        size = self._size_.get(type, 1) * count
        align = self._align_.get(type, 1)

        addr = self.next
        if align > 1:
            addr = (addr + align - 1) // align * align
        self.next = addr + size

        return DEVICE([DEV(self.name, addr, self.base)])

    def __repr__(self):
        return f'{self.__class__.__name__}(name={self.name!r}, next={self.next})'


class AddressPoolWithBit(AddressPool):
    _size_ = {'BOOL': 1, 'DINT': 32}
    _align_ = {'BOOL': 1}

    def __init__(self, name, begin, base=10):
        super().__init__(name, begin * 16, base)

    def allocate(self, type, count=1):
        size = self._size_.get(type, 16) * count
        align = self._align_.get(type, 16)

        addr = self.next
        if align > 1:
            addr = (addr + align - 1) // align * align
        self.next = addr + size

        num, bit = divmod(addr, 16)
        if align == 1:
            return DEVICE([DEV(self.name, num, self.base), DEV('.', bit, 16)])
        else:
            assert bit == 0
            return DEVICE([DEV(self.name, num, self.base)])

    def __repr__(self):
        return f'{self.__class__.__name__}(name={self.name!r}, next={divmod(self.next, 16)})'


# 뱅크별 어드레스 풀
_pool_bank_ = {
    'm': lambda begin: AddressPool('M', begin, 10),
    'l': lambda begin: AddressPool('L', begin, 10),
    'd': lambda begin: AddressPoolWithBit('D', begin, 10),
    'r': lambda begin: AddressPoolWithBit('R', begin, 10),
    'zr': lambda begin: AddressPoolWithBit('ZR', begin, 10),
    't': lambda begin: AddressPool('T', begin, 10),
    'p': lambda begin: AddressPool('P', begin, 10),
    'x': lambda begin: AddressPool('X', begin, 16),
    'y': lambda begin: AddressPool('Y', begin, 16),
    'b': lambda begin: AddressPool('B', begin, 16),
    'w': lambda begin: AddressPoolWithBit('W', begin, 16)}

def new_address_pool(bank, begin):
    if bank in _pool_bank_:
        return _pool_bank_[bank](begin)

    try:
        dev = DEVICE(begin).main
        if dev.name in ('D', 'R', 'ZR', 'W'):
            return AddressPoolWithBit(dev.name, dev.n, dev.base)
        return AddressPool(dev.name, dev.n, dev.base)
    except DeviceValueError:
        raise ValueError(f'어드레스풀 뱅크에 사용할 수 없는 디바이스입니다: {begin!r}')

    raise ValueError(f'지원하지 않는 어드레스풀 뱅크입니다: {bank!r} {begin!r}')
