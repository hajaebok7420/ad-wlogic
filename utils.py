import sys
import os
import time
from contextlib import contextmanager


@contextmanager
def runtime_display(message, output=sys.stdout):
    # output.write(message + ' 중 입니다....\r')
    start = time.time()
    try:
        yield
    finally:
        up = '\x1b[A'
        clear_eol = '\x1b[K'
        output.write(f'{message}: {time.time() - start:.4f}{clear_eol}\n')


def current_lineno():
    return sys._getframe(1).f_lineno


def lookupattr(obj, name):
    try:
        lookup = obj.lookup_attr
    except AttributeError:
        return obj, getattr(obj, name)
    return lookup(name)


def to_zerohex(n):
    hex = f'{n:X}'
    if hex[:1] in 'ABCEDF':
        hex = '0' + hex
    return hex

to_hex = to_zerohex
