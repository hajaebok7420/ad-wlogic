from importlib.machinery import SOURCE_SUFFIXES, SourceFileLoader
from importlib.util import cache_from_source
from importlib import _bootstrap
from pathlib import Path
from .preprocess import LogicPreprocess, ast_dump, ast_to_source


_lpp = LogicPreprocess()
_py_source_to_code = SourceFileLoader.source_to_code


def _logic_source_to_code(self, data, path, *, _optimize=-1):
    # if os.path.isfile(path) and path.endswith('.lpy'):
    if True:
        data = _lpp.compile(data, path)
        # data = _bootstrap._call_with_frames_removed(_lpp.compile, data, path)
    print('compile', path, _lpp.faunit_count, _lpp.withcode_total)
    if _lpp.faunit_count > 0 or _lpp.withcode_total > 0:
        cache = Path(cache_from_source(path))
        logic_dir = cache.parents[1] / '__logic__'
        logic_dir.mkdir(parents=True, exist_ok=True)
        logic_path = logic_dir / cache.with_suffix('.lpy').name
        with open(logic_path, 'w', encoding='utf-8') as f:
            #f.write(ast_dump(data))
            f.write(ast_to_source(data))
    # 컴파일하는 동안의 예외는 컴파일하려는 대상에 대한 것이 아니라
    # 컴파일러 자신의 것이라, 그것으로는 어디가 문제인지 알 수가 없다.
    # 이 때는 원래 파일을 저장하고,
    # 앞서 .lpy로 저장한 파일로 원래 파일을 대체해 실행해 보면 문제를 알 수 있다.
    # 혹은
    # pylint 같은 분석툴로 .lpy 파일을 분석해 보면 에러에 대한 힌트를 얻을 수 있다.
    return _py_source_to_code(self, data, path, _optimize=_optimize)

SourceFileLoader.source_to_code = _logic_source_to_code


from .core import *
from .device import *
from .library import *
from .alarm import *
from .units import *
#=================2015년03월30일 예외처리
from .steps import *
#from .servo import *
from .linear import *
from .line import *

