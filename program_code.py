from .core import FaUnit, FaCode, FaCodes
from .logicast import LyBlock, LyTarget


def scan_output_name(obj: FaUnit, default: str) -> str | None:
    while obj is not None:
        output_name = getattr(obj, '__code_output__', None)
        if output_name is not None:
            return output_name
        pou_type = getattr(obj, '__pou_type__', None)
        if pou_type == "PROGRAM":
            pou_name = getattr(obj, '__pou_name__', obj.name)
            setattr(obj, '__code_output__', pou_name)
            return pou_name
        obj = obj.parent
    return default


def split_program_to_main_sub(codes: FaCodes) -> tuple[LyTarget, LyTarget]:
    # ['data', 'inout', 'linear', 'main', 'part', 'servo', 'step']
    # 'alarm'
    main = LyTarget("", [])
    sub = LyTarget("", [])
    for name in codes.targets:
        _main, _sub = codes.get_code(name)
        if _main:
            assert isinstance(_main, LyTarget)
            main.body.extend(_main.body)
        if _sub:
            assert isinstance(_sub, LyTarget)
            sub.body.extend(_sub.body)
    return main, sub
