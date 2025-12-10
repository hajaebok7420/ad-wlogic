from io import StringIO
from itertools import chain, repeat
import csv

from natsort import natsorted

from ..core import CODEs
from ..symmngr import TYPE, get_by_qualname, LazyExpr
from ..il_compiler import *
from ..basics import safe_dir
from .comment import ShortNameDB, simple32_comment, eight_column_comment


class BaseGenerator(ModeNodeGenerator):
    def __init__(self, codes=None, *, project=None, **kwds):
        super().__init__(**kwds)
        self.codes = codes  # LyInclude가 target을 찾을 FaCodes 객체
        self.project = project
        self.output_source = self.options.get('output_source_location', False)
        self.output_symbol = self.options.get('output_symbol_expression', True)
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
    def _list(self, lst):
        # EmitBegin/EmitEnd 사이에 아무것도 없는 것을 찾아 제거한다.
        remove_set = set()
        it = iter(lst)
        for i, node in enumerate(lst):
            if isinstance(node, LyEmitBegin):
                if isinstance(lst[i+1], LyEmitEnd):
                    remove_set.add(i)
                    remove_set.add(i+1)
        if remove_set:
            lst = [x for i, x in enumerate(lst) if i not in remove_set]
        return super()._list(lst)

    def visit_int(self, node):
        self.output.write(f'K{str(node)}')

    def visit_str(self, node):
        if node[:1] == '%':
            self.output.write(node[1:].upper())
        elif node[:1] == '$':
            self.output.write(f'"{node[1:]}"')
        else:
            self.output.write(node)

    def visit_DEVICE(self, node):
        self.output.write(f'{node}')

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
        has_outer_condition = False
        if values:
            has_outer_condition = isinstance(values[0], LyLinkMark)
        if has_outer_condition:
            # 외부 조건이 있다면 더미로 채워진 처음을 뺀다.
            next(op_values)
        for op, value in op_values:
            if isinstance(value, (LyAnd, LyOr)):
                self.visit(value)
                if op != 'LD':
                    self.newline()
                    self.write(op[:2] + 'B')
            elif isinstance(value, (LyPulse, LyPulseContact)):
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

    def visit_LyPulse(self, node):
        pass

    def visit_LyPulseContact(self, node):
        if node.value is not None:
            self.output.write(' ')
            self.visit(node.value)

    def visit_LyAnd(self, node):
        return self._boolean(node, 'AND')

    def visit_LyOr(self, node):
        return self._boolean(node, 'OR')

    # def write_symbol(self, node):
    #     if self.project is not None:
    #         value = self.project.get_symbol_value(node)
    #     else:
    #         value = node.as_device()
    #     if isinstance(value, EvalExpr):
    #         value = value.lookup_value()
    #     self.output.write(f'{value!s}')
    #     if self.output_symbol and node.name:
    #         self.output.write(f'::{node.name}')

    def write_symbol(self, node):
        # self.output.write(f'{node.to_device()!s}')
        value = node.value()
        if isinstance(value, str) and value[:1] == "%":
            value = value[1:].upper()
        self.output.write(f"{value!s}")
        if self.output_symbol and node.qualname:
            self.output.write(f"::{node.qualname}")

    def default_visit(self, node):
        # if isinstance(node, TYPE):
        #     self.write_symbol(node)
        if isinstance(node, LazyExpr):
            self.write_symbol(node)
        else:
            self.output.write(f'[{node!r}]')

    def visit_LySymbolValue(self, node):
        value = node.value
        if isinstance(value, TYPE):
            value = self.project.get_symbol_value(value)
        self.output.write(f'{value}')
        if self.output_symbol and node.expr:
            self.output.write(f'::{node.expr}')

    def visit_LyStr(self, node):
        self.output.write(f'"{node.s}"')

    def visit_LyRef(self, node):
        value = node.value
        if value is None:
            if self.project is None:
                self.output.write(f"::{node.qualname}")
                return
            value = self.project.symmngr.symtbl
        value = get_by_qualname(value, node.qualname)
        self.write_symbol(value)
        
    _mnemonics = {
        'ADD': '+',
        'SUB': '-',
        'MUL': '*',
        'DIV': '/',
        'DADD': 'D+',
        'DSUB': 'D-',
        'DMUL': 'D*',
        'DDIV': 'D/'
    }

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
        raise Exception(f'MPS, MRD, MPP 처리가 되지 않았습니다')

    def visit_LyRungX(self, node):
        self.visit(node.test)
        with self.indent():
            self._list(node.body)

    def visit_LyRungY(self, node):
        # 조건이 없어 제거된 렁
        pass

    def visit_LyNot(self, node):
        raise Exception(f'NOT은 IL로 출력할 수 없습니다')


# def output_codes(codes, output_dir):
#     # 코드를 프로그램별로 묶어서 내보낸다.
#     print('\n코드 묶음', len(codes))
#     print(list(codes.targets.keys()))
#     for main_name in codes.targets:
#         print(main_name)
#         main, sub = codes.get_code(main_name)
#         output_il(output_dir, main_name, main, sub)


# def output_il(output_dir, name, main=None, sub=None):
#     il_path = output_dir / f'{name}.il'
#     with open(il_path, 'w', encoding='utf-8') as o:
#         ilgen = LogicILGenerator(output=o)
#         if main is not None:
#             ilgen.visit(main)
#         if sub is not None:
#             o.write('\nFEND')
#             ilgen.visit(sub)
#         o.write('\nEND')


def output_il(code, options=None, *, project=None):
    codes = CODEs(ILCompiler().compile(code))
    # 코드를 프로그램별로 묶어서 내보낸다.
    if options is None:
        options = dict(
            output_source_location = True,
            output_symbol_expression = True,
            output_include_comment = True)
    o = StringIO()
    ilgen = LogicILGenerator(output=o, options=options, project=project)
    subs = []

    for main_name in codes.targets:
        main, sub = codes.get_code(main_name)
        if main is not None:
            ilgen.visit(main)
        if sub is not None:
            subs.append(sub)
    o.write('\nFEND')
    for sub in subs:
        ilgen.visit(sub)
    o.write('\nEND')
    return o


def dump_il(code, options=None, *, project=None):
    return output_il(code, options, project=project).getvalue()


def export_il(il, export_name, project):
    comments = {}
    source_location = project.options.get("comment.source_location", True)

    def _strip_symexpr(x):
        '''`디바이스::심볼표현식`에서 `::심볼표현식`을 제거한다.'''
        if '::' in x:
            dev, _sp, cmt = (s.strip() for s in x.partition('::'))
            if dev in comments:
                if comments[dev] != cmt:  # 중복
                    pass
            else:
                comments[dev] = cmt
            return dev
        else:
            return x.strip()

    with StringIO() as f:
        o = csv.writer(f, delimiter='\t', quoting=csv.QUOTE_ALL)
        o.writerow([export_name])
        plc = "Q05H"
        if project is not None:
            plc = project.options.get("plc.cpu", plc)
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
        csv_data = f.getvalue()

    output_path = project.project_path("output", "plc", f"{export_name}.csv")
    with open(output_path, 'w', encoding='utf-16', newline='') as f:
        f.write(csv_data)

    return comments


def _strip_index(device, comment):
    if "Z" in device and "[" in comment:
        index = re.match(r"^[^Z]+(ZZ?[\d+])$", device)
        if index:
            e = len(index.group(1))
            # comment에서는 감싸고 있는 []의 추가로 제거한다.
            return device[:-e], comment[:-e-2]
    return device, comment


def export_comments(comments, output_name, project):
    project_path = project.project_path
    comment_txt = project_path("output", "il", f"{output_name}.txt")
    with open(comment_txt, "w", encoding="utf-16", newline="") as f:
        o = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_ALL)
        o.writerow([output_name])
        o.writerow(["Device Name", "Comment"])
        for comment in natsorted(comments):
            o.writerow(comment)

    shortname_txt = project_path("shortname.txt")
    db = ShortNameDB(shortname_txt)
    _rename = db.rename
    # RCPU는 1024까지 허용하므로 사실상 제한이 없다고 할 수 있다.
    # 따라서 limit가 정확하게 32로 명시된 경우에만 잘라낸다.
    if project.options.get("comment.limit") == 32:
        _align = simple32_comment
    else:
        _align = lambda x: x

    with open(comment_txt, "r", encoding="utf-16", newline="") as fi:
        rd = csv.reader(fi, delimiter='\t', quoting=csv.QUOTE_ALL)
        comment_csv = project_path("output", "plc", f"{output_name}.csv")
        with open(comment_csv, "w", encoding="utf-16", newline="") as fo:
            wt = csv.writer(fo, delimiter="\t", quoting=csv.QUOTE_ALL)
            wt.writerow(next(rd))
            wt.writerow(next(rd))
            for row in rd:
                device, comment = _strip_index(*row)
                if device[:1] == "@":
                    device = device[1:]
                if device[:2] in ("FD", "FX", "FY"):
                    continue
                if device[:1] == "%":
                    device = device[1:]
                comment = _align(_rename(comment)).strip()
                wt.writerow([device, comment])
