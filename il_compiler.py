import io
import logging
import re
from pathlib import Path
from dataclasses import dataclass

from .core import CODE, CODEs
from .symmngr import TYPE, LazyExpr
from .basics import make_traceback
from .logicast import *


log = logging.getLogger(__name__)


MPS = LyCommand('MPS', [])
MRD = LyCommand('MRD', [])
MPP = LyCommand('MPP', [])


def _is_else_test(test):
    # 조건이 not is_true인지 확인한다.
    assert isinstance(test, LyAnd)
    if len(test.values) == 1:
        test = test.values[0]
        if isinstance(test, LyContact) and test.op == "I":
            if isinstance(test.value, LyRef) and test.value.qualname == "is_true":
                return True
        return False
    return False


class ILCompiler_Base(ModeNodeTransformer):
    def compile(self, node):
        if not isinstance(node, LyBlock):
            if isinstance(node, CODE):
                node = node.data[0]
            node = LyBlock(node)
        return self.visit(node)


class ILCompiler_AndOr(ILCompiler_Base):
    def visit_LyAnd(self, node):
        """AND 안의 AND를 없앤다.
            (AND A B (AND C D)) -> (AND A B C D)
        None이거나 비어 있는 회로를 제외시킨다.
            (AND A B None D) -> (AND A B D)
            (AND A B (OR ) D) -> (AND A B D)
        """
        node = self.generic_visit(node)
        values = []
        for value in node.values:
            if value is None:
                continue
            if isinstance(value, LyAnd):
                values.extend(value.values)
            elif isinstance(value, LyOr) and not value.values:
                # 비어 있는 Or 회로를 제거한다.
                continue
            else:
                values.append(value)
        node.values = values
        return node

    def visit_LyOr(self, node):
        """OR 안의 OR을 없앤다."""
        node = self.generic_visit(node)
        values = []
        for value in node.values:
            if value is None:
                continue
            if isinstance(value, LyOr):
                values.extend(value.values)
            elif isinstance(value, LyAnd) and not value.values:
                # 비어 있는 And 회로를 제거한다.
                continue
            else:
                values.append(value)
        node.values = values
        return node

    def visit_LyContact(self, node):
        if node.value is None:
            return None
        return node

    def visit_LyPulseContact(self, node):
        if node.value is None:
            return None
        return node

    def visit_LyNot(self, node):
        if node.operand is None:
            return None
        return node


class ILCompiler_Not(ILCompiler_Base):
    _cmpop_re_ = re.compile(r'(.*?)(<>|<=|>=|<|>|=)')
    _cmpop_not_ = {'=': '<>', '<>': '=', '<': '>=', '>': '<=', '<=': '>', '>=': '<'}

    def visit_LyNot(self, node):
        """Not이 없어지도록 논리를 뒤집는다.
        Not의 대상이 None이면 None을 반환해 제거한다.
        """
        if node.operand is None:
            return None

        def _not(operand):
            if isinstance(operand, LyNot):
                # not에 not은 하나마나
                operand_operand = operand.operand 
                if isinstance(operand_operand, TYPE):
                    # LyNot을 제거하면 TYPE만 남는 경우, LyContact로 감싼다.
                    operand_operand = copy_location(LyContact("", operand_operand), operand)
                return operand_operand
            elif isinstance(operand, (LyAnd, LyOr)):
                # 논리식이면 내부를 모두 not시키고, 자신은 반대로 된다.
                # 논리식을 반대로 한다.
                op = LyOr if isinstance(operand, LyAnd) else LyAnd
                # 모든 값에 not을 적용시킨다.
                values = [_not(value) for value in operand.values]
                return copy_location(op(values), operand)
            elif isinstance(operand, LyContact):
                # 끝이 I이면 제거하고, 아니면 붙인다.
                op = operand.op.upper()
                if op[-1:] == 'I':
                    op = op[:-1]
                else:
                    op = op + 'I'
                return copy_location(LyContact(op, operand.value), operand)
            elif isinstance(operand, LyCompare):
                m = self._cmpop_re_.match(operand.op)
                assert m != None
                op = m.group(1) + self._cmpop_not_[m.group(2)]
                return copy_location(LyCompare(op, operand.left, operand.right), operand)
            elif isinstance(operand, LyPulse):
                raise Exception("INV, MEP, MEF는 NOT시킬 수 없습니다")
            elif isinstance(operand, LyPulseContact):
                raise Exception("EGP, EGF는 NOT시킬 수 없습니다")
            else:
                if isinstance(operand, LazyExpr):
                    operand = LyContact('', operand)
                elif isinstance(operand, TYPE._device_class_):
                    breakpoint()
                    operand = LyContact('', operand)
                elif isinstance(operand, str):
                    breakpoint()
                    operand = LyContact('', operand)
                if not isinstance(operand, AST):
                    breakpoint()
                    raise TypeError()
                return copy_location(LyContact('I', operand), operand)
        return self.visit(_not(node.operand))

    def visit_LyRung(self, node):
        self.generic_visit(node)

        # test가 논리식이 아니면 AND로 처리한다.
        test = node.test
        if not isinstance(test, (LyAnd, LyOr)):
            test = copy_location(LyAnd([test]), test)
        if not test.values:
            # 조건이 없으면 제외시킨다.
            return LyRungY()
        node.test = test

        # 조건이 없는 if 블록을 제거할 때
        # 연결된 else 블록이 있으면 else 렁의 조건까지를 제거해서
        # 결과적으로 else 블록으로 대체되어야 한다.
        body = []
        ibody = iter(node.body)
        for stmt in ibody:
            if isinstance(stmt, LyRungY):
                try:
                    stmt = next(ibody)
                except StopIteration:
                    break
                if isinstance(stmt, LyRung) and _is_else_test(stmt.test):
                    body.extend(stmt.body)
                    continue
            body.append(stmt)
        node.body = body

        # 주석을 제외한 다른 명령이 없는 빈 블록인지 확인한다.
        cmd_count = 0
        for stmt in node.body:
            if not isinstance(stmt, (LyComment, LyEmitBegin, LyEmitEnd)):
                cmd_count += 1

        if cmd_count == 0:
            # 주석이 아닌 다른 명령이 없으면 더미 명령을 추가한다.
            # 단 else 렁이면 제거한다.
            if _is_else_test(node.test):
                return None
            elif node._out_dummy_:
                # temp = LySymbolValue('', TYPE._device_class_('M0'))
                # pass_ = LyCommand('OUT', [temp])
                pass_ = LyCommand('OUT', [LyRef(None, "dummy")])
                node.body.append(pass_)
            else:
                return None

        return node

    def visit_LyEmitBegin(self, node):
        self.emit_begin(node.filename, node.funcname, node.lineno)
        return node

    def visit_LyEmitEnd(self, node):
        self.emit_end()
        return node


class ILCompiler_Stack(ILCompiler_Base):
    def visit_LyRung(self, node):
        test = self.visit(node.test)
        assert isinstance(test, (LyAnd, LyOr))

        # 렁 안의 렁에 바깥 조건을 저장/복구하는 명령(MPS, MRD, MPP)을 더한다.
        body = []
        mstack = []
        def _insert_mcmd():
            nonlocal body, mstack
            # 넣을 위치가 밀리지 않도록 역순으로 한다.
            mcmds = (MPP, *((MRD,)*(len(mstack) - 2)), MPS)
            for i, mcmd in zip(reversed(mstack), mcmds):
                body.insert(i, mcmd)
            mstack = []
        for stmt in node.body:
            stmt = self.visit(stmt)
            if isinstance(stmt, LyRungX):
                # MPS, MRD를 넣어야 할 자리를 기억한다.
                mstack.append(len(body))
                # 블록의 조건에 LyLinkMark을 추가해서
                # 다른 블록에 포함됨을 표시한다.
                # IL로 바꿀 때 'LD' 부분이 빠지도록 유도한다.
                if isinstance(stmt.test, LyAnd):
                    stmt.test.values.insert(0, LyLinkMark())
                else:
                    stmt.test = LyAnd([LyLinkMark(), stmt.test])
            elif isinstance(stmt, (LyEmitBegin, LyEmitEnd)):
                continue
            elif isinstance(stmt, LyComment):
                pass
            elif mstack:
                mstack.append(len(body))  # MPP
                _insert_mcmd()
            body.append(stmt)
        if len(mstack) > 1:
            _insert_mcmd()

        return LyRungX(test, body)


class ILCompiler(ILCompiler_Base):
    def __init__(self):
        self.compilers = [
            ILCompiler_AndOr(),  # And, Or 명령을 정리한다.
            ILCompiler_Not(),  # Not 명령을 제거한다.
            ILCompiler_Stack(),  # MPS, MRD, MPP 명령을 넣는다.
        ]

    def compile(self, code):
        node = LyBlock(code.data[0])
        for compiler in self.compilers:
            node = compiler.visit(node)
        return node


def output_code_to_ly(code):
    codes = CODEs(LyBlock(code.data[0]))
    output = io.StringIO()
    options = dict(
        output_source_location = False,
    )
    lg = LyGenerator(output=output, options=options)
    for name, target in codes.items():
        lg.visit(target)
    return output.getvalue()
