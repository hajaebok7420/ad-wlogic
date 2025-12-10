import re
import unicodedata
import codecs
import operator
from functools import reduce, partial


# 문자의 폭에 따른 길이를 구한다
def char_width(s):
    return sum((2 if unicodedata.east_asian_width(c) in 'WFA' else 1 for c in s))


def align_comment(comment):
    result = []
    max_width = 32
    comment_fill = 0
    while True:
        # 마지막 '.'으로 둘로 쪼갠다.
        lr = comment.rsplit('.', 1)
        # 쪼개지지 않으면
        if len(lr) == 1:
            break
        # 각각의 문자폭을 구한다.
        l, r = lr
        l_w = char_width(l)
        l_fw = (l_w + 7) // 8 * 8
        r_w = char_width(r)
        r_fw = (r_w + 7) // 8 * 8
        # 최대길이를 넘으면 중단한다.
        if l_fw + r_fw > max_width:
            break
        # 오른쪽은 저장해 두고, 왼쪽을 다시 쪼갠다.
        result.append(r + ' '*(r_fw - r_w))
        comment = l
        comment_fill = l_fw - l_w
        max_width -= r_fw
    result.append(comment + ' '*(comment_fill))
    return ''.join(result[::-1])


class ShortNameDB:
    def __init__(self, path):
        self.pattern_db = {}
        self.re_db = {}
        self.short_db = {}
        self._load(path)

    def _load(self, path):
        if not path.exists():
            # 빈 파일을 하나 만든다.
            with open(path, "w", encoding="utf-8"):
                pass
        with open(path, "r", encoding="utf-8") as f:
            pattern_no = 0
            for line in f:
                line = line.strip()
                if not line or line[:1] == "#":
                    continue
                longname, _, shortname = (x.strip() for x in line.partition("-->"))
                pattern_name = f"_{pattern_no}"
                pattern_no += 1
                self.pattern_db[longname] = pattern_name
                self.re_db[pattern_name] = re.compile(longname)
                self.short_db[pattern_name] = shortname
        if len(self.pattern_db) > 0:
            total_pattern = "|".join((f"(?P<{n}>{p})" for p, n in self.pattern_db.items()))
            self._re = re.compile(total_pattern)
        else:
            self._re = None

    def _replace0(self, m):
        pattern_name = m.lastgroup
        short = self.short_db[pattern_name]
        return self.re_db[pattern_name].sub(short, m.group(pattern_name))

    def _replace(self, m):
        short = self.short_db[self.pattern_db[m.re.pattern]]
        return m.expand(short)

    def rename(self, name):
        if self._re is not None:
            for i in range(3):  # 최대 3회까지 
                shortname = self._re.sub(self._replace0, name)
                if shortname == name:
                    break
                name = shortname
        return name


class CommentPartInfo:
    def __init__(self, s):
        self._init(s)

    def _init(self, s):
        self.s = s
        self.w = len(s)  #char_width(s)
        self.filled_w = (self.w + 7) // 8 * 8
        self.pad_w = self.filled_w - self.w
        return self

    @property
    def filled_s(self):
        return self.s + b' '*self.pad_w

    def __iter__(self):
        return iter((self.s, self.w, self.pad_w))

    def _remove_square_bracket(self):
        return self._init(self.s.replace(b']', b'').replace(b'[', b'_'))

    def _remove_underline(self):
        return self._init(self.s.replace(b'_', b''))

    def _pack(self, need_w):
        self._remove_square_bracket()
        if self.w > need_w:
            self._remove_underline()

    def _remove_end_leadchar(self, need_w):
        # 8번째 있는 멀티바이트 문자는 반반으로 갈라져 줄바꿈이 되어야 하지만,
        # 실제로는 같은 줄에 표시되고,
        # 아랫줄의 문자들이 한칸씩 당겨지면서 정렬이 깨져 버리는 문제가 생긴다.
        # 정렬를 유지하려면 8번째에 멀티바이트 선두 문자가 아니게 하거나
        # 다음줄에 빈칸을 하나 넣어줘야 한다.
        decoder = mbcs.incrementaldecoder()
        s = self.s
        i = 8
        while i < need_w:
            decoder.decode(s[:i])
            if decoder.getstate()[0] != b'':
                j = i - 1
                # 공백을 넣어 멀티바이트가 한칸 밀리도록 한다.
                s = s[:j] + b' ' + s[j:]
                decoder.reset()
            i += 8
        if s != self.s:
            u = decoder.decode(s[:need_w])
            s = mbcs.encode(u)[0]
            self._init(s)


def _shorten(encode, decoder, part, need_w):
    """ 길이에 맞도록 중간을 잘라낸다.
    """
    if part.w <= need_w:
        return part.filled_s

    s = part.s
    cut_w = part.w - need_w + 1
    pre_w = (part.w - cut_w) // 2
    post_i = pre_w + cut_w

    pre = decoder.decode(s[:pre_w])
    _cut = decoder.decode(s[pre_w:post_i])
    if decoder.getstate()[0] != b'': 
        # 2바이트 문자가 중간에 잘렸으면
        # 1바이트를 더 자르고, '_'로 대체한다.
        post_ii = post_i + 1
        decoder.decode(s[post_i:post_ii])
        post = '_' + decoder.decode(s[post_ii:])
    else:
        post = decoder.decode(s[post_i:])

    return encode(pre + '_' + post)[0]


mbcs = codecs.lookup('mbcs')  # 멀티바이트 문자셋
shorten = partial(_shorten, mbcs.encode, mbcs.incrementaldecoder())

def abbreviate(part, need_w, _16=True):
    ''' 먼저 의미 전달에 문제되지 않을 문자를 지우고,
        그래도 여전히 제한폭을 넘으면 축약한다.
        폭은 가능하면 16을 넘지 않도록
        제한폭과 상관없이 16을 넘으면 의미 없는 문자를 제거한다.
    '''
    if _16 and part.w > 16:
        part._pack(16)
    if part.w > need_w:
        part._pack(need_w)
        if part.w > need_w:
            part._init(shorten(part, need_w))
    part._remove_end_leadchar(need_w)
    return part


def simple32_comment(comment: str) -> str:
    mbcs_comment = mbcs.encode(comment.strip())[0]
    try:
        return mbcs.decode(mbcs_comment[-32:])[0]
    except UnicodeDecodeError:
        return mbcs.decode(mbcs_comment[-31:])[0]


def eight_column_comment(comment: str) -> str:
    mbcs_comment = mbcs.encode(comment)[0]
    L = []
    for s in mbcs_comment.split(b'.'):
        part = CommentPartInfo(s)
        L.append(part.filled_s)
    try:
        return mbcs.decode(b''.join(L).strip()[-32:])[0]
    except UnicodeDecodeError:
        return mbcs.decode(b''.join(L).strip()[-31:])[0]


def abbreviate_and_align_comment(comment: str):
    return abbreviate_and_align_comment_2(comment)


def abbreviate_and_align_comment_1(comment: str):
    ''' 
    '.'으로 구분되는 항목들의 길이가 8의 배수가 되도록 공백을 채운다.
    그 결과의 길이가 32를 넘지 않으면 그걸 돌려준다.
    넘으면 주석을 구역, 기구, 동작의 세부분으로 나눠서 각각을 필요한 만큼 축약한다.
    마지막을 동작으로 본다.
    하지만 나머지에서 구역과 기구를 구별하기는 어렵다.
    그래서 처음을 구역으로 나머지를 기구로 본다. 
    '''
    mbcs_comment = mbcs.encode(comment)[0]
    total_w = 0
    L = []
    for s in mbcs_comment.split(b'.'):
        part = CommentPartInfo(s)
        L.append(part)
        total_w += part.filled_w
    if total_w <= 32:
        reformat_comment = b''.join(x.filled_s for x in L)
        return mbcs.decode(reformat_comment)[0].strip()

    if len(mbcs_comment) <= 32:
        return comment

    action_part = L[-1]
    if action_part.w > 16:
        action_part.pack(16)
    action = shorten(action_part, 16)

    zone_part = L[0]
    s = reduce(operator.concat, (x.s for x in L[1:-1]), b'')
    tool_part = CommentPartInfo(s)

    rest_w = 32 - len(action)
    if rest_w <= 16:
        zone_w = tool_w = 8
    # action이 8자 이하면 zone과 tool 중에 어느 것을 16으로 할지 결정한다.
    elif zone_part.w > 8 and tool_part.w <= 8:  # zone > tool
        zone_w = 16
        tool_w = 8
    else:
        zone_w = 8
        tool_w = 16
    
    zone = shorten(zone_part, zone_w)
    tool = shorten(tool_part, tool_w)

    return mbcs.decode(zone + tool + action)[0].strip()


def abbreviate_and_align_comment_2(comment: str):
    '''
    오른쪽에서부터 '.' 기준으로 잘라가면서 축약/정렬하고,
    마지막 8에 남은 것을 모두 축약한다.
    '''
    mbcs_comment = mbcs.encode(comment)[0]

    result = []
    max_length = 32
    while mbcs_comment and max_length > 0:
        if max_length <= 8:
            # 남은 것을 모두 축약한다.
            left = b''
            part = CommentPartInfo(mbcs_comment.replace(b'.', b''))
        else:
            left, _, right = mbcs_comment.rpartition(b'.')
            part = CommentPartInfo(right)
        # left 즉, 더 처리해야 할 것이 있으면 적어도 8은 남긴다.
        part_max = max_length - 8 if left else max_length
        part = abbreviate(part, part_max)
        result.append(part.filled_s)
        max_length -= part.filled_w
        mbcs_comment = left

    return mbcs.decode(b''.join(reversed(result)))[0]


def abbreviate_and_align_comment_3(comment: str):
    '''
    오른쪽에서부터 '.' 기준으로 잘라가면서 축약/정렬하고,
    32를 넘으면 나머지는 버린다.
    '''
    mbcs_comment = mbcs.encode(comment)[0]

    result = []
    max_length = 32
    while mbcs_comment and max_length > 0:
        left, _, right = mbcs_comment.rpartition(b'.')
        part = abbreviate(CommentPartInfo(right), max_length, bool(left))
        result.append(part.filled_s)
        max_length -= part.filled_w
        mbcs_comment = left

    return mbcs.decode(b''.join(reversed(result)))[0]
