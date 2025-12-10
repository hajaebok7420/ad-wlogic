from sys import maxsize

from intervaltree import Interval, IntervalTree

from .basics import _pack, _to_range


class DEVICE:
    def __init__(self,device):
        self.device = device

    def __str__(self):
        return self.device


class DeviceSpec:
    def __init__(self, name, base, size):
        self.name = name
        self.base = base
        self.size = size

    def to_device(self, name, num, is_bit=False):
        n, m = divmod(num, self.size)
        if self.base == 10:
            n = f"{n}"
        else:
            n = f"{n:X}"
            if n[:1] not in "0123456789":
                n = f"0{n}"
        m = f".{m:X}" if m > 0 or (self.size > 1 and is_bit) else ""
        return f"{name}{n}{m}"

    def __repr__(self):
        return f"DeviceSpec({self.name!r}, base={self.base}, size={self.size})"


class DeviceAllocateError(Exception):
    pass


class DeviceValue(Interval):
    @property
    def devspec(self):
        return self.data

    @devspec.setter
    def devspec(self, value):
        self.data = value

    def offset(self, index, stride, size):
        begin = self.begin + index * stride
        end = begin + size
        return DeviceValue(begin, end, self.data)

    def to_device(self):
        devspec = self.devspec
        return devspec.to_device(devspec.name, self.begin)

    def __repr__(self):
        return f"DeviceValue({self.begin}, {self.end}, {self.data!r})"

    def __str__(self):
        return f"DeviceValue({self.to_device()!r})"


class DevicePool:
    def __init__(self, name, devspec, begin=0, end=maxsize):
        self.name = name
        self.devspec = devspec
        ivs = [Interval(begin, end)] if isinstance(begin, int) else begin
        self.pool = IntervalTree(ivs)

    def allocate_size(self, size):
        """
        주어진 크기를 할당한다.
        """
        for iv in sorted(self.pool):
            dev_size = self.devspec.size
            begin = _pack(iv.begin, dev_size) if size >= dev_size else iv.begin
            end = begin + size
            if end <= iv.end:
                self.pool.chop(iv.begin, end)
                return DeviceValue(begin, end, self.devspec)
        raise DeviceAllocateError(f"{self.name!r}에 {size} 크기의 여유가 없습니다")

    def allocate_range(self, begin, end):
        """
        주어진 범위를 할당한다.
        """
        interval = Interval(begin, end)
        for iv in sorted(self.pool.overlap(interval)):
            if iv.contains_interval(interval):
                self.pool.chop(begin, end)
                return DeviceValue(begin, end, self.devspec)
        raise DeviceAllocateError(f"{self.name!r}에 {begin}..{end} 범위의 여유가 없습니다")

    def allocate(self, begin, end=None):
        if end is None:
            if isinstance(begin, str):
                begin, end = _to_range(begin, self.devspec)
            if end is None:
                return self.allocate_size(begin)
        return self.allocate_range(begin, end)

    def separate(self, begin, end=None, *, name=None):
        """
        주어진 범위를 분리한다.
        주어진 범위에 대해 새로운 풀을 만든다.
        이미 할당된 부분을 뺀 할당 가능한 부분은 새로운 풀로 옮겨지고,
        원래 풀은 해당 범위가 모두 할당된 것으로 처리한다.
        """
        if end is None and isinstance(begin, str):
            begin, end = _to_range(begin, self.devspec)
        pool = self.pool
        # 경계에 있는 범위를 자른다.
        pool.slice(begin)
        pool.slice(end)
        # 겹치는 범위를 분리한다.
        ivs = pool.overlap(begin, end)
        pool.chop(begin, end)
        if name is None:
            name = f"{self.name}[{begin}:{end}]"
        return self.__class__(name, self.devspec, ivs, None)

    def allocate_size_with_limit(self, size, limit):
        """
        제한 범위 안에서 주어진 크기를 할당한다.
        """
        for iv in sorted(self.pool.overlap(limit.begin, limit.end)):
            _begin = max(iv.begin, limit.begin)
            dev_size = self.devspec.size
            begin = _pack(_begin, dev_size) if size >= dev_size else _begin
            end = begin + size
            if end <= iv.end and end <= limit.end:
                self.pool.chop(_begin, end)
                return DeviceValue(begin, end, self.devspec)
        raise DeviceAllocateError(f"{self.name!r}의 {limit.begin}..{limit.end} 범위에는 {size} 크기의 여유가 없습니다")
