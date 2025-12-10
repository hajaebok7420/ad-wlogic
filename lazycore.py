class LazyCore:
    def __init__(self):
        from . import core
        self.__dict__ = core.__dict__

core = LazyCore()
