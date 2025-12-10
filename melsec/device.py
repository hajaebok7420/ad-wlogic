import re

from ..device_ex import DeviceSpec, DevicePool, DeviceValue, DEVICE
from ..symmngr import TYPE
from ..basics import attribute_error


NAME_re = re.compile(r'BL|D[XY]|F[DXY]|S[MDXYBW]|Z[RZ]|[@A-Z\./\\]', re.I)
HEXDEV_re = re.compile(r'X|Y|B|W|DX|DY|FX|FY|U|H|\.', re.I)
DEC_re = re.compile(r'[+-]?[0-9]+')
HEX_re = re.compile(r'[+-]?[0-9A-Fa-f]+')
MAINDEV_re = re.compile(r'D[XY]|F[DXY]|S[MDXYBW]|ZR|[ABCDEFGH]|[LMN]|[PRSTVWXY]', re.I)


class DEV:
    '''디바이스의 이름과 번호를 분리 관리한다.'''
    _fmt_ = {10: '{}', 16: '{:X}'}

    def __init__(self, name, num=0, base=None):
        if name == '/':
            name = '\\'
        self.name = name.upper()
        if base is None:
            self.base = 16 if HEXDEV_re.match(name) is not None else 10
        else:
            assert base == 10 or base == 16
            self.base = base
        
        # 주소도 내부적으로는 문자로 저장한다.
        # 주소부를 문자로 저장하는 것은 연산이 없다면
        # 원래 형태를 유지하기 위한 것이다.
        if isinstance(num, int):
            self.n = num
        elif self.base == 16:
            self.num = num.upper()
        else:
            self.num = num

    @property
    def n(self):
        '''숫자로서의 주소 부분을 돌려준다.'''
        return int(self.num, self.base)

    @n.setter
    def n(self, value):
        ''' 주소부를 설정된 진수에 맞게 문자로 바꿔서 설정한다.
        '''
        self.num = self._fmt_[self.base].format(value)

    def copy(self):
        return DEV(self.name, self.num, self.base)

    def is_zindex(self):
        return self.name in ('Z', 'ZZ')

    def change_name(self, newdev):
        self.name = newdev.name
        if self.base != newdev.base:
            n = self.n
            self.base = newdev.base
            self.n = n

    def __add__(self, other):
        return self.copy().__iadd__(other)

    def __radd__(self, left):
        return self.copy().__iadd__(left)

    def __iadd__(self, other):
        if isinstance(other, DEV):
            return self._iadd_dev(other)
        if isinstance(other, int):
            self.n += other
            return self
        if isinstance(other, tuple):
            return self._iadd_dev(DEV(*other))
        if not other:
            return self
        raise ValueError(f'더할 수 없습니다: {other}')

    def _iadd_dev(self, other):
        if other.name:
            self.name = other.name
        self.n += other.n
        return self

    def __repr__(self):
        return f'{self.__class__.__name__}(name={self.name!r}, num={self.num!r})'

    def __str__(self):
        name = self.name
        if name == '\\' or name == '@':
            return name
        return f'{name}{self.num}'


class DevLexer:
    def next(self, n=1):
        b = self.index
        e = self.index = b + n
        return self.data[b:e]

    def match(self, _re):
        m = _re.match(self.data, self.index)
        if m is None:
            return
        self.index = m.end()
        return m.group()

    def _name(self):
        return self.match(NAME_re)

    def _dec(self):
        m = self.match(DEC_re)
        if m is None:
            return
        return m, 10

    def _hex(self):
        m = self.match(HEX_re)
        if m is None:
            return
        return m, 16

    def lex(self, data):
        if isinstance(data, int):
            return [DEV('', data, 10)]
        if not isinstance(data, str):
            return None

        devs = []
        self.data = data
        if data[:1] == '%':
            self.index = 1
        else:
            self.index = 0

        m = self.match(DEC_re)
        if m is not None:
            return [DEV('', m, 10)]

        end = len(data)
        main_devs = 0
        while self.index < end:
            name = self._name()
            if name is None:
                return None
            if name in '@/\\':
                num = ('0', 10)
            elif HEXDEV_re.match(name):
                num = self._hex()
            else:
                num = self._dec()
            if num is None:
                return None
            if MAINDEV_re.match(name):
                # 한 표현에서 메인 디바이스는 하나만 있어야 한다.
                # BAR0은 BA와 R0이지만 디바이스는 아니다.
                # TODO: 엄격한 구분을 위해 파싱 할 것!
                if main_devs > 0:
                    return None
                main_devs += 1
            devs.append(DEV(name, *num))

        return devs

_dev_lexer = DevLexer()


def isdevice(dev):
    if isinstance(dev, DEVICE):
        return True
    return _dev_lexer.lex(dev) is not None


class InvalidDevice(ValueError):
    pass


class DEVICE:
    def __init__(self, devs, source=None):
        if isinstance(devs, DEVICE):
            source = devs
            self._copy_init(source.devs, source)
        elif source is None:
            if isinstance(devs, str):
                result = _dev_lexer.lex(devs)
                if result is None:
                    raise InvalidDevice(f'디바이스가 아닙니다: {devs!r}')
                devs = result
            assert len(devs) > 0
            self.devs = devs
            self._search_main()
        else:
            self._copy_init(devs, source)

    def _copy_init(self, devs, source):
        self.devs = list(devs)
        self._bitcount = source._bitcount
        self._main = source._main
        self._zindex = source._zindex
        self._mainbit = source._mainbit

    def _search_main(self):
        '''주 디바이스를 찾는다.'''
        indirect = None
        bitcount = None
        main = 0
        # U0/G2000
        for i, dev in enumerate(self.devs):
            if dev.name == '\\':
                main = i + 1
            if dev.name == '@':
                indirect = i
        if not(indirect is None or indirect == 0):
            raise ValueError('간접번지(@)는 맨 앞에 와야 합니다')

        end = len(self)
        # @D3000
        if self.devs[main].name == '@' and (main + 1) < end:
            main += 1

        # K2M8000
        if self.devs[main].name == 'K' and (main + 1) < end:
            bitcount = 0
            main += 1

        # 비트표현은 메인 바로 뒤에 온다.
        # 단, 인덱스가 있으면 인덱스 다음으로 밀린다.
        # 없을 수도 있으므로 그냥 위치만 잡아 둔다.
        # D7000.1
        # D1234Z3.8
        zindex = None
        mainbit = main + 1
        if mainbit < end:
            if self.devs[mainbit].is_zindex():
                zindex = mainbit
                mainbit += 1

        # 인덱스 뿐인 경우 main과 zindex의 값을 같게 한다.
        if zindex is None and self.devs[main].is_zindex():
            zindex = main

        self._bitcount = bitcount
        self._main = main
        self._zindex = zindex
        self._mainbit = mainbit

    def __len__(self):
        return len(self.devs)

    def insert(self, index, value):
        return self.devs.insert(index, value)

    @property
    def main(self):
        if self._main < len(self):
            return self.devs[self._main]
        raise IndexError(f'주 요소의 위치가 이상합니다')

    @main.setter
    def main(self, value):
        if self._main < len(self):
            self.devs[self._main] = value
            return
        raise IndexError(f'주 요소의 위치가 이상합니다')

    @property
    def mainbit(self):
        mainbit_index = self._mainbit
        if mainbit_index < len(self):
            mainbit = self.devs[mainbit_index]
            if mainbit.name == '.':
                return mainbit
        return

    @mainbit.setter
    def mainbit(self, value):
        mainbit_index = self._mainbit
        if mainbit_index < len(self):
            mainbit = self.devs[mainbit_index]
            if mainbit.name == '.':
                self.devs[mainbit_index] = value
        self.insert(mainbit_index, value)

    @property
    def zindex(self):
        if self._zindex is None:
            return
        if self._zindex < len(self):
            return self.devs[self._zindex]
        raise IndexError(f'인덱스 요소의 위치가 이상합니다')

    @zindex.setter
    def zindex(self, value):
        if self._zindex is None:
            zindex = self._zindex = self._main + 1
            self.insert(zindex, value)
            self._mainbit += 1
        elif self._zindex < len(self):
            self.devs[self._zindex] = value
        else:
            raise IndexError(f'인덱스 요소의 위치가 이상합니다')

    @property
    def bitcount(self):
        if self._bitcount is None:
            return
        if self._bitcount < len(self):
            return self.devs[self._bitcount]
        raise IndexError(f'인덱스 요소의 위치가 이상합니다')

    @bitcount.setter
    def bitcount(self, value):
        if self._bitcount is None:
            bitcount = self._bitcount = self._main
            self.insert(bitcount, value)
            self._main += 1
        elif self._bitcount < len(self):
            self.devs[self._bitcount] = value
        else:
            raise IndexError(f'인덱스 요소의 위치가 이상합니다')

    def copy(self):
        return DEVICE([dev.copy() for dev in self.devs], self)

    def __getattr__(self, name):
        if len(name) == 2 and name[:1] == '_' and name[1:] in '0123456789ABCDEFabcdef':
            return self[[int(name[1:], 16)]]
        if len(name) == 1 and name in '0123456789ABCDEFabcdef':
            return self[[int(name, 16)]]
        raise attribute_error(self, name)

    def __getitem__(self, index):
        if isinstance(index, str) and len(index) == 2 and index[:1] == '_' and index[1:] in '0123456789ABCDEFabcdef':
            index = [int(index[1:], 16)]
        if isinstance(index, list) and len(index) == 1 and isinstance(index[0], int):
            return self.copy()._iadd_int_m_n(0, index[0])
        return self.copy().__iadd__(index)

    def __add__(self, other):
        return self.copy().__iadd__(other)

    def __radd__(self, other):
        return self.copy().__iadd__(other)

    def __iadd__(self, other):
        '''두 디바이스를 더한다'''
        if isinstance(other, DEVICE):
            return self._iadd_device(other)
        if isinstance(other, int):
            return self._iadd_int_n(other)
        if isinstance(other, str):
            return self._iadd_str(other)
        if isinstance(other, list) and len(other) == 1 and isinstance(other[0], int):
            return self._iadd_int_m_n(0, other[0])
        raise TypeError(f'더할 수 없습니다: {self!r} + {other!r}')

    def _iadd_zindex(self, zdev):
        if self._zindex is None:
            self.zindex = zdev.copy()
        else:
            self.zindex.n += zdev.n
        return self

    def _iadd_bitcount(self, bcdev):
        if self._bitcount is None:
            self.bitcount = bcdev.copy()
        else:
            self.bitcount.n += bcdev.n
        return self

    def _iadd_device(self, other):
        if other._bitcount is not None:
            self._iadd_bitcount(other.bitcount)

        if other._zindex is not None:
            self._iadd_zindex(other.zindex)
            # 인덱스 뿐이라면 여기서 중단한다.
            if other._main == other._zindex:
                return self

        main = self.main
        other_main = other.main

        # other가 이름이 있으면 그 이름으로 대체된다.
        other_name = other_main.name
        if other_name != '' and  other_name != '.':
            main.change_name(other_main)

        # other의 main이 bit이면 0, n으로 처리한다.
        if other_main.name == '.':
            return self._iadd_int_m_n(0, other_main.n)

        # other의 m, n을 얻는다.
        m = other_main.n
        other_mainbit = other.mainbit
        if other_mainbit:
            n = other_mainbit.n
        else:
            n = None

        # mainbit와 n의 값에 따라 어디에 더할지 결정한다.
        if n is not None:
            return self._iadd_int_m_n(m, n)
        elif self.mainbit:
            return self._iadd_int_m_n(0, m)
        else:
            return self._iadd_int_n(m)

    def _iadd_str(self, s):
        if s[:1] == '%':
            return self._iadd_device(DEVICE(s))
        elif '.' in s:
            m, n = s.split('.')
            if m == '':
                m = 0
            else:
                m = int(m)
            if n == '':
                # '0.'처럼 비트 자리를 비웠으면
                # 비트가 없는 워드면 주소부에만 더해지도록 처리한다.
                if self.mainbit is None:
                    return self._iadd_int_n(m)
                n = 0
            else:
                n = int(n, 16)
            return self._iadd_int_m_n(m, n)
        else:
            return self._iadd_int_n(int(s))

    def _iadd_int_n(self, n):
        # 비트가 있으면 비트에 더하고, 아니면 워드에 더한다.
        mainbit = self.mainbit
        if mainbit:
            nn = mainbit.n + n
            if nn < 16:
                mainbit.n = nn
            else:
                self.main.n += nn // 16
                mainbit.n = nn % 16
        else:
            self.main.n += n
        return self

    def _iadd_int_m_n(self, m, n):
        # m은 워드, n은 비트에 더한다.
        main = self.main
        mainbit = self.mainbit
        # 비트 자리가 없으면 추가한다.
        if mainbit is None:
            mainbit = DEV('.', '0', 16)
            self.mainbit = mainbit
        mm = main.n + m
        nn = mainbit.n + n
        if nn < 16:
            mainbit.n = nn
        else:
            mm += nn // 16
            mainbit.n = nn % 16
        main.n = mm
        return self

    def get_prefix(self):
        return ''.join(str(dev) for dev in self.devs[:self._main])

    def to_word_bit(self):
        return self.main.n, self.mainbit.n if self.mainbit else 0

    def to_device(self):
        return ''.join(str(dev) for dev in self.devs)

    def __str__(self):
        return self.to_device()

    def __repr__(self):
        return f'{self.__class__.__name__}({self.__str__()!r})'


TYPE._device_class_ = DEVICE


class DEVSPEC(DeviceSpec):
    def with_prefix(self, prefix):
        return DEVSPEC(f"{prefix}{self.name}", self.base, self.size)


class DEVSPEC_R(DEVSPEC):
    def to_device(self, name, num, is_bit=False):
        # 기본적으로는 주어진 이름을 그대로 사용하지만
        # 32768 이상이면 이름을 ZR로 한다.
        if name != "":
            n, m = divmod(num, 16)
            if n > 32767:
                name = "ZR"
        return super().to_device(name, num, is_bit)


class MelsecDeviceManager:
    def __init__(self):
        self.allspecs = {spec.name: spec for spec in [
            # managed
            DEVSPEC("M", 10, 1),
            DEVSPEC("L", 10, 1),
            DEVSPEC("D", 10, 16),
            DEVSPEC_R("R", 10, 16),
            DEVSPEC("X", 16, 1),
            DEVSPEC("Y", 16, 1),
            DEVSPEC("B", 16, 1),
            DEVSPEC("W", 16, 16),
            DEVSPEC("T", 10, 1),
            DEVSPEC("C", 10, 1),
            DEVSPEC("P", 10, 1),
            DEVSPEC("V", 10, 1),

            # unmanaged
            DEVSPEC("FD", 10, 16),
            DEVSPEC("FX", 16, 1),
            DEVSPEC("FY", 16, 1),
            DEVSPEC("SM", 10, 1),
            DEVSPEC("SD", 10, 16),
            DEVSPEC("G", 10, 16),
        ]}

        self.devpools = {}
        managed_devs = ["M", "L", "D", "R", "X", "Y", "B", "W", "T", "C", "P", "V"]
        for dev in managed_devs:
            devspec = self.allspecs[dev]
            self.devpools[devspec.name] = DevicePool(devspec.name, devspec)

        self.allspecs["ZR"] = self.allspecs["R"]
        self.devpools["ZR"] = self.devpools["R"]

    def set_default_segments(self, setter):
        setter("auto", "D", 0)
        setter("retain", "R", 0)
        setter("local", "D", 0)
        setter("timer", "T", 0)
        setter("counter", "C", 0)
        setter("label", "P", 0)
        setter("m", "M", 0)
        setter("l", "L", 0)
        setter("d", "D", 0)
        setter("r", "R", 0)

    def get_devspec(self, dev):
        # return self.devpools[dev].devspec
        return self.allspecs[dev]

    def split_device(self, device):
        if device in self.devpools:
            return device, 0
        dev = device[:1]
        if dev not in self.devpools:
            raise ValueError(f"{dev!r}는 세그먼트에 사용할 수 없는 디바이스입니다")
        return dev, device[1:]

    def assign_device(self, s_device, size=None):
        device = DEVICE(s_device)
        devspec = self.allspecs.get(device.main.name, None)
        if devspec is not None:
            word, bit = device.to_word_bit()
            begin = word * devspec.size + bit
            end = begin + (devspec.size if size is None else size)
            if devspec.name in self.devpools:
                return self.devpools[devspec.name].allocate_range(begin, end)
            else:
                if device.main.name == "G":
                    prefix = device.get_prefix()
                    if prefix:
                        devspec = devspec.with_prefix(prefix)
                return DeviceValue(begin, end, devspec)
        else:
            return device

    def assign_range(self, dev, begin, end):
        return self.devpools[dev].allocate_range(begin, end)

    def allocate(self, size, dev, limit):
        return self.devpools[dev].allocate_size_with_limit(size, limit)
