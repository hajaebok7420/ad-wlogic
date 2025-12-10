import ast
from ast import AST, arguments, Module, FunctionDef, Load, Expr, Call, Name, Raise


class LogicError(Exception):
    def __init__(self, node=None, message=None):
        if message is None and not isinstance(node, AST):
            message = node
            node = None
        if message is None:
            message = '로직으로 처리할 수 없습니다'
        if node is not None:
            message = f'{message}: node={ast.dump(node)}'
        super().__init__(message)


def make_traceback(lineno=1, funcname='<module>', filename='<string>'):
    """ 주어진 모듈, 함수, 라인이 적용된 traceback을 만든다.
    예외가 발생한 위치를 다르게 하고 싶을 때
    이렇게 만들어진 traceback을 with_traceback에 전달함으로써
    출력되는 예외 정보에 필요로 하는 것이 나오도록 할 수 있다.
        raise Exception().with_traceback(make_traceback(100, 'function', 'module.py'))
    """
    # attributes = {'lineno': lineno, 'col_offset': 0}
    # body = [
    #     FunctionDef(funcname, arguments([], None, [], [], None, []),
    #         [Raise(Name('Exception', Load(), **attributes), None, **attributes)],
    #         [], None, **attributes),
    #     Expr(Call(Name(funcname, Load(), **attributes), [], [], **attributes), **attributes)
    #     ]
    src = 'def f(): raise Exception()\nf()'
    node = ast.parse(src)
    node.body[0].name = funcname
    node.body[1].value.func.id = funcname
    node = ast.increment_lineno(node, lineno - 1)
    code = compile(node, filename, 'exec')
    try:
        exec(code)
    except Exception as exc:
        tb = exc.__traceback__
        while tb.tb_next is not None:
            tb = tb.tb_next
        return tb

def append_traceback(base_tb, append_tb):
    tb = base_tb
    while tb.tb_next is not None:
        tb = tb.tb_next
    last_code = tb.tb_frame.f_code
    append_code = append_tb.tb_frame.f_code
    if not (last_code.co_filename == append_code.co_filename
            and last_code.co_name == append_code.co_name
            and tb.tb_lineno == append_tb.tb_lineno):
        tb.tb_next = append_tb
    return base_tb

def attribute_error(obj: object, attr: str) -> AttributeError:
    return AttributeError(f'type object {obj.__class__.__name__!r} has no attribute {attr!r}')
