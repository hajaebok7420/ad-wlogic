from sys import _getframe
from collections import namedtuple
import ast
from pathlib import Path


class CODE:
    pass


class Nothing:
    pass


nothing = Nothing()


BeginEnd = namedtuple("BeginEnd", "begin end".split())


def _pack(n, p):
    if p > 1:
        return (n + p - 1) // p * p
    return n


def _to_num(s, base=10):
    if not s:
        return 0
    x = s[:1]
    if x == "#":
        return int(s[1:], 10)
    if x == "$":
        return int(s[1:], 16)
    return int(s, base)


def _to_index(s, base=10, size=16):
    if "." in s:
        n, m = s.split(".")
        return _to_num(n, base) * size + _to_num(m, 16)
    else:
        return _to_num(s, base) * size


def _to_range(expr, devspec):
    base = devspec.base
    size = devspec.size
    if ":" in expr:
        begin, _sep, end = expr.partition(":")
        return _to_index(begin, base, size), _to_index(end, base, size)
    elif ".." in expr:
        begin, _sep, end = expr.partition("..")
        return _to_index(begin, base, size), _to_index(end, base, size) + size
    else:
        return _to_index(expr, base, size), None


def make_traceback(lineno=1, funcname='<module>', filename='<string>'):
    """ 주어진 모듈, 함수, 라인이 적용된 traceback을 만든다.
    예외가 발생한 위치를 다르게 하고 싶을 때
    이렇게 만들어진 traceback을 with_traceback에 전달함으로써
    출력되는 예외 정보에 필요로 하는 것이 나오도록 할 수 있다.
        raise Exception().with_traceback(make_traceback(100, 'function', 'module.py'))
    """
    node = ast.parse('def funcname(): raise Exception\nfuncname()')
    node.body[0].name = funcname
    node.body[1].value.func.id = funcname
    ast.increment_lineno(node, lineno - 1)
    code = compile(node, filename, 'exec')
    try:
        exec(code)
    except Exception as exc:
        tb = exc.__traceback__
        while tb.tb_next is not None:
            tb = tb.tb_next
        return tb


def attribute_error(obj: object, attr: str) -> AttributeError:
    qualname = getattr(obj, "qualname", None)
    if qualname is not None:
        if callable(qualname):
            qualname = qualname()
    else:
        qualname = obj.__class__.__name__
    return AttributeError(f'type object {qualname!r} has no attribute {attr!r}')


def current_lineno(level=0):
    """이 함수를 호출한 곳의 줄번호를 구한다.
    level이 커지면 단계만큼 그 이전의 호출 위치를 구한다.
    """
    return _getframe(level + 1).f_lineno


def lookup_attr(obj, name):
    try:
        lookup = obj.lookup
    except AttributeError:
        return obj, getattr(obj, name)
    return lookup(name)


def to_zerohex(n, lower=False):
    """`n`을 16진수 문자열로 바꾼다.
    첫 문자가 ABCDEF이면 앞에 0을 추가한다."""
    hex = f'{n:x}' if lower else f'{n:X}'
    if hex[:1] in 'ABCEDFabcdef':
        return f'0{hex}'
    return hex


def _get_caller_code(level=0):
    try:
        # 호출자의 code를 가져온다.
        return _getframe(level + 2).f_locals["code"]
    except KeyError:
        raise RuntimeError("code를 찾을 수 없습니다")


def safe_dir(dir):
    if not isinstance(dir, Path):
        dir = Path(dir)
    dir.mkdir(parents=True, exist_ok=True)
    return dir


def isiterable(o):
    try:
        it = iter(o)
    except TypeError: 
        return False
    return True
