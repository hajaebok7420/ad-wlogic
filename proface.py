import os, sys
import io
import re
import struct
import ast


class AlarmLog:
    def __init__(self, device, zone, type_, text):
        self.device = device
        self.zone = zone
        self.type = type_
        self.text = text
        

class AlarmBanner:
    def __init__(self, device, text, fg, bg):
        self.device = device
        self.text = text
        self.fg = fg
        self.bg = bg
        
        
def output_alarms(path, alarms):
    with open(path, 'w', encoding='utf-16', newline='') as f:
        o = csv.writer(f, delimiter='\t', quoting=csv.QUOTE_ALL)
        o.writerow(['Device', 'Zone', 'Unit', 'Type', 'Text', 'Text'])
        
        
class Alarm:
    def __init__(self, alarms):
        self.load(alarms)
    
    def load(self, alarms):
        self.log1 = []  # 이력으로 남을 알람만 포함한다.
        self.log2 = []  # 전체 알람을 포함한다.
        self.banner = []
        self.alarm_type = {}
        
        for alarm in alarms:
            if alarm.style != '배너':
                text = alarm.text if alarm.text else alarm.kind
                text = ' '.join([alarm.zone, alarm.unit if alarm.unit else '-', text])
                text = '{0}>{1}'.format(alarm.device, text)
            else:
                if alarm.text:
                    text = alarm.text
                else:
                    text = ' '.join([alarm.zone, alarm.unit if alarm.unit else '-', alarm.kind])
                
                
            if alarm.style == '배너':
                fg, bg = (7, 4) if alarm.kind == '이상' else (0, 6)
                self.banner.append(AlarmBanner(alarm.device, text, fg, bg))
            else:
                self.log1.append(AlarmLog(alarm.device, alarm.zone, alarm.kind, text))
    
    # 알람파일 텍스트 테이블 적용 유무
    def write(self, base_path, path):
        log = io.StringIO()
        for i, r in enumerate(self.log1):
            row = ",".join(str(c) for c in (i + 1, r.device, 1, i + 2000, r.text, 0, 0, 0)) # Taxt Table 적용
            #row = ",".join(str(c) for c in (i + 1, r.device, 1, r.text, 0, 0, 0)) # 단일 언어 적용
            print(row + ","*200, file=log)
            
        banner = io.StringIO()
        for i, r in enumerate(self.banner):
            print(",".join(str(c) for c in (i + 1, r.device, i + 1500, r.text, r.fg, 0, r.bg, 0, 0, 0)), file=banner) # Taxt Table 적용
            #print(",".join(str(c) for c in (i + 1, r.device, r.text, r.fg, 0, r.bg, 0, 0, 0)), file=banner) # 단일언어 적용.

        base = open(base_path, "rb").read()
        o =  open(path, "wb")

        block1_re = re.compile(br"^Block1\s+", re.MULTILINE)
        bitlog_re = re.compile(br"^Bit Log\s+No\.,.+?\s+\n", re.MULTILINE)
        block2_re = re.compile(br"^Block2\s+", re.MULTILINE)
        banner_re = re.compile(br"^Banner Setting.+No\.,.+?\s+\n", re.MULTILINE | re.DOTALL)
        
        # 기준이 되는 파일에서 Block1의 Bit Log 제목 까지를 그대로 옮긴다. 
        m = block1_re.search(base)
        if m:
            m = bitlog_re.search(base, m.start())
            if m:
                o.write(base[:m.end()])

        # 새로운 Bit Log를 기록한다.
        o.write(log.getvalue().encode("mbcs"))
        o.write(b"\r\n")

        # Block2의 시작부터 Banner의 제목까지를 그대로 옮긴다.
        m = block2_re.search(base)
        if m:
            start = m.start()
            m = banner_re.search(base, start)
            if m:
                o.write(base[start:m.end()])

        # 배너를 기록한다.
        o.write(banner.getvalue().encode("mbcs"))
        o.write(b"\r\n\r\n")

        o.close()
        