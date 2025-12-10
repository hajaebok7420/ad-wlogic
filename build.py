import os
import re
import csv
from io import StringIO
from pathlib import Path
from itertools import chain, repeat
from concurrent.futures import ThreadPoolExecutor
from argparse import ArgumentParser
from tqdm import tqdm
from natsort import natsorted
from ast import fix_missing_locations
from .core import FaUnit, FaCode, FaCodes, PROJECT
#from .symbol import FaSymbol, FaUnitFactory
from .alarm import AlarmDB
from .logicast import *  # pylint: disable=unused-wildcard-import
from .error import make_traceback
from .device import DEVICE
from .comment import abbreviate_and_align_comment, ShortNameDB
from .utils import runtime_display
from .stdlib import StdLib_MainSystem
from .symbol import FaUnitFactory
from . import proface


class LyGenerator(ModeNodeGenerator):
    def default_visit(self, node):
        self.output.write(f'{node!r}')

    def visit_FaCode(self, node):
        for node in node.data[0]:
            self.visit(node)

    def visit_LySymbol(self, node):
        self.output.write(f'{node.value!r}')

    def visit_LySymbolValue(self, node):
        if node.expr:
            self.output.write(f'(%{node.value} {node.expr})')
        else:
            self.output.write(f'(%{node.value})')

    def visit_LyStr(self, node):
        self.output.write(f'{node.s!r}')

    def visit_LyTarget(self, node):
        self.newline()
        self.output.write(f'(TARGET {node.name!r}')
        with self.indent():
            self._list(node.body)
            self.output.write(' )')

    def visit_LyRung(self, node):
        self.newline()
        self.output.write('(RUNG')
        with self.indent():
            self.newline()
            self.generic_visit(node)
            self.output.write(' )')

    def visit_LyAnd(self, node):
        self.output.write('(AND')
        with self.indent():
            for value in node.values:
                self.newline()
                self.visit(value)
            self.output.write(' )')

    def visit_LyOr(self, node):
        self.output.write('(OR')
        with self.indent():
            for value in node.values:
                self.newline()
                self.visit(value)
            self.output.write(' )')

    def visit_LyNot(self, node):
        self.output.write('(NOT ')
        self.visit(node.operand)
        self.output.write(' )')

    def visit_LyCompare(self, node):
        self.output.write(f'({node.op} ')
        self.visit(node.left)
        self.output.write(' ')
        self.visit(node.right)
        self.output.write(')')

    def visit_LyContact(self, node):
        self.output.write(f'({node.op} ')
        self.visit(node.value)
        self.output.write(')')

    def visit_LyPulseContact(self, node):
        self.output.write(f'({node.op}')
        if node.value is not None:
            self.output.write(' ')
            self.visit(node.value)
        self.output.write(')')

    def visit_LyCommand(self, node):
        self.newline()
        self.output.write(f'(COMMAND {node.mnemonic!r}')
        for operand in node.operands:
            self.output.write(' ')
            self.visit(operand)
        self.output.write(' )')

    def visit_LyLabel(self, node):
        self.newline()
        self.output.write(f'(LABEL ')
        self.visit(node.id)
        self.output.write(' )')

    def visit_LyComment(self, node):
        self.newline()
        text = node.text
        if text[:1] != ';':
            text = ';*' + text
        self.output.write(f'(COMMENT {text} )')

    def visit_LyPass(self, node):
        self.newline()
        self.output.write('(PASS)')

    def visit_LyAt(self, node):
        self.output.write(f'(AT ')
        self.visit(node.value)
        self.output.write(f')')

    def visit_LyEmitBegin(self, node):
        emitinfo = self.emit_begin(node.filename, node.funcname, node.lineno)
        self.newline()
        self.output.write(f'(SOURCE {emitinfo.filename} {emitinfo.funcname} {emitinfo.lineno} )')

    def visit_LyEmitEnd(self, node):
        emitinfo = self.emit_end()
        self.newline()
        self.output.write(f'(SRCEND {emitinfo.filename} {emitinfo.funcname} {emitinfo.lineno} )')

    def visit_LyInclude(self, node):
        self.output.write(f'(INCLUDE {node.target} )')


class OuterConditionNote:
    pass


MPS = LyCommand('MPS', [])
MRD = LyCommand('MRD', [])
MPP = LyCommand('MPP', [])


class ILCompiler(ModeNodeTransformer):
    _cmpop_re_ = re.compile(r'(.*?)(<>|<=|>=|<|>|=)')
    _cmpop_not_ = {'=': '<>', '<>': '=', '<': '>=', '>': '<=', '<=': '>', '>=': '<'}

    def visit_LyNot(self, node):
        """Not이 없어지도록 논리를 뒤집는다."""
        def _not(operand):
            if isinstance(operand, LyNot):
                # not에 not은 하나마나
                return operand.operand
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
            elif isinstance(operand, LyPulseContact):
                raise Exception('반전(INV)이나 결과펄스(MEP, MEF, EGP, EGF)는 NOT시킬 수 없습니다')
            else:
                return copy_location(LyContact('I', operand), operand)
        return self.visit(_not(node.operand))

    def visit_LyAnd(self, node):
        """AND 안의 AND를 없앤다.

            (AND A B (AND C D)) -> (AND A B C D)
        """
        node = self.generic_visit(node)
        values = []
        for value in node.values:
            if isinstance(value, LyAnd):
                values.extend(value.values)
            else:
                values.append(value)
        node.values = values
        return node

    def visit_LyOr(self, node):
        """OR 안의 OR을 없앤다."""
        node = self.generic_visit(node)
        values = []
        for value in node.values:
            if isinstance(value, LyOr):
                values.extend(value.values)
            else:
                values.append(value)
        node.values = values
        return node

    def visit_LyRung(self, node):
        # test가 논리식이 아니면 AND로 처리한다.
        test = self.visit(node.test)
        if not isinstance(test, (LyAnd, LyOr)):
            test = copy_location(LyAnd([test]), test)
        # 렁 안의 렁에 바깥 조건을 저장/복구하는 명령(MPS, MRD, MPP)을 더한다.
        body = []
        cmt_count = 0  # 주석의 수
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
                # 블록의 조건에 OuterConditionNote을 추가해서
                # 다른 블록에 포함됨을 표시한다.
                # IL로 바꿀 때 'LD' 부분이 빠지도록 유도한다.
                if isinstance(stmt.test, LyAnd):
                    stmt.test.values.insert(0, OuterConditionNote())
                else:
                    stmt.test = LyAnd([OuterConditionNote(), stmt.test])
            elif isinstance(stmt, (LyComment, LyEmitBegin, LyEmitEnd)):
                cmt_count += 1
            elif mstack:
                mstack.append(len(body))  # MPP
                _insert_mcmd()
            body.append(stmt)
        if len(mstack) > 1:
            _insert_mcmd()
        if len(body) - cmt_count == 0:
            temp = LySymbolValue('', DEVICE('M0'))
            pass_ = LyCommand('OUT', [temp])
            body.append(pass_)
        return LyRungX(test, body)

    def visit_LyEmitBegin(self, node):
        self.emit_begin(node.filename, node.funcname, node.lineno)
        return node

    def visit_LyEmitEnd(self, node):
        self.emit_end()
        return node

    def compile(self, code):
        return self.visit(LyBlock(code.data[0]))


class NotToInvCompiler(ModeNodeTransformer):
    def visit_LyNot(self, node):
        self.generic_visit(node)
        if not isinstance(node.operand, (LyAnd, LyOr)):
            return node
        return LyAnd([node.operand, LyPulseContact('INV', None, lineno=node.operand.lineno)])


class OldILCompiler(ModeNodeTransformer):
    def visit_str(self, node):
        return node

    # def visit_BoolOp(self, node):
    #     self.generic_visit(node)
    #     cls = BoolAnd if isinstance(node.op, And) else BoolOr
    #     return copy_location(cls(node.values), node)

    _cmpop_re_ = re.compile(r'(.*?)(<>|<=|>=|<|>|=)')
    _cmpop_not_ = {'=': '<>', '<>': '=', '<': '>=', '>': '<=', '<=': '>', '>=': '<'}
    def visit_LyNot(self, node):
        # Not이 없어지도록 논리를 뒤집는다.
        # if log.is_debug:
        #     log.debug('다음의 Not을 제거한다.\n%s', util.astdump(node))
        # 복사본을 반환해야 한다.
        # 주어진 객체에 직접 Not을 하면
        # 그것이 또 다른 곳에서 참조되고 있을 수 있기 때문에
        # 그곳에서 논리가 반대가 되는 문제가 생긴다.
        def _not(operand):
            # not에 not은 하나마나
            # if isinstance(operand, UnaryOp) and isinstance(operand.op, Not):
            #     return operand.operand
            # not에 not은 하나마나
            if isinstance(operand, LyNot):
                return operand.operand
            # 논리식이면 내부를 모두 not시키고, 자신은 반대로 된다.
            elif isinstance(operand, (LyAnd, LyOr)):
                # if log.is_debug:
                #     log.debug('식을 반대로 한다.')
                # 논리식을 반대로 한다.
                op = LyOr if isinstance(operand, LyAnd) else LyAnd
                # 모든 값에 not을 적용시킨다.
                values = [_not(value) for value in operand.values]
                new_operand = op(values)
                # if log.is_debug:
                #     log.debug('뒤집은 결과\n%s', util.astdump(new_operand))
                return copy_location(new_operand, operand)
            elif isinstance(operand, LyContact):
                op = operand.op.lower()
                if op in 'pf':
                    #op = 'p' if op == 'f' else 'f'
                    raise ValueError('not으로 묶인 펄스는 아직 지원하지 못한다.')
                elif op in 'i':
                    op = '' if op == 'i' else 'i'
                new_operand = LyContact(op, operand.value)
                return copy_location(new_operand, operand)
            elif isinstance(operand, LyCompare):
                m = self._cmpop_re_.match(operand.op)
                assert m != None
                op = m.group(1) + self._cmpop_not_[m.group(2)]
                new_operand = LyCompare(op, operand.left, operand.right)
                return copy_location(new_operand, operand)
            else:
                if not isinstance(operand, LySymbolValue):
                    breakpoint()
                if isinstance(operand, str):
                    operand = fix_missing_locations(Str(operand))
                return copy_location(LyContact('i', operand), operand)
        remove_not = _not(node.operand)
        new_node = self.visit(remove_not)
        # if log.is_debug:
        #     log.debug('Not 제거 결과\n%s', dump(remove_not) if isinstance(remove_not, AST) else remove_not)
        return new_node

    def visit_LyRung(self, node):
        self.generic_visit(node)
        # test가 논리식이 아니면 And로 처리한다.
        if not isinstance(node.test, (LyAnd, LyOr)):
            node.test = LyAnd([node.test])
        # Block안의 Block은 앞 조건을 이어받기 때문에
        # 앞 조건을 저장, 복구하는 명령(MPS, MRD, MPP)들이 사이사이에 있어야 한다.
        # 연속된 Command를 조건이 없는 Block으로 묶는다.
        # 이것은 저장, 복구 시점을 파악하기 위한 것이므로 나중에 다시 푼다.
        body = []
        cmds = []
        def regroup(stmts):
            nonlocal body, cmds
            for stmt in stmts:
                if isinstance(stmt, LyCommand):
                    # 명령을 모은다.
                    cmds.append(stmt)
                elif isinstance(stmt, LyComment):
                    # 블록안에는 주석을 둘 수 없으므로 제외시킨다.
                    # TODO: 앞이나 뒤의 명령 주석으로 처리할 것
                    pass
                # elif isinstance(stmt, Logic):
                #     regroup(stmt.body)
                # elif isinstance(stmt, (list, tuple)):
                #     regroup(stmt)
                elif isinstance(stmt, LyRungX):
                    # 명령이 아닌 블록이므로
                    # 이제까지 모아진 명령을 조건없는 블록으로 묶는다.
                    if cmds:
                        body.append(LyRung(None, cmds))
                        cmds = []
                    # 블록의 조건에 OuterConditionNote을 추가해서
                    # 다른 블록에 포함됨을 표시한다.
                    # IL로 바꿀 때 'LD' 부분이 빠지도록 유도한다.
                    test = stmt.test
                    if isinstance(test, LyAnd):
                        if isinstance(test.values[0], OuterConditionNote):
                            raise RuntimeError('컴파일된 것을 다시 컴파일하고 있습니다')
                        test.values.insert(0, OuterConditionNote())
                    else:
                        stmt.test = LyAnd([OuterConditionNote(), test])
                    # 내용이 있는 블록만 포함시킨다.
                    if stmt.body:
                        body.append(stmt)
                elif isinstance(stmt, (LyEmitBegin, LyEmitEnd)):
                    pass
                    #cmds.append(stmt)
                else:
                    raise ValueError(f'로직에 사용할 수 없는 것입니다: {stmt!r}')
        regroup(node.body)
        if cmds:
            body.append(LyRung(None, cmds))

        # 조건없는 블록에 이어지는 블록을 하나로 합친다.
        # if m0:
        #     out, m0       <- ①
        #     if m1:        <- ②
        #         out, m1
        #     out, m2       <- ③
        #     if m3:        <- ④
        #         out, m3
        #     if m4:
        #         out, m4
        # ①과 ③은 자기 조건이 없기 때문에, ①과 ②, ③과 ④의 실행 조건이 같다.
        # 이런 것들을 찾아 ②는 ①, ④는 ③의 끝에 넣어서 하나로 만든다.
        stem_body = []
        no_condition_block = None
        for block in body:
            if not no_condition_block:
                if block.test == None:
                    no_condition_block = block
                stem_body.append(block)
            else:
                # 앞선 블록에 조건이 없으면 실행 조건에 변화가 없으므로
                # 앞 블록에 포함시켜서 stem_body에서는 보이지 않게 한다.
                no_condition_block.body.append(block)
                # 조건을 가진 블록이 포함되었으므로 더 이상 조건없는 블록이 아니다.
                no_condition_block = None

        # 블록이 비어 있는 경우 Noen을 돌려줘서 제거되게 한다.
        # 단 조건이라도 있다면 더미 명령을 넣어서라도 유지는 한다.
        mcount = len(stem_body)
        if mcount == 0:
            if node.test is None:
                return None
            body = stem_body = [LyRung(None, [LyCommand('OUT', ['M0'])])]
            raise Exception('여기에 들어오는 건가?')
            mcount = 1

        # 결합명령을 끼워넣은 새로운 블록을 만든다.

        new_body = []
        def new_body_block_append(block):
            if block.test is None:
                # 조건이 없는 것은 다시 풀어 놓는다.
                new_body.extend(block.body)
            else:
                new_body.append(block)

        # 조건이 없는 첫 블록과 결합명령과의 관계
        # if m0:
        #                   <- ①
        #     out, m0       <- ②
        #                   <- ③
        #     if m1:        <- ④
        #         out, m1
        # ②는 조건이 없기 때문에 앞선 작업으로 ④가 ②의 끝에 붙어 있다.
        # 이 상태로 결합명령 처리를 하면  MPS는 ①에 들어가게 된다.
        # 이게 쉽다.
        # 하지만 멜섹개발툴은 MPS를 ③에 넣는다.
        # MPS의 위치가 어디든 실행 결과는 차이가 없다.

        # 아래 코드는 MPS를 ③에 넣기 위해 첫 블록의 결합을 푼다.
        # if (mcount > 1 and _get_builder().use_insert_mps_after_command):
        #     first = stem_body[0]
        #     if first.test is not None and isinstance(first[-1], LyRung):
        #         stem_body[0] = first.pop()  # 합친 것을 꺼낸다.
        #         new_body_block_append(first)

            # stem_body = iter(stem_body)
            # if body[0].test is None:
            #     # 조건이 없는 블록이므로 풀어서 추가한다.
            #     new_body.extend(next(stem_body))
            #     mcount -= 1

        # # ①에 넣기
        # else:
        #     if stem_body[0].test is None:
        #         if mcount == 2:
        #             new_body.extend(stem_body[0])
        #             new_body.append(stem_body[1])
        #             #new_body_block_append(next(stem_body))
        #             mcount = 0
        #         elif mcount > 2:
        #             #
        #             stem_body[0].body.append(stem_body[1])
        #             mcount -= 1
        #     stem_body = iter(stem_body)

        # 결합명령을 끼워 넣는다.
        stem_body = iter(stem_body)
        if mcount == 1:
            # 남은게 하나 뿐이라면 그냥 추가하고 끝낸다.
            new_body_block_append(next(stem_body))
        elif mcount > 1:
            # 처음에 MPS, 끝에 MPP, 그 사이는 MRD를 넣는다.
            mcmds = chain((MPS,), repeat(MRD, mcount - 2), (MPP,))
            for mcmd, block in zip(mcmds, stem_body):
                new_body.append(mcmd)
                new_body_block_append(block)

        return LyRungX(node.test, new_body)

    def visit_LyEmitBegin(self, node):
        self.emit_begin(node.filename, node.funcname, node.lineno)
        return node

    def visit_LyEmitEnd(self, node):
        self.emit_end()
        return node

    def compile(self, code):
        node = LyBlock(code.data[0])
        node = NotToInvCompiler().visit(node)
        return self.visit(node)


class BaseGenerator(ModeNodeGenerator):
    def __init__(self, codes=None, **kwds):
        super().__init__(**kwds)
        self.codes = codes  # LyInclude가 target을 찾을 FaCodes 객체
        self.output_source = self.options.get('output_source_location', False)
        self.output_symbol = self.options.get('output_symbol_expression', False)
        self.output_include_comment = self.options.get('output_include_comment', False)

    def visit_LyInclude(self, node):
        target_name = f'{node.target}_item'
        if self.output_include_comment:
            self.visit(copy_location(LyComment(f'>>> INCLUDE {target_name}'), node))
        codes = self.codes
        if codes and isinstance(codes, FaCodes):
            self.visit(codes.get_target(target_name))
        if self.output_include_comment:
            self.visit(copy_location(LyComment(f'<<< INCLUDE {target_name}'), node))


class LogicILGenerator(BaseGenerator):
    def visit_int(self, node):
        self.output.write(f'K{str(node)}')

    def visit_str(self, node):
        if node[:1] == '%':
            self.output.write(node[1:].upper())
        elif node[:1] == '$':
            self.output.write(f'"{node[1:]}"')
        else:
            self.output.write(node)

    # def visit_LogicNum(self, node):
    #     self.visit(node.n)

    # def visit_LogicString(self, node):
    #     self.visit(node.s)

    def visit_LyEmitBegin(self, node):
        emitinfo = self.emit_begin(node.filename, node.funcname, node.lineno)
        if self.output_source:
            self.newline()
            self.output.write(f';*<-- {emitinfo.short()} ---')

    def visit_LyEmitEnd(self, node):
        emitinfo = self.emit_end()
        if self.output_source:
            self.newline()
            self.output.write(f';*--- {emitinfo.short()} -->')

    def _boolean(self, node, op):
        values = node.values
        # 처음은 'LD', 나머지는 'AND' 혹은 'OR'다.
        ops = chain(('LD',), repeat(op, len(values) - 1))
        op_values = zip(ops, values)
        has_outer_condition = isinstance(values[0], OuterConditionNote)
        if has_outer_condition:
            # 외부 조건이 있다면 더미로 채워진 처음을 뺀다.
            next(op_values)
        for op, value in op_values:
            if isinstance(value, (LyAnd, LyOr)):
                self.visit(value)
                if op != 'LD':
                    self.newline()
                    self.write(op[:2] + 'B')
            elif isinstance(value, LyPulseContact):
                if not (has_outer_condition or op == 'AND'):
                   raise LogicError('i(), p(), f()는 and의 두번째 이후에 와야 한다. 예) m0.0 and i()')
                self.newline()
                # LyPulseContact의 op만 출력한다.
                # 자체가 AND 역할을 겸하므로 main op는 출력하지 않는다.
                self.output.write(value.op)
                self.visit(value)
            else:
                self.newline()
                self.write(op)
                # i f p = <> ... 등의 부가적인 op를 처리한다.
                if isinstance(value, (LyContact, LyCompare)):
                    subop = value.op.upper()
                    if op == 'AND' and subop == 'I':
                        self.back(1)  # ANDI가 아니라 ANI가 되도록 한다.
                    self.write(subop)
                self.write(' ')
                self.visit(value)

    def visit_LyCompare(self, node):
        self.visit(node.left)
        self.output.write(', ')
        self.visit(node.right)

    def visit_LyContact(self, node):
        self.visit(node.value)

    def visit_LyPulseContact(self, node):
        if node.value is not None:
            self.output.write(' ')
            self.visit(node.value)

    def visit_LyAnd(self, node):
        return self._boolean(node, 'AND')

    def visit_LyOr(self, node):
        return self._boolean(node, 'OR')

    def default_visit(self, node):
        self.output.write(f'[{node!r}]')

    def visit_LySymbolValue(self, node):
        self.output.write(f'{node.value}')
        if self.output_symbol and node.expr:
            self.output.write(f'::{node.expr}')

    def visit_LyStr(self, node):
        self.output.write(f'"{node.s}"')

    _mnemonics = {
        'ADD': '+', 'SUB': '-', 'MUL': '*', 'DIV': '/',
        'DADD': 'D+', 'DSUB': 'D-', 'DMUL': 'D*', 'DDIV': 'D/'}

    def visit_LyCommand(self, node):
        mnemonic = node.mnemonic.upper()
        mnemonics = self._mnemonics
        if mnemonic in mnemonics:
            mnemonic = mnemonics[mnemonic]
        self.newline()
        self.output.write(f'{mnemonic}')
        if node.operands:
            self.output.write(' ')
            for operand in node.operands:
                self.visit(operand)
                self.output.write(', ')
            self.back(2)

    def visit_LyComment(self, node):
        text = node.text
        comment_type = text[:1]
        if comment_type in ';[<':
            text = text[1:]
        else:
            comment_type = ';'
            text = '*' + text
        star = text[:1]
        if star == '*':
            text = text[1:]
        else:
            star = ''
        for line in text.splitlines():
            self.newline()
            self.output.write(f'{comment_type}{star}')
            self.output.write(line)

    def visit_LyLabel(self, node):
        self.newline()
        self.visit(node.id)

    def visit_LyAt(self, node):
        self.output.write('@')
        self.visit(node.value)

    def visit_LyBlock(self, node):
        self._list(node.body)

    def visit_LyTarget(self, node):
        self._list(node.body)

    def visit_LyRung(self, node):
        raise Exception(f'{self.__class__.__name__!r}로 MPS, MRD, MPP를 먼저 처리해야 합니다')

    def visit_LyRungX(self, node):
        self.visit(node.test)
        with self.indent():
            self._list(node.body)

    def visit_LyNot(self, node):
        raise Exception(f'{self.__class__.__name__!r}로 NOT을 먼저 제거해야 합니다')


def output_codes(codes, output_dir):
    # 코드를 프로그램별로 묶어서 내보낸다.
    print('\n코드 묶음', len(codes))
    print(list(codes.targets.keys()))
    for main_name in codes.targets:
        print(main_name)
        main, sub = codes.get_code(main_name)
        output_il(output_dir, main_name, main, sub)


def output_il(output_dir, name, main=None, sub=None):
    il_path = output_dir / f'{name}.il'
    with open(il_path, 'w', encoding='utf-8') as o:
        ilgen = LogicILGenerator(output=o)
        if main is not None:
            ilgen.visit(main)
        if sub is not None:
            o.write('\nFEND')
            ilgen.visit(sub)
        o.write('\nEND')


'''CSV 파일 형식
GX Works2
기본적으로는 각 칸의 용도가 아래와 같지만, 실제로는 이렇게 엄격하게 하지 않아도 된다.
'Step No.', 'Line Statement', 'Instruction', 'I/O(Device)', 'Blank', 'PI Statement', 'Note'
Step No.는 빈칸으로 둬도 된다.

Instruction and argument(4 formats)
1) Describe an instruction and an argument in each column, and multiple arguments in the I/O (device) column in a different row.
"MOV", "D0"
"", "D1"
2) Describe an instruction and an argument in the same instruction column.
"MOV D0 D1"
3) Describe multiple arguments in the same I/O (device) column.
"MOV", "D0 D1"
4) Describe arguments in the instruction column and the I/O (device) column separately.
"MOV D0", "D1"

Statement*1,*2(2 formats)
"statement", ""
"", ";statement"

 Describe a pointer or interrupt pointer in the instruction column, and a PI statement in the PI statement column in the next row.
"P0", "", "", ""
"", "", "", "PI Statement"
 Describe a PI statement in the PI statement column in the same row as a described pointer or interrupt pointer.
"P0", "", "", "PI Statement"
 Describe a PI statement with ";" following a described pointer or interrupt pointer.
"P0;PI Statement", "", "", ""
 Describe a pointer or interrupt pointer in the instruction column, and a PI statement with "[" in the instruction column in the next row.*3
"P0", "", "", ""
"[PI Statement", "", "", ""

Note*1(5 formats)

 Describe the last argument of an instruction in the I/O (device) column, and a note in the note column in the next row.
"OUT", "Y0", "", "", ""
"", "", "", "", "Note"
 Describe the last argument of an instruction in the I/O (device) column, and a note in the note column in the same row.
"OUT", "Y0", "", "", "Note"
 Describe a note with ";" following a described instruction and argument in the instruction column.
"OUT Y0;Note", "", "", "", ""
 Describe a note with ";" following a described argument in the I/O (device) column.
"MOV", "D0 D1;Note", "", "", ""
 Describe an instruction in the instruction column, and a note with "<" in the instruction column in the next row.*4
"OUT Y0", "", "", "", ""
"<Note", "", "", "", ""

'''

def output_melsec_codes(ilgen, path, main=None, sub=None, name='noname', plc='unknown'):
    o = StringIO()
    ilgen.reset_output(o)
    if main is not None:
        ilgen.visit(main)
    if sub is not None:
        o.write('\nFEND')
        ilgen.visit(sub)
    o.write('\nEND')
    with open(path, 'w', encoding='utf-16', newline='') as f:
        o = csv.writer(f, delimiter='\t', quoting=csv.QUOTE_ALL)
        o.writerow([name])
        o.writerow(['PLC Information:', plc])
        o.writerow(['Step No.', 'Line Statement', 'Instruction', 'I/O(Device)', 'Blank', 'PI Statement', 'Note'])

        ilgen.reset_output(o)
        if main is not None:
            ilgen.visit(main)
        if sub is not None:
            o.writerow(['', '', 'FEND', '', '', '', ''])
            ilgen.visit(sub)
        o.writerow(['', '', 'END', '', '', '', ''])


def output_il_logic_to_melsec(path, il, name, plc):
    # source_location = project.options.get("comment.source_location", True)
    source_location = False

    def _strip_symexpr(x):
        '''`디바이스::심볼표현식`에서 `::심볼표현식`을 제거한다.'''
        if '::' in x:
            dev, _sp, _cmt = x.partition('::')
            return dev.strip()
        else:
            return x.strip()

    with open(path, 'w', encoding='utf-16', newline='') as f:
        o = csv.writer(f, delimiter='\t', quoting=csv.QUOTE_ALL)
        o.writerow([name])
        o.writerow(['PLC Information:', plc])
        o.writerow(['Step No.', 'Line Statement', 'Instruction', 'I/O(Device)', 'Blank', 'PI Statement', 'Note'])
        note = None
        for raw_line in il:  # file object
            line = raw_line.strip()
            if not line:
                continue
            if line[:1] in ';[<':  # Line Statement, PI Statement, Note
                if not source_location and line[:6] in (";*<-- ", ";*--- "):
                    continue
                # 렁 내부에서는 Line Statement가 허용되지 않는다.
                # 따라서 들여쓰기 되지 않은 것만 Line Statement로 처리한다.
                if raw_line[:1] == ';':
                    o.writerow(['', line[1:], '', '', '', '', ''])
                # Note는 하나만 허용되므로 마지막 것이 선택되게 한다.
                if line[:1] == '<':  # note
                    note = line
                continue
            inst, *args = [x.strip() for x in line.split(' ', maxsplit=1)]
            if not args:
                o.writerow(['', '', _strip_symexpr(inst), '', '', '', ''])
                continue
            args = [_strip_symexpr(x) for x in args[0].split(',')]
            o.writerow(['', '', inst, args[0], '', '', ''])
            for arg in args[1:]:
                o.writerow(['', '', '', arg, '', '', ''])
            if note is not None:
                o.writerow(['', '', '', '', '', '', note[1:]])
                note = None


def output_logic_codes(ilgen, path, main=None, sub=None, name='noname', plc='unknown'):
    o = StringIO()
    ilgen.reset_output(o)
    if main is not None:
        ilgen.visit(main)
    if sub is not None:
        o.write('\nFEND')
        ilgen.visit(sub)
    o.write('\nEND')

    il_dir = path.parent / 'il'
    il_dir.mkdir(parents=True, exist_ok=True)
    # il_path = il_dir / path.with_suffix('.txt').name
    il_path = il_dir / path.with_suffix('.il').name
    with open(il_path, 'w', encoding='utf-8') as f:
        f.write(o.getvalue())

    o.seek(0)
    output_il_logic_to_melsec(path.with_suffix('.csv'), o, name, plc)

    return o.getvalue()


def align_comments(txt_path, csv_path):
    # if FaObject.__builder__.use_new_align_comment:
    #     db = ShortNameDB(Path(__file__).parents[1] / 'shortname.txt')
    #     align_cmt = abbreviate_and_align_comment
    # else:
    #     class DummyDB:
    #         def rename(self, name):
    #             return name
    #     db = DummyDB()
    #     _db = ShortNameDB(Path(__file__).parents[1] / 'shortname.txt')
    #     def align_cmt(comment):
    #         align_cmt = align_comment(comment)
    #         if char_width(align_cmt) <= 32:
    #             return align_cmt

    #         short_cmt = _db.rename(comment)
    #         align_cmt = align_comment(short_cmt)
    #         if char_width(align_cmt) > 32:
    #             print(align_cmt)
    #         return align_cmt
    db = ShortNameDB(Path(__file__).parents[1] / 'shortname.txt')
    align_cmt = abbreviate_and_align_comment

    with open(txt_path, 'r', encoding='utf-16', newline='') as fi:
        rd = csv.reader(fi, delimiter='\t', quoting=csv.QUOTE_ALL)
        with open(csv_path, 'w', encoding='utf-16', newline='') as fo:
            wt = csv.writer(fo, delimiter='\t', quoting=csv.QUOTE_ALL)
            wt.writerow(next(rd))
            wt.writerow(next(rd))
            for row in rd:
                device, comment = row
                if device[:1] == '%':
                    device = device[1:]
                comment = db.rename(comment)
                comment = align_cmt(comment)
                comment = comment.strip()
                wt.writerow([device, comment])


def output_comments(path, comments, name='noname'):
    with open(path, 'w', encoding='utf-16', newline='') as f:
        o = csv.writer(f, delimiter='\t', quoting=csv.QUOTE_ALL)
        o.writerow([name])
        o.writerow(['Device Name', 'Comment'])
        for comment in natsorted(comments):
            o.writerow(comment)


class UnitDict(dict):
    def append(self, unit):
        self[unit] = unit


class CommentDB(list):
    def __init__(self):
        super().__init__()


def output_iolist(path, comments):
    X = {}
    Y = {}
    for comment in comments:
        if comment[0][0] in 'X':
            address = int(comment[0][1:], 16)
            X[address] = comment[1]

        if comment[0][0] == 'Y':
            address = int(comment[0][1:], 16)
            Y[address] = comment[1]

    with open(path, 'w', encoding='mbcs', newline='') as o:
        o.write('GP-Pro EX\n')
        o.write('File Type,Text Data\n')
        o.write('File Version,2,0\n')
        o.write('\n')

        x = []
        for address in range(0, 0x2000, 16):
            x.append('{}'.format(1000 + address // 16))
        o.write(','.join(x) + '\n')

        x = []
        for address in range(0, 0x2000, 16):
            x.append('I/O List {:04X}'.format(address))
        o.write(','.join(x) + '\n')

        for i in range(16):
            x = []
            for address in range(i, 0x2000, 16):
                x.append('X{:08X}>{}'.format(address, X.get(address, '')))
            o.write(','.join(x) + '\n')

        for i in range(16):
            x = []
            for address in range(i, 0x2000, 16):
                x.append('Y{:08X}>{}'.format(address, Y.get(address, '')))
            o.write(','.join(x) + '\n')


class FaBuilder:
    def __init__(self):
        self.total_comments = CommentDB()

    def output_codes(self, path, main=None, sub=None):
        if self.ilgen is None:
            ilgen = LogicILGenerator(self.all_codes, options=self.options)
        else:
            ilgen = self.ilgen
        output_logic_codes(ilgen, path, main, sub, path.stem, self.lineunit.plc)

    def output_comments(self, path, comments):
        output_comments(path, comments, self.lineunit.name)

    def align_comments(self, txt_path, csv_path):
        align_comments(txt_path, csv_path)

    def output_program(self, output_dir):
        # 코드를 프로그램별로 묶어서 내보낸다.
        codes = self.all_codes
        self.options = dict(
            output_source_location = True,
            output_symbol_expression = True,
            output_include_comment = False)
        print('\n코드 묶음', len(codes))
        executor = ThreadPoolExecutor(3)
        self.ilgen = None
        jobs = []
        for name in codes.targets:
            main, sub = codes.get_code(name)
            path = output_dir / (name.upper() + '.csv')
            job = executor.submit(self.output_codes, path, main, sub)
            jobs.append((name, job))
        # 코드 출력이 모두 끝날 때까지 기다린다.
        for name, job in jobs:
            job.result()
            print(f'    {name}')
        executor.shutdown()

    def output_alarm(self, alarms, output_dir):
        alarm_db = AlarmDB()
        alarm_db.load(output_dir / 'alarm_info.csv')
        alarm_db.clear()  # 읽은 알람은 지운다.
        alarm_db.extend(alarms)
        alarm_db.analyze(self)

        alarm = proface.Alarm(alarm_db)
        alarm.write('AlarmBase.csv', output_dir / 'TouchAlarm.csv')

        alarm_db.write_alarmcode(self.total_comments, output_dir / 'ALARMCOD.csv', self.lineunit)

        alarm_db.save(output_dir / 'alarm_info.csv')

    def gather_units(self):
        def _gather(unit, units):
            units.append(unit)
            for child in unit.children.values():
                if child not in units:
                    _gather(child, units)
            return units

        # 모든 유닛이 초기화될 때까지 반복한다.
        done_units = UnitDict()
        fail_units = {}
        while True:
            units = _gather(self.lineunit, UnitDict())
            undone_count = 0
            for unit in units.values():
                if unit in done_units:
                    continue
                if fail_units.get(unit, 0) > 2:
                    # 이미 3번 실패했다면 초기화를 포기한다.
                    print(f'{unit!r}가 초기화되지 않습니다')
                    del fail_units[unit]
                    done_units.append(unit)
                    continue

                done = unit.init_unit(builder=self, units=units)
                # 정확하게 False를 반환한 경우만 실패로 본다.
                if done is False:
                    if unit not in fail_units:
                        fail_units[unit] = 1
                    else:
                        fail_units[unit] += 1
                    undone_count += 1
                else:
                    done_units.append(unit)
            if undone_count == 0:
                break

        for unit in units.values():
            unit.post_init(builder=self, units=units)

        return _gather(self.lineunit, UnitDict())

    def map_units(self):
        units = self.units
        mapped = {}
        def map(unit):
            if unit in mapped:
                return
            mapped[unit] = True
            for name, value in unit.order.items():
                if isinstance(value, FaSymbol):
                    if name in unit.symbols:
                        unit.symbol_comment(self, name, value)
                elif isinstance(value, FaUnit):
                    if name in unit.children:
                        map(value)
        for unit in tqdm(units, desc='심볼맵 생성', bar_format=self.bar_format):
            map(unit)

    def _build(self, lineunit, units, output, args):
        if isinstance(lineunit, FaUnitFactory):
            lineunit = lineunit()
        self.lineunit = lineunit
        output_dir = self.output_dir = Path(output)

        # emit_functions = [
        #     StdLib_MainSystem.build(self.lineunit, 'stdlib')]
        # for module in modules:
        #     emit = module.build(self.lineunit)
        #     emit_functions.append(emit)
        for output_name, unit in units:
            if unit.parent is None:
                unit.set_parent(lineunit)
            unit.__code_output__ = output_name

        with runtime_display('유닛 수집'):
            units = self.units = self.gather_units()
        print(f'총 {len(units)} 개의 유닛이 있습니다.')

        self.bar_format = '{desc}: {percentage:3.0f}% {n_fmt}/{total_fmt} {elapsed_s:.4f}'

        self.map_units()

        code = FaCode()
        for unit in tqdm(units, desc='코드 생성', bar_format=self.bar_format):
            if hasattr(unit, 'emit_ex') and hasattr(unit, '__code_output__'):
                output_name = unit.__code_output__
                with code.target(output_name):
                    unit.emit_ex(code)
            unit.emit(code)
        # for emit in emit_functions:
        #     emit(code)

        # with runtime_display('코드 출력'):
        #     with open(output_dir / 'codes.lst', 'w', encoding='utf-8') as f:
        #         LyGenerator(output=f).visit(code)

        with runtime_display('로직 컴파일'):
            self.all_codes = FaCodes(ILCompiler().compile(code))

        with runtime_display('로직 링크'):
            self.output_program(output_dir)

        # 코멘트를 내보낸다.
        for obj in tqdm(units, desc='코멘트 수집', bar_format=self.bar_format):
            self.total_comments.extend(obj.comments)

        with runtime_display('알람 수집'):
            self.output_alarm(code.alarms, output_dir)

        comment_txt = output_dir / 'il' / 'COMMENT.txt'
        with runtime_display('코멘트 출력'):
            self.output_comments(comment_txt, self.total_comments)
        if args.align_comment:
            comment_csv = output_dir / 'COMMENT.csv'
            with runtime_display('코멘트 정렬'):
                self.align_comments(comment_txt, comment_csv)

        # output_iolist(output_dir / 'IOList.csv', self.total_comments)

    def build(self, line, units, output, args):
        with runtime_display('모두 빌드'):
            self._build(line, units, output, args)


def parse_args():
    parser = ArgumentParser()
    parser.add_argument('--align-comment', action='store_true', default=False)
    return parser.parse_args()


def build(line, units, output, args=None):
    os.system('')  # 과정은 모르겠지만, VT100이 활성화된다.
    if args is None:
        args = parse_args()
    FaBuilder().build(line, units, output, args)
