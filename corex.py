from .core import FaUnit, Variable, FaCode


# 새 코드 출력 시스템은
# 유닛이 코드를 출력할 위치에 관여하지 않도록 하는 것이다.
# 지금 처럼 target이 지정된 code 객체를 스스로 만들어내고,
# 그것을 자신이 가지고 있는 것이 아니라
# 아주 수동적으로 아무 고민없이 그냥 주어진 code에 코드를 출력한다. 끝!
# 즉, 코드를 출력받은 쪽에서 무엇을 하든 관여하지 않는다.


# class VariableEx(Variable):
#     def __init__(self, type, expr, count=1):
#         super().__init__(type, expr, count)
#         self.name = None

#     def __set_name__(self, owner, name):
#         self.name = name

#     def __get__(self, instance, owner):
#         if instance is None:
#             return self
#         value = instance.lookup_value(self.expr)
#         if isinstance(value, AddressPool):
#             return instance._mapping(self.name, value)
#         return value

#     def __set__(self, instance, value):
#         raise NotImplementedError()

#     def __delete__(self, instance):
#         raise NotImplementedError()


class FaUnitEx(FaUnit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
    def declare(self, name, type, value=None):
        cls = self.__class__
        cls.vars.append(name)
        setattr(cls, name, Variable(type, value))

    def emit(self, code):
        # 기존 코드 출력 시스템은 아무 것도 하지 않는다.
        #self.codes.clear()
        pass
    
    def emit_control(self, code):
        '''메인루틴을 출력한다.'''
        return

    def emit_subroutine(self, code):
        '''서버루틴을 출력한다.'''
        return

    def emit_ex(self, code):
        self.emit_control(code)
        with code.subroutine():
            self.emit_subroutine(code)

    def EMIT(self, code):
        self.emit_ex(code=code)


def build_program(main_unit, filename):
    line = main_unit.line

    main = FaCode()
    main_unit.emit_control(main)
    sub = FaCode() 
    main_unit.emit_subroutine(sub)

    path = line.output_dir / filename
    print(f'{path.stem!r}')
    line.output_codes(path, [main.link()], [sub.link()])
