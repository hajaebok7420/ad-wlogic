import io
import re
from collections import namedtuple



AlarmLog = namedtuple("AlarmLog", "device section type text".split())


AlarmBanner = namedtuple("AlarmBanner", "device text fg bg".split())


def output_alarms(path, alarms):
    with open(path, 'w', encoding='utf-16', newline='') as f:
        o = csv.writer(f, delimiter='\t', quoting=csv.QUOTE_ALL)
        o.writerow(['Device', 'Zone', 'Unit', 'Type', 'Text', 'Text'])


class Alarm:
    log_warning = False  # log2가 경고를 포함하는지 여부

    def __init__(self, alarmdb, log_warning=None):
        if log_warning is not None:
            self.log_warning = log_warning
        self.load(alarmdb)

    def load(self, alarmdb):
        self.log1 = []  # 전체 알람을 포함한다.
        self.log2 = []  # 이력으로 남을 알람만 포함한다.
        self.banner = []
        self.alarm_type = {}

        kind_banners = set()
        for qualname, alarm in alarmdb.alarms.items():
            if alarm.message:
                message = alarm.message
            else:
                message = alarm.qualname()
            if alarm.level != '알림':
                message = f"{alarm.get_device()}>{message}"

            # 배너 색깔 0:검정 4:빨강 6:노랑 7:하양
            if alarm.level == '알림':
                self.banner.append(AlarmBanner(alarm.get_device(), message, 0, 6))
            else:
                alarm_log = AlarmLog(alarm.get_device(), alarm.get_section(), alarm.kind, message)
                self.log1.append(alarm_log)
                if not self.log_warning:
                    if alarm.level == "이상":  # 경고는 제외된다.
                        self.log2.append(alarm_log)
                else:
                    # 경고를 포함하면 log1과 같으므로 따로 수집하지 않는다.
                    pass
                if alarm.kind not in kind_banners:  # 종류별로 한번씩만
                    fg, bg = (7, 4) if alarm.level == "이상" else (0, 6)
                    self.banner.append(AlarmBanner(alarm.get_device("kind"), alarm.kind, fg, bg))
                    kind_banners.add(alarm.kind)

        self.log1 = sorted(self.log1)
        self.log2 = sorted(self.log2) if not self.log_warning else self.log1
        self.banner = sorted(self.banner)

    def _write_log(self, log):
        f = io.StringIO()
        for i, r in enumerate(log):
            text = r.text
            if "," in text:
                text = f'"{text}"'
            row = ",".join(str(c) for c in (i + 1, r.device, 1, i + 2000, r.text, 0, 0, 0))
            print(row + ","*200, file=f)
        return f

    def write(self, base_path, path):
        log1 = self._write_log(self.log1)
        log2 = self._write_log(self.log2) if not self.log_warning else log1

        banner = io.StringIO()
        for i, r in enumerate(self.banner):
            print(",".join(str(c) for c in (i + 1, r.device, i + 1500, r.text, r.fg, 0, r.bg, 0, 0, 0)), file=banner)

        base = open(base_path, "rb").read()
        o =  open(path, "wb")

        block1_re = re.compile(br"^Block1\s+", re.MULTILINE)
        bitlog_re = re.compile(br"^Bit Log\s+No\.,.+?\s+\n", re.MULTILINE)
        block2_re = re.compile(br"^Block2\s+", re.MULTILINE)
        block3_re = re.compile(br"^Block3\s+", re.MULTILINE)
        banner_re = re.compile(br"^Banner Setting.+No\.,.+?\s+\n", re.MULTILINE | re.DOTALL)
        banner_speed_re = re.compile(br"^Banner Speed.+?\n", re.MULTILINE | re.DOTALL)

        # 기준이 되는 파일에서 Block1의 Bit Log 제목 까지를 복사한다.
        m = block1_re.search(base)
        if m:
            m = bitlog_re.search(base, m.start())
            if m:
                o.write(base[:m.end()])

        # 새로운 Bit Log를 기록한다.
        o.write(log1.getvalue().encode("mbcs"))
        o.write(b"\r\n")

        # 경고를 뺀 이상 만을 log2에 기록한다.
        if not self.log_warning:
            # Block2의 시작부터 Block2의 Bit Log 제목을 포함 복사한다.
            m = block2_re.search(base)
            if m:
                start = m.start()
                m = bitlog_re.search(base, start)
                if m:
                    o.write(base[start:m.end()])

            # 새로운 Bit Log를 기록한다.
            o.write(log2.getvalue().encode("mbcs"))
            o.write(b"\r\n")

        if self.log_warning:
            # Block2의 시작부터 Banner의 제목을 포함 복사한다.
            m = block2_re.search(base)
        else:
            # Block3의 시작부터 Banner의 제목을 포함 복사한다.
            m = block3_re.search(base)
        if m:
            start = m.start()
            m = banner_re.search(base, start)
            if m:
                o.write(base[start:m.end()])

        # 배너를 기록한다.
        o.write(banner.getvalue().encode("mbcs"))
        o.write(b"\r\n\r\n")

        # 나머지를 복사한다.
        m = banner_speed_re.search(base)
        if m:
            start = m.start()
            o.write(base[start:])

        o.close()
