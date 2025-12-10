import sys
import re
import ast
from contextlib import contextmanager
from ast import (
    copy_location, increment_lineno, walk as ast_walk,
    AST, arguments, arg, keyword, Load, Store, USub, And, Or, Not, BitAnd,
    Module, FunctionDef, Try, If, Raise, Expr, Assign, ImportFrom, alias, With, withitem,
    Name, Attribute, Call, Starred, Compare, Subscript, JoinedStr, BoolOp, UnaryOp,
    List, Tuple, Set, Dict, Pass, Constant)
from .logicast import (
    ast_parse, ast_dump, ast_to_source, fix_location, search_lastnode,
    ModeNodeTransformer, AbandonVisit, LyNot)


class LogicFrame:
    pass


class LogicPreprocess(ModeNodeTransformer):
    def __init__(self):
        super().__init__()
        self.faunit_count = 0
        self._locals = []
        self._necessary_aliases = {}
        self._frame_stack = []

    # 지역 변수 판별을 위한 이름공간 관련 메소드

    @contextmanager
    def locals(self):
        '''지역변수 이름공간을 추가한다.
        함수에서 함수를 정의하면 이름공간이 여러개가 된다.'''
        self._locals.append({})
        try:
            yield self
        finally:
            self._locals.pop()

    def add_local(self, name, node):
        '''현 지역변수 이름공간에 변수를 추가한다.'''
        try:
            ns = self._locals[-1]
        except IndexError:
            if len(self._locals) == 0:
                # emit_ 또는 step_ 으로 시작하는 함수가 자기 이름을 등록할 때,
                # 이미 이름공간은 초기화됐으므로 예외가 생기게 되는데 무시한다.
                return
            raise
        ns[name] = node

    def is_local(self, name):
        '''전체 지역변수 이름공간을 모두 검색해서 지역변수인지 판단한다.
        바깥 함수에 정의된 것도 지역변수로 판단한다.'''
        for ns in self._locals:
            if name in ns:
                return True
        return False

    def _frame_begin(self):
        self._frame_stack.append(LogicFrame())

    def _frame_end(self):
        self._frame_stack.pop()

    def _get_frame(self):
        return self._frame_stack[-1]

    # 스텝 관련 메소드들

    # def _gather_methods(self, node):
    #     frame = self._get_frame()
    #     steps = frame.steps = {}
    #     for stmt in node.body:
    #         if isinstance(stmt, FunctionDef):
    #             prefix, _, name = stmt.name.partition('_')
    #             if _ != '_':
    #                 continue
    #             if prefix == 'step':
    #                 steps[name] = len(steps)  # index
    #             elif prefix == 'state':
    #                 pass
    #             elif prefix == 'command':
    #                 pass
    #     frame.step_names = list(steps.keys())

    # def _next_step(self, thisstep_name):
    #     frame = self._get_frame()
    #     thisstep_index = frame.steps.get(thisstep_name, None)
    #     if thisstep_index is not None:
    #         nextstep_index = thisstep_index + 1
    #         if nextstep_index < len(frame.step_names):
    #             return frame.step_names[nextstep_index]
    #     return None

    # def _declare_steps(self, node):
    #     frame = self._get_frame()
    #     if frame.steps:
    #         keys = []
    #         values = []
    #         for name in frame.steps.keys():
    #             keys.append(Constant(name))
    #             values.append(Name(f'step_{name}', Load()))
    #         steps = Assign([Name('_steps', Store())], Dict(keys, values))
    #         return [fix_location(steps, node)]
    #     else:
    #         return []

    # 노드를 평가하거나 새로 만드는 편의 메소드들

    def _get_decorator_name(self, node):
        decorator_list = node.decorator_list
        if decorator_list:
            decorator = decorator_list[0]
            if isinstance(decorator, Name):
                return decorator.id
            if isinstance(decorator, Call) and isinstance(decorator.func, Name):
                return decorator.func.id
        return ''

    def _get_withitem_name(self, node):
        withitems = node.items
        if withitems:
            expr = withitems[0].context_expr
            if isinstance(expr, Name):
                return expr.id
        return ''

    def _get_function_prefix(self, node):
        prefix, underline, _name = node.name.partition('_')
        if underline == '_':
            return prefix
        return ''

    def _call(self, node, name, args, kwds=None):
        self._necessary_aliases[name] = name
        if kwds is None:
            kwds = []
        kwds.append(keyword('lineno', Constant(node.lineno)))
        return fix_location(Call(Name(f'_{name}_', Load()), args, kwds), node)

    def _do(self, node, name, args, kwds=None):
        return copy_location(Expr(self._call(node, name, args, kwds)), node)

    def _localize_in_classs(self, node):
        nodes = [fix_location(ImportFrom('wlm.core', [alias('FaCode', None)], 0), node)]
        for name in ('SYMDESC', 'UNITDESC'):
            new_node = Assign([Name(f'_{name}_', Store())], Attribute(Name('FaCode', Load()), f'do_{name}', Load()))
            nodes.append(fix_location(new_node, node))
        return nodes

    def _localize_in_method(self, node):
        nodes = [fix_location(Assign([Name('_inline_', Store())], Constant(True)), node)]
        names = sorted(self._necessary_aliases.keys())
        for name in names:
            new_node = Assign([Name(f'_{name}_', Store())], Attribute(Name('code', Load()), f'do_{name}', Load()))
            nodes.append(fix_location(new_node, node))
        return nodes

    # -----------------------------------------------------

    def visit_Module(self, node):
        self.faunit_count = 0
        self.faunits = set()
        self.withcode_total = 0
        self.withcode_count = 0
        return self.generic_visit(node)

    # def push_withcode_count(self):
    #     self.withcode_stack.append(self.withcode_count)
    #     self.withcode_count = 0

    # def pop_withcode_count(self):
    #     self.withcode_count += self.withcode_stack.pop()

    def _is_faunit(self, node):
        # bases를 추적에서 FaUnit인지 확인한다.
        # 선언만으로 추적하는 것은 제한적일 수 밖에 없다.
        # 일단 보류
        pass

    def visit_ClassDef(self, node):
        if self._get_decorator_name(node) == 'faunit':
            self.faunit_count += 1
            self._frame_begin()
            try:
                # self._gather_methods(node)
                with self.mode('faunit'):
                    node = self.generic_visit(node)
                node.decorator_list.pop(0)  # faunit를 제거한다.
                body = node.body
                body[:0] = self._localize_in_classs(node)
                # body.extend(self._declare_steps(body[-1]))
            finally:
                self._frame_end()
        return self.generic_visit(node)

    def visit_faunit_Assign(self, node):
        """
        a = let('bool', 'm') -> a = _SYMDESC_('bool', 'm')
        """
        if isinstance(node.value, Call):
            call = node.value
            if isinstance(call.func, Name) and call.func.id == 'let':
                nodes = []
                for target in node.targets:
                    value = self._call(call, 'SYMDESC', call.args, call.keywords)
                    nodes.append(fix_location(Assign([target], value), target))
                return nodes
        raise AbandonVisit()

    def visit_faunit_AnnAssign(self, node):
        """
        `annotation`이 `object`일 때:

        a: object = Cylinder(...) -> a = _UNITDESC_(Cylinder, ...)

        기타일 때:

        a: bool = 'm' -> a = _SYMDESC_('bool', 'm')
        a: bool[10] = 'm' -> a = _SYMDESC_('bool', 'm', 10)
        """
        annotation = node.annotation
        if isinstance(annotation, Subscript):
            count = annotation.slice
            annotation = annotation.value
        else:
            count = None
        assert isinstance(annotation, Name)
        if annotation.id == 'object':
            call = node.value
            if call is None:
                raise ValueError(f'값이 있어야 합니다.')
            assert isinstance(call, Call)
            value = self._call(call, 'UNITDESC', [call.func] + call.args, call.keywords)
        else:
            type_ = copy_location(Constant(annotation.id), annotation)
            expr = node.value
            if expr is None:
                expr = copy_location(Constant(None), annotation)
            if count is None:
                args = [type_, expr]
            else:
                args = [type_, expr, count]
            value = self._call(expr, 'SYMDESC', args)
        return fix_location(Assign([node.target], value), node)

    # -----------------------------------------------------

    """
    로직은 *로직상태*일 때만 로직으로서의 기능을 한다. 아니면 그냥 파이썬 코드다.
    *로직상태*는 이름이 `emit_`나 `step_`로 시작하는 메소드에서
    `with code:`하면 시작하고 블록을 벗어나면 끝난다.

        def emit_test(self, code):
            with code:
                ....

    *로직상태*에서는

    * 지역변수가 아닌 변수는 소유관계를 참조해서 검색한다.
    * 문자열은 '$'로 시작해야 한다.
    * 디바이스는 '%'으로 시작해야 한다.
    * 함수 호출은 `emit_`나 `step_`가 덧붙은 메소드를 찾아 호출한다.
    
    TODO:
        '$'나 '%'가 붙지 않은 문자열을 식별자로 인식하도록 할 것.
        현재는 디바이스이면 디바이스로 처리하고, 아니면 에러 처리한다.
    """

    def _is_inline_deco(self, node):
        return self._get_decorator_name(node) in ('withcode', 'wlinline')

    _emit_prefix = {'emit', 'step', 'state', 'command'}
    _step_name_re = re.compile(r'^step\d+')

    def _has_code_block(self, _node: AST) -> bool:
        for node in ast_walk(_node):
            match node:
                case With():
                    withitems = node.items
                    if withitems and len(withitems) == 1:
                        expr = withitems[0].context_expr
                        if isinstance(expr, Name) and expr.id == "code":
                            return True
                case FunctionDef():
                    if self._get_decorator_name(node) in {"wlinline", "logic", "inline"}:
                        return True
        return False

    def _is_inline_method(self, node):
        if node.name == "EMIT" or self._get_function_prefix(node) in self._emit_prefix or self._step_name_re.match(node.name):
            args = node.args.args
            # 첫 2개의 매개변수가 self와 code인지 검사한다.
            if len(args) >= 2 and args[0].arg == 'self' and args[1].arg == 'code':
                return True
        return self._has_code_block(node)

    def _switch_to_withcode(self, node):
        # 전체 블록을 with code로 감싼다.
        with_code = fix_location(With([withitem(Name('code', Load()), None)], []), node)
        with_code.body = node.body
        node.body = [with_code]
        return node

    def visit_FunctionDef(self, node):
        """인라인 함수인지 판단해서 로직 코드를 변환한다.
        기본적으로는 이름의 시작이 `emit_` 등이면 인라인 함수다.
        아니면 명확하게 데코레이션을 붙여야 한다.
        """
        # 함수 이름이 `emit_` 등으로 시작하면 인라인 함수로 본다.
        is_inline = self._is_inline_method(node)
        deco_name = self._get_decorator_name(node)
        if deco_name in ('withcode', 'wlinline', 'logic'):
            is_inline = True
            # 표식일 뿐이므로 변환 후에는 필요없다. 제거한다.
            del node.decorator_list[0]
            if deco_name == 'logic':
                # 이전 스타일인 @logic은 몸통을 with code로 감싸야 한다.
                self._switch_to_withcode(node)
        if is_inline:
            self._locals = []  # 전체 로칼 이름공간을 초기화시킨다
            self._necessary_aliases = {}
            self.withcode_count = 0  # 함수 블록내 'with code'의 수량을 파악하기 위해
            with self.mode('emit'):
                node = self.visit_emit_FunctionDef(node)
            if self.withcode_count:
                body_first = node.body[0]
                source = self._do(body_first, 'SOURCE', [Name('__file__', Load()), Constant(node.name)])
                srcend = self._do(body_first, 'SRCEND', [])
                try_ = fix_location(Try(node.body, [], [], [srcend]), body_first)
                node.body = [*self._localize_in_method(node), source, try_]
                self.withcode_total += self.withcode_count
        return node

    def visit_faunit_FunctionDef(self, node):
        if self._is_inline_method(node):
            self._locals = []  # 전체 로칼 이름공간을 초기화시킨다
            self._necessary_aliases = {}
            with self.mode('emit'):
                node = self.visit_emit_FunctionDef(node)
            node.body[:0] = self._localize_in_method(node)
        return node

    # 지연변수인지 판단할 수 있도록
    # 함수정의와 할당문을 처리할 때 각각 인수와 목표를 지역변수로 추가한다.

    # def _step_local(self, target_name, step_name):
    #     target = [
    #         Name(target_name, Store()),
    #         Attribute(Name('self', Load()), f'_{target_name}_', Store())]
    #     if step_name is not None:
    #         value = Attribute(Name('self', Load()), step_name, Load())
    #     else:
    #         value = Constant(None)
    #     return Assign(target, value)

    def _step_local(self, target_name, step_name):
        target = Name(target_name, Store())
        value = Call(Attribute(Name('self', Load()), f'emit_step_{target_name}', Load()), [Name('code', Load()), Constant(step_name)], [])
        return Assign([target], value)

    def _add_step_locals(self, node):
        thisstep_name = node.name[5:]
        nodes = [
            self._step_local('thisstep', thisstep_name),
            self._step_local('nextstep', thisstep_name)]
        # nextstep_name = self._next_step(thisstep_name)
        # nodes.append(self._step_local('nextstep', thisstep_name))
        node.body[:0] = [fix_location(new_node, node) for new_node in nodes]

    def visit_emit_FunctionDef(self, node):
        # 이전 스타일 @inline의 경우 몸체를 with code로 감싼다.
        if self._get_decorator_name(node) == 'inline':
            del node.decorator_list[0]
            self._switch_to_withcode(node)
        self.add_local(node.name, node)
        # 새로운 지역변수 이름공간을 시작한다.
        with self.locals():
            # 인수를 지역변수로 추가한다.
            node_args = node.args
            for name in ('args', 'vararg', 'kwonlyargs', 'kwarg'):
                args = getattr(node_args, name)
                if isinstance(args, list):
                    for arg in args:
                        self.add_local(arg.arg, arg)
                elif args:
                    self.add_local(args.arg, args)
            if len(self._locals) == 1 and node.name[:5] == 'step_':
                # step_으로 시작하는 가장 바깥 함수이면
                # thisstep 등 스텝처리에 필요한 변수를 추가한다.
                self._add_step_locals(node)
            return self.generic_visit(node)

    def visit_emit_Name(self, node):
        if isinstance(node.ctx, Store):
            self.add_local(node.id, node)
        return self.generic_visit(node)

    # def visit_emit_Assign(self, node):
    #     for target in node.targets:
    #         if isinstance(target, Name):
    #             # 할당문의 목표를 지역변수로 추가한다.
    #             self.add_local(target.id, target)
    #     return self.generic_visit(node)

    # def visit_emit_For(self, node):
    #     target = node.target
    #     if isinstance(target, Name):
    #         self.add_local(target.id, target)
    #     return self.generic_visit(node)

    def visit_emit_With(self, node):
        # 로직상태인지 검사한다.
        if self._get_withitem_name(node) == 'code':
            self.withcode_count += 1
            with self.mode('inline'):
                body = self._list(node.body)
            # return fix_location(If(Constant(True), body, []), node)
            return fix_location(If(Name('_inline_', Load()), body, []), node)
        raise AbandonVisit()

    # 인라인 로직상태 관련 메소드들

    def _lookup_name(self, node, name, obj=None):
        if obj is None:
            obj = Name('self', Load())
        return self._call(node, 'LOOKUP', [obj, Constant(name)])

    def visit_inline_Name(self, node):
        if self.is_local(node.id):
            return node
        return self._lookup_name(node, node.id)

    def visit_inline_Attribute(self, node):
        return self._lookup_name(node, node.attr, self.visit(node.value))

    # def visit_inline_Subscript(self, node):
    #     return self._call(node, 'ILOOKUP', [self.visit(node.value), self.visit(node.slice)])

    def visit_inline_Str(self, node):
        return self._call(node, 'STRING', [Name('self', Load()), node])

    def visit_inline_Constant(self, node):  # 3.8
        if isinstance(node.value, str):
            return self._call(node, 'STRING', [Name('self', Load()), node])
        return node

    def visit_inline_JoinedStr(self, node):
        # with self.upto(1):  # inline 탈출
        #     self.generic_visit(node)
        return self._call(node, 'STRING', [Name('self', Load()), node])

    def visit_inline_List(self, node):
        elts = node.elts
        # ex) ['@', d0]
        if len(elts) == 2 and isinstance(elts[0], Constant) and isinstance(elts[0].value, str) and elts[0].value == '@':
            return self._call(node, 'AT', [self.visit(elts[1])])
        raise AbandonVisit()

    def visit_inline_Call(self, node):
        if isinstance(node.func, Name):
            function_name = node.func.id
            # ex) lc('m1' and 'm2')
            if function_name == 'lc':
                assert len(node.args) == 1
                with self.mode('rung_test'):
                    return self.visit(node.args[0])
            # ex) if_('m1' and 'm2')
            if function_name == "if_":
                argc = len(node.args)
                if argc == 0:
                    return self._call(node, "AND", [])
                elif argc == 1:
                    with self.mode('rung_test'):
                        return self.visit(node.args[0])
                else:
                    raise ValueError(f"조건식이 하나만 있거나 없어야 합니다: {node.args}")
            # ex) AT(d0)
            if function_name == 'AT':
                assert len(node.args) == 1
                return self._call(node, 'AT', [self.visit(node.args[0])])

        # emit_나 step_으로 시작하는 함수를 호출한다.
        with self.mode('inline_method'):
            func = self.visit(node.func)
        args = self._list(node.args)
        keywords = self._list(node.keywords)
        return self._call(node, 'CALL', [func] + args, keywords)

    def visit_inline_method_Name(self, node):
        if self.is_local(node.id):
            return node
        return self._call(node, 'FLOOKUP', [Name('self', Load()), Constant(node.id)])

    def visit_inline_method_Attribute(self, node):
        with self.upto(1):
            # 속성만 FLOOKUP이 되도록
            # value 처리는 모드(inline_method) 하나를 빼고 한다.
            value = self.visit(node.value)
        return self._call(node, 'FLOOKUP', [value, Constant(node.attr)])

    def visit_inline_Expr(self, node):
        value = node.value
        # 변수만 주어진 경우 라벨로 처리한다.
        if isinstance(value, Name):
            if value.id == 'breakpoint':
                node.value = copy_location(Call(value, [], []), node)
                return node
            else:
                label = self.visit(value)
                return self._do(node, 'LABEL', [label])
        # 문자열만 주어진 경우 주석으로 처리한다.
        if (isinstance(value, Constant) and isinstance(value.value, str)) or isinstance(value, JoinedStr):
            return self._do(node, 'COMMENT', [value])
        # if isinstance(value, Constant):  # 3.8
        #     if isinstance(value.value, str):
        #         return self._do(node, 'COMMENT', [value])
        # 튜플만 주어진 경우 명령으로 처리한다.
        if isinstance(value, Tuple):
            return self.visit_inline_command(value)
        return self.generic_visit(node)

    def visit_inline_command(self, node):
        with self.mode('command_mnemonic'):
            mnemonic = self.visit(node.elts[0])
        operands = self._list(node.elts[1:])
        return self._do(node, 'COMMAND', [mnemonic, *operands])

    def visit_command_mnemonic_Name(self, node):
        if self.is_local(node.id):
            return node
        return copy_location(Constant(node.id), node)

    def visit_command_mnemonic_Str(self, node):
        return node

    def visit_command_mnemonic_Constant(self, node):  # 3.8
        return node

    def visit_inline_Assign(self, node):
        for target in node.targets:
            if isinstance(target, Name):
                self.add_local(target.id, target)
        return self.generic_visit(node)

    def visit_inline_Raise(self, node):
        return self._do(node, 'ALARM', [Name('self', Load()), self.visit(node.exc), node.cause])

    def _to_rung_test(self, test):
        with self.mode('rung_test'):
            condition = self.visit(test)
        test = self._call(condition, 'RUNG', [condition])
        true = copy_location(Constant(True), condition)
        return copy_location(BoolOp(Or(), [test, true]), condition)

    def _endrung(self, node):
        lastnode = search_lastnode(node)
        endnode = self._do(lastnode, 'END', [])
        return endnode

    def _else(self, node, test):
        test = fix_location(test, node.orelse[0])
        test = self._to_rung_test(test)
        body = [*self._list(node.orelse), self._endrung(node.orelse[-1])]
        elsenode = copy_location(If(test, body, []), test)
        node.orelse = []
        return elsenode

    def visit_inline_If(self, node):
        node.test = self._to_rung_test(node.test)
        body = self._list(node.body)
        endrung = self._endrung(node)
        else_to_inv = True
        if node.orelse:
            if else_to_inv:
                # if i():
                test = Call(Name('i', Load()), [], [])
                body.append(self._else(node, test))
            else:
                out = self._do(endrung, 'COMMAND', [Constant('OUT'), self._lookup_name(endrung, 'is_true')])
                body.append(out)
        body.append(endrung)
        node.body = body
        if not node.orelse:
            return node
        # else
        # if not is_true:
        test = UnaryOp(Not(), Name('is_true', Load()))
        # test = fix_location(UnaryOp(Not(), Name('is_true', Load())), node.orelse[0])
        # test = self._to_rung_test(test)
        # body = [*self._list(node.orelse), self._endrung(node.orelse[-1])]
        # elsenode = copy_location(If(test, body, []), test)
        # node.orelse = []
        elsenode = self._else(node, test)
        return [node, elsenode]

    def visit_rung_test_BoolOp(self, node):
        op = 'AND' if isinstance(node.op, And) else 'OR'
        return self._call(node, op, self._list(node.values))

    def visit_rung_test_UnaryOp(self, node):
        if isinstance(node.op, Not):
            return self._call(node, 'NOT', [self.visit(node.operand)])
        raise AbandonVisit()

    _cmpop_table_ = {'Eq': '=', 'NotEq': '<>', 'Lt': '<', 'Gt': '>', 'LtE': '<=', 'GtE': '>='}

    def visit_rung_test_Compare(self, node):
        # ex) if d0 == d1:
        compares = []
        left = self.visit(node.left)
        for op, right in zip(node.ops, self._list(node.comparators)):
            type_op = ''
            cmp_op = self._cmpop_table_[op.__class__.__name__]
            op = Constant(f'{type_op}{cmp_op}')
            compares.append(self._call(left, 'COMPARE', [op, left, right]))
            left = right
        if len(compares) == 1:
            return compares[0]
        return self._call(node, 'AND', compares)

    def visit_rung_test_List(self, node):
        elts = node.elts
        # ex) if ['=', d0, d1]:
        if len(elts) == 3:
            with self.mode('test_op'):
                op = self.visit(elts[0])
            left = self.visit(elts[1])
            right = self.visit(elts[2])
            return self._call(node, 'COMPARE', [op, left, right])
        raise AbandonVisit()

    def visit_rung_test_Call(self, node):
        if isinstance(node.func, Name):
            op = node.func.id.upper()
            if len(node.args) == 0:
                # ex) if p():
                if op == 'P':
                    return self._call(node, 'PCONTACT', [Constant('MEP')])
                if op == 'F':
                    return self._call(node, 'PCONTACT', [Constant('MEF')])
                if op == 'I':
                    return self._call(node, 'PCONTACT', [Constant('INV')])
            if len(node.args) == 1:
                arg = node.args[0]
                if isinstance(arg, Compare) and op in ('D', 'S'):
                    # ex) if d(d0 == d2):
                    compare = self.visit(arg)
                    op_node = compare.args[0]
                    if op == 'S':
                        op = '$'
                    op_node.value = f'{op}{op_node.value}'
                    return compare
                else:
                    # ex) if p(m0):
                    arg = self.visit(arg)
                    if op in ('P', 'F'):
                        return self._call(node, 'CONTACT', [Constant(op), arg])
                    if op == 'PV':
                        return self._call(node, 'PCONTACT', [Constant('EGP'), arg])
                    if op == 'FV':
                        return self._call(node, 'PCONTACT', [Constant('EGF'), arg])
            if op == 'CMP' and len(node.args) == 3:
                # ex) cmp('=', d0, d1)
                args = node.args
                with self.mode('test_op'):
                    op = self.visit(args[0])
                left = self.visit(args[1])
                right = self.visit(args[2])
                return self._call(node, 'COMPARE', [op, left, right])
        raise AbandonVisit()

    def visit_test_op_Str(self, node):
        return node

    def visit_test_op_Constant(self, node):  # 3.8
        return node

    def compile(self, src, path):
        node = self.visit(ast_parse(src, path))
        return node


_code_cache = {}

class LogicCompiler(LogicPreprocess):
    def __init__(self):
        super().__init__()

    def compile_string(self, src, lineno=1, funcname='<module>', filename='<string>'):
        if src in _code_cache:
            return _code_cache[src]
        with self.mode('inline'):
            node = self.visit(ast_parse(src))
        code = compile(node, filename, 'exec')
        _code_cache[src] = code
        return code
