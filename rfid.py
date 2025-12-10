import struct
from collections import namedtuple
from socket import inet_aton
from functools import lru_cache
from typing import List, Tuple, Union
from .core import (Variable, VariableRef, FaUnit, FaCode,
    FaStructure, FaMetaClass, FaUnitFactory, CODE)
from .corex import FaUnitEx, build_program
from .device import DEV, DEVICE
from .manager import AddressPool, new_address_pool
from .compiler import LogicSymbol, LogicWriter
from .tinystep import step_generate


class FaRfidUnit(FaUnitEx):
    def emit_main(self, code):
        with code.target('rfidsys_sbrt'):
            super().emit_main(code)
            
class RFID_BaseUnit(FaRfidUnit):
    pass
    
class RFID_패킷함수인수(FaUnit):
    식별자 = Variable('INT', 'd')
    요청번지 = Variable('INT', 'd')
    요청크기 = Variable('INT', 'd')
    통신BFP = Variable('DINT', 'd')
    데이터버퍼P = Variable('DINT', 'd')

    결과코드 = Variable('INT', 'd')
    정상완료 = Variable('BOOL', '결과코드.0')
    읽기결과 = Variable('BOOL', '결과코드.1')
    쓰기결과 = Variable('BOOL', '결과코드.2')
    식별자확인 = Variable('BOOL', '결과코드.E')
    예외발생 = Variable('BOOL', '결과코드.F')
    응답크기 = Variable('INT', 'd')
    예외코드 = Variable('INT', 'd')

class RFID_통신정보(FaUnit):
    정보크기 = 16
    할당P = Variable('DINT', 'd')
    요청상태 = Variable('INT', 'd')
    쓰기요청 = Variable('BOOL', '요청상태.0')
    해제완료 = Variable('BOOL', '요청상태.E')
    할당완료 = Variable('BOOL', '요청상태.F')
    요청코드 = Variable('INT', 'd')  # 0 읽기, 1 쓰기, 2 삭제
    요청번지 = Variable('INT', 'd')
    요청크기 = Variable('INT', 'd')
    연결종류 = Variable('INT', 'd')  # 0 232, 1 422/485, 10 이더넷
    연결대상 = Variable('DINT', 'd')  # 연결종류에 따라: 유닛번호/헤드번호, 타국주소(IP)
    데이터버퍼P = Variable('DINT', 'd')
    결과반환P = Variable('DINT', 'd')
    할당유닛번호 = Variable('INT', 'd')
    할당유닛번지 = Variable('DINT', 'd')


class RFID_MainSystem(FaRfidUnit):
    __pou_type__ = 'PROGRAM'

    모듈 = Variable('OBJECT')
    연결 = Variable('OBJECT')

    요청하기 = Variable('POINTER', 'p')
    요청하기_이더넷 = Variable('POINTER', 'p')
    읽기패킷만들기 = Variable('POINTER', 'p')
    쓰기패킷만들기 = Variable('POINTER', 'p')
    응답패킷검사하기 = Variable('POINTER', 'p')

    통신유닛표만들기 = Variable('POINTER', 'p')
    할당가능확인 = Variable('POINTER', 'p')
    통신유닛할당 = Variable('POINTER', 'p')
    통신유닛해제 = Variable('POINTER', 'p')

    데이터뒤집기 = Variable('POINTER', 'p')

    할당완료 = Variable('BOOL', 'd')

    통신유닛테이블 = None
    타국주소테이블 = None
    통신유닛수 = None
    설치비트셋 = None
    사용가능비트셋 = Variable('INT', 'd')
    사용중비트셋 = Variable('INT', 'd')
    회수비트셋 = Variable('INT', 'd')
    다음연결번호 = Variable('INT', 'd')
    타국주소 = Variable('DINT', 'd')
    # 찾은위치와 찾은개수는 연속돼야 한다.
    찾은위치 = Variable('INT', 'd')
    찾은개수 = Variable('INT', 'd')

    D0P = Variable('INT', 'd')
    데이터크기바이트 = Variable('INT', 'd')
    버퍼P = Variable('DINT', 'd')
    할당P = Variable('DINT', 'd')

    # 읽기 최대: 125 워드
    # 쓰기 최대: 113 워드
    # 최대 이상이면 3번 '잘못된 데이터 값' 에러가 돌아온다.
    # 필요한 패킷버퍼의 크기 - 258워드:
    #     이더넷이 사용하는 선두의 바이트 단위 패킷 길이 - 1워드
    #     꼭 필요한 모드버스 패킷 선두의 길이 - 6워드
    #     데이터의 길이 - 1워드 (실제 패킷에서는 바이트지만 처리중에 1워드 필요)
    #     데이터 - 250워드 (최대인 125 워드를 바이트로 풀었다가 합쳐야 하므로 두배 필요)
    
    패킷버퍼 = Variable('INT', 'd', 258)
    # 워드 경계에 맞지 않는 데이터를 바이트로 분리했다가 합치는 용도로도 사용하므로
    # 가장 긴 판넬 길이인 20에 앞/뒤로 공백이 추가될 수 있으므로 2 더 크게 잡았다.
    # 복사버퍼 = Variable('INT', 'd', 22)

    패킷함수인수 = FaUnitFactory(RFID_패킷함수인수)
    통신정보 = FaUnitFactory(RFID_통신정보)
    스캔타이머 = Variable('*INT', '사용자타이머.ScanTime_100ms')

    def __init__(self, conn_type='E71', module=0, conn_start=1, conn_count=1, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if conn_type == 'E71':
            self.모듈 = QJ71E71_모듈(module=module, conn_count=conn_count, parent=self)
        elif conn_type == 'CPU':
            self.모듈 = QnUDEH_모듈(module=0, conn_count=conn_count, parent=self)
        else:
            raise ValueError(f'연결 형식은 \'E71\' 혹은 \'CPU\'를 지정하십시요: {conn_type}이 아니라!')
        self._rfids = None
        self._new_pool('p', 200)
        test_ip = '192.168.1.200'
        test_ip_long = struct.unpack('>L', inet_aton(test_ip))[0]
        self.test_ip = f'%H{test_ip_long:08x}'

        self.연결: list[RFID_연결] = []
        self.replace('통신유닛테이블', Variable('DINT', 'd', conn_count))
        # self.replace('통신유닛주소표', Variable('DINT', 'd', conn_count))
        self.replace('타국주소테이블', Variable('DINT', 'd', conn_count))
        unitvars = self.__class__.vars
        #unitvars.append('연결')
        for i in range(conn_count):
            연결 = RFID_연결(self.모듈.연결[i], parent=self)
            name = f'연결{i + 1}'
            unitvars.append(name)
            setattr(self, name, 연결)
            self.연결.append(연결)
        self.replace('통신유닛수', Variable('*INT', f'%K{conn_count}'))
        self.replace('설치비트셋', Variable('*INT', f'%H{(1 << conn_count) - 1:04x}'))

    def add_rfidunit(self, rfidunit):
        assert isinstance(rfidunit, RFID_BaseUnit)
        if self._rfids is None:
            self._rfids = []
        self._rfids.append(rfidunit)

    def emit_시스템초기화(self, code):
        @inline
        def logic():
            if true:
                adrset, '%D200', D0P
        logic()

        @inline
        def 테스트_통신유닛할당해제():
            if p(m210):
                dmov, 1234,통신정보.연결대상
                call, 통신유닛할당
                dmov, 통신정보.할당P, d250
                'd-', 통신정보.할당P, D0P, 결과반환P
            if p(m211):
                dmov, 5678,통신정보.연결대상
                call, 통신유닛할당
                dmov, 통신정보.할당P, d250
                'd-', 통신정보.할당P, D0P, 결과반환P
            if p(m212):
                dmov, 1234,통신정보.연결대상
                dmov, 0, 통신정보.할당P
                call, 통신유닛해제, 0
            if p(m213):
                dmov, 5678,통신정보.연결대상
                dmov, 0, 통신정보.할당P
                call, 통신유닛해제, 0
            if p(m214):
                dmov, 0,통신정보.연결대상
                dmov, d250, 통신정보.할당P
                call, 통신유닛해제, 1
            if ['d=', 통신정보.할당P, 통신유닛테이블] and ['d=',통신정보.연결대상, 타국주소테이블] and 통신정보.해제완료 and 통신정보.할당완료 and ['d=', 결과반환P, 결과반환P]:
                pass
            if m210 and m211 and m212 and m213 and m214 and 사용중비트셋 == 회수비트셋:
                pass
        #테스트_통신유닛할당해제()

        #self.연결[0].emit_test(code)
        #self.get_rfids()[0].emit_test(code)

    def get_rfids(self) -> list[RFID_BaseUnit]:
        if self._rfids is not None:
            return self._rfids

        rfids = self._rfids = []
        for rfid in self.line.objs[0]:
            if isinstance(rfid, RFID_BaseUnit):
                rfids.append(rfid)
        return rfids

    @logic
    def emit_요청하기_서버루틴(self, code):
        ';*요청하기 서버루틴'
        요청하기
        if 통신정보.연결종류 == 10:
            cj, 요청하기_이더넷
        # 처리할 수 없는 연결종류
        if true:
            rst, 통신정보.할당완료
        ret,

    @logic
    def emit_요청하기_서버루틴_이더넷(self, code):
        ';*이더넷 요청하기 서버루틴'
        요청하기_이더넷
        if true:
            call, 통신유닛할당
        if 통신정보.할당완료:
            rst, 통신정보.쓰기요청
            if 통신정보.요청코드 == 1:
                set, 통신정보.쓰기요청
            bmov, 통신정보.할당P, ['@', 통신정보.할당P], 16
        ret,

    # 패킷은 빅-엔디안이고, PLC은 리틀-엔디안이므로
    # 워드의 경우 바이트를 뒤집어줘야 한다.
    # 일부 상수는 명령이 아니라 애초에 값 자체를 뒤집는다.

    @logic
    def emit_읽기패킷만들기_서버루틴_이더넷(self, code):
        ';*이더넷 읽기패킷 서버루틴'
        읽기패킷만들기
        if true:
            # 패킷버퍼[0]은 이더넷 모듈에 전달되는 패킷의 길이다.
            # RFID 패킷이 아니므로 뒤집으면 안된다.
            mov, 12, 패킷버퍼[0]  # 패킷 길이 바이트수 = 6+6

            # 식별자는 패킷을 구별하는데 사용한다.
            # 패킷의 일부이기는 하지만 값이 뭔지는 관계없으므로 뒤집지 않는다.
            mov, 패킷함수인수.식별자, 패킷버퍼[1]  # 식별자
            mov, 0, 패킷버퍼[2]  # 0 = 모드버스 프로토콜
            # 엔디안 차이를 감안 상수는 미리 뒤집었다.
            mov, '%H0600', 패킷버퍼[3]  # 필드길이 h0006
            mov, '%H03ff', 패킷버퍼[4]  # 유닛 식별자 hff / 펑션 코드 h03
            mov, 패킷함수인수.요청번지, 패킷버퍼[5]  # 읽을 번지
            mov, 패킷함수인수.요청크기, 패킷버퍼[6]  # 읽을 크기 워드수
            swap, 패킷버퍼[5]
            swap, 패킷버퍼[6]
            dmov, 패킷함수인수.통신BFP, 버퍼P
            bmov, 패킷버퍼, ['@', 버퍼P], 7
        ret,

    @logic
    def emit_쓰기패킷만들기_서버루틴_이더넷(self, code):
        ';*이더넷 쓰기패킷 서버루틴'
        쓰기패킷만들기
        if true:
            # 패킷의 바이트 단위 길이
            mov, 패킷함수인수.요청크기, 데이터크기바이트
            sfl, 데이터크기바이트, 1  # n = 쓸크기 * 2
            '+', 13, 데이터크기바이트, 패킷버퍼[0]  # 6+6+1+n

            # RFID 패킷 시작
            mov, 패킷함수인수.식별자, 패킷버퍼[1]
            mov, 0, 패킷버퍼[2]  # 0 = 모드버스 프로토콜
            '+', 7, 데이터크기바이트, 패킷버퍼[3]  # 필드길이 = 6+1+n
            swap, 패킷버퍼[3]
            mov, '%H10ff', 패킷버퍼[4]  # 유닛 식별자 hff / 펑션 코드 h10
            mov, 패킷함수인수.요청번지, 패킷버퍼[5]  # 쓸 번지
            mov, 패킷함수인수.요청크기, 패킷버퍼[6]  # 쓸 크기 워드수
            swap, 패킷버퍼[5]
            swap, 패킷버퍼[6]

            # 헤드부분을 통신BF로 옮긴다.
            dmov, 패킷함수인수.통신BFP, 버퍼P  # 통신BF
            bmov, 패킷버퍼, ['@', 버퍼P], 7
            'd+', 7, 버퍼P  # 데이터 위치로 P를 옮긴다.

            # 데이터의 바이트 크기를 한바이트로 먼저 기록해야 하므로
            # 이후의 데이터 모두가 한바이트 말리기 때문에
            # 그냥은 옮길 수 없고 전체를 바이트로 펼쳤다가 다시 합친다.
            mov, 데이터크기바이트, 패킷버퍼[7]  # 데이터의 바이트 단위 크기
            # 데이터는 이미 바이트로 풀려 있으므로 그대로 옮긴다.
            bmov, ['@', 패킷함수인수.데이터버퍼P], 패킷버퍼[8], 데이터크기바이트  # 바이트로 펼친다.
            inc, 데이터크기바이트
            btow, 패킷버퍼[7], ['@', 버퍼P], 데이터크기바이트  # 길이를 포함 다시 합친다.
        ret,

    @logic
    def emit_응답패킷검사하기_서버루틴_이더넷(self, code):
        ';*이더넷 응답패킷 검사하기 서버루틴'
        응답패킷검사하기
        # 통신BFP가 가리키는 내용을 패킷버퍼로 옮긴다.
        ';*통신BF를 패킷버퍼로 옮긴다.'
        if true:
            mov, 0, 패킷함수인수.결과코드
            # 응답의 첫 다섯워드를 먼저 읽는다.
            dmov, 패킷함수인수.통신BFP, 버퍼P
            bmov, ['@', 버퍼P], 패킷버퍼, 5

        ';*식별자 검사'
        if 패킷버퍼[1] == 패킷함수인수.식별자:
            out, 패킷함수인수.식별자확인

        ';*나머지 응답을 바이트로 펼친다'
        if 패킷함수인수.식별자확인:
            # 나머지 부분을 바이트로 펼쳐서 옮긴다.
            swap, 패킷버퍼[3]  # 필드길이
            '-', 패킷버퍼[3], 2, 데이터크기바이트  # 펑션코드와 유닛식별자는 뺀다.
            if 데이터크기바이트 > 251:
                mov, 251, 데이터크기바이트
            'd+', 5, 버퍼P  # 데이터 시작으로 P를 옮긴다.
            wtob, ['@', 버퍼P], 패킷버퍼[5], 데이터크기바이트

        ';*펑션코드 검사'
        ';*예외발생'
        if 패킷함수인수.식별자확인:
            if 패킷버퍼[4].F:  # 에러
                set, 패킷함수인수.예외발생
                # H01 잘못된 펑션
                # H02 잘못된 데이터 주소
                # H03 잘못된 데이터 값
                # H04 슬레이브 장치 실패 (슬레이브 없음)
                # H06 슬레이브 장치 사용 중
                mov, 0, 패킷함수인수.응답크기
                mov, 패킷버퍼[5], 패킷함수인수.예외코드
        ';*정상응답'
        if 패킷함수인수.식별자확인:
            if not 패킷버퍼[4].F:
                mov, 0, 패킷함수인수.예외코드
                # 읽기 결과를 데이터버퍼로 옮긴다.
                if 패킷버퍼[4] == '%H03ff':
                    set, 패킷함수인수.읽기결과
                    dec, 데이터크기바이트  # 첫 바이트는 길이다.
                    # if 데이터크기바이트 != 패킷버퍼[5]:  # 같아야 한다.
                    #     pass
                    mov, 데이터크기바이트, 패킷함수인수.응답크기
                    sfr, 패킷함수인수.응답크기, 1  # 워드크기로 바꾼다.
                    # 바이트로 풀린 그대로를 옮긴다.
                    bmov, 패킷버퍼[6], ['@', 패킷함수인수.데이터버퍼P], 데이터크기바이트
                if 패킷버퍼[4] == '%H10ff':
                    set, 패킷함수인수.쓰기결과
                    # if 데이터크기바이트 != 4:
                    #     pass
                    btow, 패킷버퍼[5], 패킷버퍼[5], 4
                    #swap, 패킷버퍼[5]  # 쓴번지
                    swap, 패킷버퍼[6]  # 쓴크기
                    mov, 패킷버퍼[6], 패킷함수인수.응답크기
        ret,

    def emit_통신유닛테이블만들기_서버루틴(self, code):
        def init_통신유닛테이블():
            w = LogicWriter()
            for i in range(len(self.연결)):
                w.write(f'\nadrset, 연결[{i}].요청정보.할당P, 통신유닛테이블[{i*2}]')
            code.logic(w.getvalue(), self)

        @inline
        def logic():
            통신유닛표만들기
            if true:
                init_통신유닛테이블()
            ret,
        logic()

    @logic
    def emit_할당가능확인_서버루틴(self, code):
        # 할당가능한 통신유닛이 있는지 확인
        #     설치비트셋: 설치된 연결의 수 만큼의 비트셋
        #     사용중비트셋: 현재 할당된 연결의 비트만 켜진 비트셋
        # 설치비트셋에서 사용중비트셋을 뺀 것이 사용가능비트셋이다.
        # XOR 연산이 이런 역할을 할 수 있다.
        #     회수비트셋: 해제된 연결의 비트만 켜진 비트셋
        # 바로 사용중비트셋을 끄지 않고, 회수비트셋을 둔 것은
        # 전체 연결을 차례대로 돌도록 하기 위한 것이다.
        # 바로바로 사용중비트셋을 끄면
        # 동시에 전체 연결이 사용되어야 할 상황이 아니라면
        # 몇몇 연결만 집중해서 사용하게 될 것이다.
        # 뭐 그런다고 소프트웨어인 해당연결이 달지는 않겠지만....
        # 아무튼 회수비트셋은 그런 이후로 도입된 것이다.
        ';*할당가능 통신유닛 확인'
        할당가능확인
        if true:
            mov, 설치비트셋, 사용가능비트셋
            wand, 사용가능비트셋, 사용중비트셋  # 사용가능하지 않은 사용중비트는 의미가 없으므로 제거한다.
            wxor, 사용중비트셋, 사용가능비트셋  # 사용중인 것을 뺀다.

            if 사용가능비트셋 == 0 and 회수비트셋 != 0:
                wand, 사용중비트셋, 회수비트셋  # 사용중이지 않은 회수비트는 의미가 없으므로 제거한다.
                wxor, 회수비트셋, 사용중비트셋  # 회수된 비트는 사용중에서 뺀다.
                mov, 0, 회수비트셋
        ret,

    @logic
    def emit_통신유닛할당_서버루틴(self, code):
        ';*통신유닛 할당'
        통신유닛할당
        if true:
            # 주소가 같은 할당이 이미 있다면 먼저 회수한다.
            # 새로운 할당은 다음번 요청 때 하게 된다.
            # 같은 주소가 다시 할당 요청되는 것은
            # 그 주소를 사용했던 유닛에 이상이 있을 가능성이 높다.
            # 따라서 할당된 통신유닛이 초기화되게 해야 한다.
            call, 통신유닛해제, 0
        if not 통신정보.해제완료:
            call, 할당가능확인
            if 사용가능비트셋 != 0:
                mov, 다음연결번호, 통신정보.할당유닛번호
                enco, 사용가능비트셋, 다음연결번호, 4  # 최상위 한 비트를 선택한다.
                bset, 사용중비트셋, 다음연결번호  # 사용중으로 바꾼다.
                brst, 회수비트셋, 다음연결번호
                mov, 다음연결번호, '%Z0'
                sfl, '%Z0', 1  # 테이블은 더블워드 간격이므로 *2
                dmov,통신정보.연결대상, 타국주소테이블['%Z0']
                call, 통신유닛표만들기
                dmov, 통신유닛테이블['%Z0'], 통신정보.할당P
                'd-', 통신정보.할당P, D0P, 통신정보.할당유닛번지
                call, 할당가능확인
                out, 통신정보.할당완료
        ret,

    @logic
    def emit_통신유닛해제_서버루틴(self, code):
        ';*통신유닛 해제'
        ';* FD0.0 해제기준'
        통신유닛해제
        if true:
            if '%FD0.0':
                call, 통신유닛표만들기
                dser, 통신정보.할당P, 통신유닛테이블, 찾은위치, 통신유닛수
            if not '%FD0.0':
                dser,통신정보.연결대상, 타국주소테이블, 찾은위치, 통신유닛수
            if 찾은개수 > 0:
                '-', 찾은위치, 1, '%Z0'
                bset, 회수비트셋, '%Z0'
                sfl, '%Z0', 1  # 테이블은 더블워드 간격이므로 * 2
                dmov, 0, 타국주소테이블['%Z0']
                dmov, 0, ['@', 통신유닛테이블['%Z0']]
                call, 할당가능확인
                out, 통신정보.해제완료
            rst, 통신정보.할당완료
            dmov, 0, 통신정보.할당P
        ret,

    @logic
    def emit_데이터뒤집기_서버루틴(self, code):
        ';*데이터 뒤집기 서버루틴'
        데이터뒤집기
        if true:
            dmov, 통신정보.데이터버퍼P, 버퍼P
        'for', 통신정보.요청크기
        if true:
            swap, ['@', 버퍼P]
            dinc, 버퍼P
        next,
        ret,

    def emit_control(self, code):
        self.emit_시스템초기화(code)
        for rfid in self.get_rfids():
            rfid.emit_control(code)
        for c in self.연결:
            c.emit_control(code)
        self.모듈.emit_control(code)

    def emit_subroutine(self, code):
        self.emit_요청하기_서버루틴(code)
        self.emit_요청하기_서버루틴_이더넷(code)
        self.emit_읽기패킷만들기_서버루틴_이더넷(code)
        self.emit_쓰기패킷만들기_서버루틴_이더넷(code)
        self.emit_응답패킷검사하기_서버루틴_이더넷(code)

        self.emit_통신유닛테이블만들기_서버루틴(code)
        self.emit_할당가능확인_서버루틴(code)
        self.emit_통신유닛할당_서버루틴(code)
        self.emit_통신유닛해제_서버루틴(code)

        self.emit_데이터뒤집기_서버루틴(code)

        for rfid in self.get_rfids():
            rfid.emit_subroutine(code)
        for c in self.연결:
            c.emit_subroutine(code)
        self.모듈.emit_subroutine(code)

    def EMIT(self, code: CODE):
        self.emit_시스템초기화(code)

        with code.subroutine():
            self.emit_요청하기_서버루틴(code)
            self.emit_요청하기_서버루틴_이더넷(code)
            self.emit_읽기패킷만들기_서버루틴_이더넷(code)
            self.emit_쓰기패킷만들기_서버루틴_이더넷(code)
            self.emit_응답패킷검사하기_서버루틴_이더넷(code)

            self.emit_통신유닛테이블만들기_서버루틴(code)
            self.emit_할당가능확인_서버루틴(code)
            self.emit_통신유닛할당_서버루틴(code)
            self.emit_통신유닛해제_서버루틴(code)

            self.emit_데이터뒤집기_서버루틴(code)

        for rfid in self.get_rfids():
            rfid.EMIT(code)
        for c in self.연결:
            c.EMIT(code)
        self.모듈.EMIT(code)


@step_generate
class RFID_연결(FaRfidUnit):
    ''' 한번에 처리할 수 없는 요청을 자동으로 분할해서 처리한다.
    '''
    요청정보 = FaUnitFactory(RFID_통신정보)

    할당확인 = Variable('BOOL', 'd')
    열린상태 = Variable('BOOL', 'd')
    이상응답 = Variable('BOOL', 'd')
    범위초과 = Variable('BOOL', 'd')
    다음있음 = Variable('BOOL', 'd')
    열기닫기이상 = Variable('BOOL', 'd')

    식별자 = Variable('INT', 'd')
    결과코드 = Variable('INT', 'd')
    결과정상완료 = Variable('BOOL', '결과코드.0')
    결과통신이상 = Variable('BOOL', '결과코드.1')
    결과RFID이상 = Variable('BOOL', '결과코드.2')
    결과열기이상 = Variable('BOOL', '결과코드.8')
    결과닫기이상 = Variable('BOOL', '결과코드.9')
    결과송신이상 = Variable('BOOL', '결과코드.A')
    결과수신이상 = Variable('BOOL', '결과코드.B')
    에러코드 = Variable('INT', 'd')
    다음번지 = Variable('INT', 'd')
    다음크기 = Variable('INT', 'd')
    다음데이터P = Variable('DINT', 'd')
    시간초과타이머 = Variable('INT', 'd')

    통신스텝루틴 = Variable('POINTER', 'p')

    패킷함수인수 = Variable('*OBJECT', 'RFIDPool.패킷함수인수')
    통신정보 = Variable('*OBJECT', 'RFIDPool.통신정보')

    def __init__(self, 물리연결, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.연결 = 물리연결
        self.읽기최대 = 125
        self.읽기최대바이트 = self.읽기최대 * 2
        self.쓰기최대 = 113
        self.쓰기최대바이트 = self.쓰기최대 * 2

    def emit_할당확인(self, code):
        @inline
        def logic():
            # 할당P에 기록된 값과 할당P 자신의 주소가 같아야 한다.
            if true:
                adrset, 요청정보.할당P, 할당P
                if ['d=', 할당P, 요청정보.할당P]:
                    out, 할당확인
            # 할당이 되지 않았으면 스텝을 진행하지 않는다.
            if not 할당확인:
                step_clear()
            step_running()
            # 할당되었으면 스텝을 시작한다.
            if 할당확인 and not step_running:
                mov, 0, 결과코드
                dmov, 요청정보.연결대상, 연결.타국주소
                set, 통신스텝_연결확인
            if step_running:
                call, 통신스텝루틴
                if i():
                    callp, 통신스텝루틴
                    # rst 코드가 실행되기를 기대했는데
                    # 모든 조건이 false로 평가되기 때문에
                    # 딱 코일을 끄는 용도다. 코일이 없으니 굳이 호출할 이유가 없다.
                    #fcallp, 통신스텝루틴
        logic()

    @logic
    def step_통신스텝_연결확인(self, code):
        if thisstep:
            if 연결.열기완료신호 or 연결.열기요구신호:
                out, 열린상태
                if not 연결.닫기명령중:
                    set, 연결.닫기명령
            if not 열린상태:
                step_goto()

    @logic
    def step_통신스텝_연결하기(self, code):
        if thisstep:
            if not 연결.열기명령중:
                set, 연결.열기명령
            if 연결.열기완료:
                if 연결.열기이상:
                    set, 결과열기이상
                    step_goto(통신스텝_통신이상)
                if not 연결.열기이상:
                    step_goto()

    @logic
    def step_통신스텝_요청확인(self, code):
        if thisstep:
            if not 요청정보.쓰기요청:
                step_goto(통신스텝_읽기시작)
            if 요청정보.쓰기요청:
                step_goto(통신스텝_쓰기시작)

    @logic
    def step_통신스텝_읽기시작(self, code):
        if thisstep:
            if 요청정보.요청크기 > 읽기최대:
                '+', 요청정보.요청번지, 읽기최대, 다음번지
                '-', 요청정보.요청크기, 읽기최대, 다음크기
                mov, 읽기최대, 요청정보.요청크기
                # 데이터P는 바이트단위이므로 2배로 해야 한다.
                'd+', 요청정보.데이터버퍼P, 읽기최대바이트, 다음데이터P
                out, 범위초과
            if not 범위초과:
                mov, 0, 다음크기
            step_goto()

    @logic
    def step_통신스텝_읽기패킷(self, code):
        if thisstep:
            inc, 식별자  # 패킷을 만들 때마다 식별자를 바꾼다.
            mov, 식별자, 패킷함수인수.식별자
            mov, 요청정보.요청번지, 패킷함수인수.요청번지
            mov, 요청정보.요청크기, 패킷함수인수.요청크기
            adrset, 연결.통신BF, 패킷함수인수.통신BFP
            call, RFIDPool.읽기패킷만들기
            step_goto(통신스텝_송신하기)

    @logic
    def step_통신스텝_쓰기시작(self, code):
        if thisstep:
            if 요청정보.요청크기 > 쓰기최대:
                '+', 요청정보.요청번지, 쓰기최대, 다음번지
                '-', 요청정보.요청크기, 쓰기최대, 다음크기
                mov, 쓰기최대, 요청정보.요청크기
                # 데이터P는 바이트단위이므로 2배로 해야 한다.
                'd+', 요청정보.데이터버퍼P, 쓰기최대바이트, 다음데이터P
                out, 범위초과
            if not 범위초과:
                mov, 0, 다음크기
            step_goto()

    @logic
    def step_통신스텝_쓰기패킷(self, code):
        if thisstep:
            inc, 식별자  # 패킷을 만들 때마다 식별자를 바꾼다.
            mov, 식별자, 패킷함수인수.식별자
            mov, 요청정보.요청번지, 패킷함수인수.요청번지
            mov, 요청정보.요청크기, 패킷함수인수.요청크기
            adrset, 연결.통신BF, 패킷함수인수.통신BFP
            dmov, 요청정보.데이터버퍼P, 패킷함수인수.데이터버퍼P
            call, RFIDPool.쓰기패킷만들기
            step_goto(통신스텝_송신하기)

    @logic
    def step_통신스텝_송신하기(self, code):
        if thisstep:
            if not 연결.열기완료신호:
                # 중간에 끊어진 경우에 대응한다.
                set, 결과열기이상
                set, 결과송신이상
                step_goto(통신스텝_통신이상)
            if 연결.열기완료신호:
                if not 연결.송신명령중:
                    set, 연결.송신명령
                if 연결.송신완료:
                    if 연결.송신이상:
                        set, 결과송신이상
                        rst, thisstep
                        set, 통신스텝_통신이상
                    if not 연결.송신이상:
                        rst, 시간초과타이머
                        step_goto()

    @logic
    def step_통신스텝_수신하기(self, code):
        if thisstep:
            if not 연결.열기완료신호:
                # 중간에 끊어진 경우에 대응한다.
                set, 결과열기이상
                set, 결과수신이상
                step_goto(통신스텝_통신이상)
            if 연결.열기완료신호:
                if not 연결.수신명령중:
                    set, 연결.수신명령
                if 연결.수신완료:
                    if 연결.수신이상:
                        set, 결과수신이상
                        step_goto(통신스텝_통신이상)
                    if not 연결.수신이상:
                        step_goto()
                if not 연결.수신완료:
                    '+', 스캔타이머, 시간초과타이머
                    if 시간초과타이머 > 15:
                        rst, 연결.수신명령
                        if not 요청정보.쓰기요청:
                            step_goto(통신스텝_읽기패킷)
                        if 요청정보.쓰기요청:
                            step_goto(통신스텝_쓰기패킷)

    @logic
    def step_통신스텝_패킷분석(self, code):
        if thisstep:
            mov, 식별자, 패킷함수인수.식별자
            dmov, 요청정보.데이터버퍼P, 패킷함수인수.데이터버퍼P
            adrset, 연결.통신BF, 패킷함수인수.통신BFP
            call, RFIDPool.응답패킷검사하기
            if not 패킷함수인수.식별자확인:
                # 식별자가 다르면 다시 수신한다.
                step_goto(통신스텝_수신하기)
            if 패킷함수인수.식별자확인:
                if 패킷함수인수.예외발생:
                    step_goto(통신스텝_RFID이상)
                if not 패킷함수인수.예외발생:
                    if 다음크기 > 0:
                        mov, 다음번지, 요청정보.요청번지
                        mov, 다음크기, 요청정보.요청크기
                        mov, 다음데이터P, 요청정보.데이터버퍼P
                        if 패킷함수인수.읽기결과:
                            step_goto(통신스텝_읽기시작)
                        if 패킷함수인수.쓰기결과:
                            step_goto(통신스텝_쓰기시작)
                        out, 다음있음
                    if not 다음있음:
                        step_goto()

    @logic
    def step_통신스텝_연결끊기(self, code):
        if thisstep:
            if not 연결.닫기명령중:
                set, 연결.닫기명령
            if 연결.닫기완료:
                if 연결.닫기이상:
                    set, 결과닫기이상
                    step_goto(통신스텝_통신이상)
                if not 연결.닫기이상:
                    set, 결과정상완료
                    mov, 0, 에러코드
                    step_goto(통신스텝_결과반환)

    @logic
    def step_통신스텝_통신이상(self, code):
        if thisstep:
            set, 결과통신이상
            mov, 연결.에러코드, 에러코드
            if 결과열기이상 or 결과닫기이상:
                step_goto(통신스텝_결과반환)
                out, 열기닫기이상
            if not 열기닫기이상:
                step_goto(통신스텝_연결끊기)

    @logic
    def step_통신스텝_RFID이상(self, code):
        if thisstep:
            set, 결과RFID이상
            mov, 패킷함수인수.예외코드, 에러코드
            step_goto(통신스텝_연결끊기)

    @logic
    def step_통신스텝_결과반환(self, code):
        if thisstep:
            # TODO: 데이터 교차의 원인이 맞는지 확인이 필요하다.
            #bmov, 요청정보.할당P, 통신정보.할당P, 16
            adrset, 요청정보.할당P, 통신정보.할당P
            call, RFIDPool.통신유닛해제, 1
            dmov, 0, 요청정보.할당P
            dmov, 결과코드, ['@', 요청정보.결과반환P]
            step_goto()

    def emit_control(self, code):
        self.emit_statement(code)
        @inline
        def logic():
            할당확인()
        logic()

    def emit_subroutine(self, code):
        self.emit_statement(code, '- 통신스텝 서버루틴')
        @inline
        def logic():
            통신스텝루틴
            step_control()
            ret,
        logic()

    def emit_test(self, code):
        테스트결과코드 = DEVICE('D398')
        테스트에러코드 = DEVICE('D399')
        테스트버퍼 = DEVICE('D400')

        @inline
        def 테스트_통신유닛동작():
            if p(m200):
                rst, 요청정보.쓰기요청  # 쓰기가 아니면 읽기다.
                mov, 0, 요청정보.요청번지
                mov, 4, 요청정보.요청크기
                set, m209
            if p(m201):
                dmov, 0, 요청정보.할당P
                fmov, 0, 테스트버퍼, 400
            if p(m202):
                set, 요청정보.쓰기요청  # 쓰기가 아니면 읽기다.
                mov, 0, 요청정보.요청번지
                mov, 4, 요청정보.요청크기
                '$mov', '$12345678', 테스트버퍼
                wtob, 테스트버퍼, 테스트버퍼, 8
                set, m209
            if p(m203):
                set, 요청정보.쓰기요청  # 쓰기가 아니면 읽기다.
                mov, 0, 요청정보.요청번지
                mov, 4, 요청정보.요청크기
                '$mov', '$87654321', 테스트버퍼
                wtob, 테스트버퍼, 테스트버퍼, 8
                set, m209
            if p(m204):
                rst, 요청정보.쓰기요청  # 쓰기가 아니면 읽기다.
                mov, 0, 요청정보.요청번지
                mov, 200, 요청정보.요청크기
                set, m209
            if p(m205):
                set, 요청정보.쓰기요청  # 쓰기가 아니면 읽기다.
                mov, 0, 요청정보.요청번지
                mov, 200, 요청정보.요청크기
                '$mov', '$over', 테스트버퍼[226]  # 쓰기최대 113
                wtob, 테스트버퍼[226], 테스트버퍼[226], 4
                set, m209
            if m209:
                dmov, test_ip, 요청정보.연결대상
                adrset, 테스트버퍼, 요청정보.데이터버퍼P
                adrset, 테스트결과코드, 요청정보.결과반환P
                # 이렇게 해야 자신이 할당되었음을 인식한다.
                adrset, 요청정보.할당P, 요청정보.할당P
                rst, m209
            ';* m200 읽기'
            ';* m201 버퍼지우기'
            ';* m202 쓰기1'
            ';* m203 쓰기2'
            ';* m204 많이 읽기'
            ';* m205 많이 쓰기'
            if m200 and m201 and m202 and m203 and m204 and m205:
                pass
            if RFIDPool.사용중비트셋 == RFIDPool.회수비트셋 and 결과코드 == 에러코드:
                pass
            if ['d=', '%H00320031', 테스트버퍼]:  # 12
                out, m210
            if ['d=', '%H00370038', 테스트버퍼]:  # 87
                out, m211
            if ['d=', '%H0076006f', 테스트버퍼[226]]:  # ov
                out, m212
        테스트_통신유닛동작()


class QnUDEH_모듈(FaRfidUnit):
    def __init__(self, *args, module=0, conn_start=1, conn_count=1, **kwargs):
        super().__init__(*args, **kwargs)
        unitvars = self.__class__.vars
        self.연결 = []
        for i in range(conn_count):
            컨넥션번호 = conn_start + i
            연결 = QnUDEH_연결(self, 컨넥션번호)
            name = f'연결{컨넥션번호}'
            연결.name = name
            unitvars.append(name)
            #self.replace(name, 연결)
            setattr(self, name, 연결)
            self.연결.append(연결)

    def emit_control(self, code):
        self.emit_statement(code)

        for c in self.연결:
            c.emit_control(code)

    def emit_subroutine(self, code):
        for c in self.연결:
            c.emit_subroutine(code)


class QnUDEH_연결(FaRfidUnit):
    """ QCPU의 내장 이더넷 연결

        열기, 닫기, 송신, 수신의 네가지 기능을 구현하고 있다.
        이 유닛은 연결 그 자체만을 구현할 뿐,
        무엇을 보낼지, 받은 데이터를 어떻게 할지 등에는 관여하지 않는다.
        심지어 송/수신 버퍼도 외부에서 제공해 줘야 한다.
    """
    열기완료신호 = Variable('BOOL', 'SD1282.0')
    열기요구신호 = Variable('BOOL', 'SD1284.0')
    수신상태신호 = Variable('BOOL', 'SD1286.0')
    # 통신선이 연결되었는지에 대한 상태, 모든 연결에 공통이다.
    접속상태신호 = Variable('BOOL', 'SD1288.A')

    열기명령 = Variable('BOOL', 'd')
    열기명령중 = Variable('BOOL', 'd')
    열기완료 = Variable('BOOL', 'd')
    열기이상 = Variable('BOOL', 'd')

    닫기명령 = Variable('BOOL', 'd')
    닫기명령중 = Variable('BOOL', 'd')
    닫기완료 = Variable('BOOL', 'd')
    닫기이상 = Variable('BOOL', 'd')

    송신명령 = Variable('BOOL', 'd')
    송신명령중 = Variable('BOOL', 'd')
    송신완료 = Variable('BOOL', 'd')
    송신이상 = Variable('BOOL', 'd')

    수신명령 = Variable('BOOL', 'd')
    수신명령중 = Variable('BOOL', 'd')
    수신완료 = Variable('BOOL', 'd')
    수신이상 = Variable('BOOL', 'd')

    열기제어Data = Variable('INT', 'd')
    열기에러코드 = Variable('INT', 'd')
    열기방식 = Variable('INT', 'd')
    자국포트 = Variable('INT', 'd')
    타국주소 = Variable('DINT', 'd')
    타국포트 = Variable('INT', 'd')
    #타국주소 = Variable('INT', 'd', 3)
    타국주소 = Variable('INT', 'd', 2)
    닫기제어D = Variable('INT', 'd')
    닫기에러코드 = Variable('INT', 'd')
    송신제어데이터 = Variable('INT', 'd')
    송신에러코드 = Variable('INT', 'd')
    수신제어데이터 = Variable('INT', 'd')
    수신에러코드 = Variable('INT', 'd')

    포트순번 = Variable('INT', 'd')
    에러코드 = Variable('INT', 'd')
    통신BF = Variable('INT', 'd', 200)

    열기닫기송신수신 = Variable('POINTER', 'p')
    
    #열기지연시간1= Variable('BOOL', 'T70')
    #닫기지연시간1= Variable('BOOL', 'T71')
    #
    #열기지연시간2= Variable('BOOL', 'T72')
    #닫기지연시간2= Variable('BOOL', 'T73')
    

    def __init__(self, 모듈, 컨넥션번호, 종류='TCP', *args, **kwargs):
        super().__init__(*args, parent=모듈, **kwargs)
        self.모듈 = 모듈
        if not (1 <= 컨넥션번호 <= 16):
            raise ValueError(f'1-16 범위여야 합니다: {컨넥션번호}')
        self.컨넥션번호 = 컨넥션번호
        port_no = 0x8000 + (컨넥션번호 - 1) * 0x100
        self.기준포트번호 = f'%H{port_no:04x}'
        self.종류 = 종류
        self.set_connection(컨넥션번호)

    def _update_variable(self, name, value):
        variable = getattr(self.__class__, name)
        setattr(self, name, Variable(variable.type, value))

    def _update_connection_variable(self, name, 컨넥션번호):
        variable = getattr(self.__class__, name)
        value = str(DEVICE(variable.expr) + (컨넥션번호 - 1))
        setattr(self, name, Variable(variable.type, value))

    def set_connection(self, 컨넥션번호):
        self._update_connection_variable('열기완료신호', 컨넥션번호)
        self._update_connection_variable('열기요구신호', 컨넥션번호)
        self._update_connection_variable('수신상태신호', 컨넥션번호)

    def emit_열기(self, code):
        @inline
        def logic():
            ';*열기'
            if 열기완료신호:
                rst, 열기명령
            if not 열기명령:
                rst, 열기명령중
            if not 열기완료:
                rst, 열기이상
            if 열기명령 and not 열기명령중 and 접속상태신호:
                # 0이면 파라메터에 설정하는 방식이고,
                # H8000이면 직접 지정하는 방식이다.
                mov, '%H8000', 열기제어Data
                # ① b8 통신 방식(프로토콜)
                #     0: TCP/IP
                #     1: UDP/IP
                # ② b9 소켓 통신 기능의 순서 유무
                #     1: 무수순(고정)
                # ③ b14 오픈 방법
                #     00: Active 오픈 또는 UDP/IP
                #     10: Unpassive 오픈
                #     11: Fullpassive 오픈
                mov, '%H0200', 열기방식  # Active 무수순 TCP
                # 같은 대상에 다시 연결할 때는 그냥은 8초을 기다려야 한다.
                # RFID는 연결하고 끊고를 반복하기 때문에 이러면 곤란하다.
                # 해결책은 자국포트를 매번 바꾸는 것이다.
                # 기준포트에 포트순번의 하위바이트를 더해서 자국포트로 사용한다.
                # 따라서 연결당 256개의 포트가 할당되어야 한다.
                # 포트순번은 연결을 닫을 때마다 1씩 증가시킨다.
                mov, 포트순번, '%Z0'
                wand, '%H00ff', '%Z0'
                '+', 기준포트번호, '%Z0', 자국포트
                #dmov, test_ip, 타국주소
                dmov, 타국주소, 타국주소
                mov, 502, 타국포트
                # fmov, '%Hffff', 타국주소, 3
                'S.SOCOPEN', '$U0', 컨넥션번호, 열기제어Data, 열기완료
                set, 열기명령중
            if 열기완료:
                rst, 열기명령
                if 열기이상:
                    mov, 열기에러코드, 에러코드
        logic()

    def emit_닫기(self, code):
        @inline
        def logic():
            ';*닫기'
            if not 열기완료신호 and not 열기요구신호:
                rst, 닫기명령
            if not 닫기명령:
                rst, 닫기명령중
            if not 닫기완료:
                rst, 닫기이상
            if 닫기명령 and not 닫기명령중:
                'S.SOCCLOSE', '$U0', 컨넥션번호, 닫기제어D, 닫기완료
                set, 닫기명령중
            if 닫기완료:
                inc, 포트순번
                rst, 닫기명령
                if 닫기이상:
                    mov, 닫기에러코드, 에러코드
        logic()

    def emit_송신(self, code):
        @inline
        def logic():
            ';*송신'
            if not 열기완료신호:
                rst, 송신명령
            if not 송신명령:
                rst, 송신명령중
            if not 송신완료:
                rst, 송신이상
            if 송신명령 and not 송신명령중:
                'S.SOCSND', '$U0', 컨넥션번호, 송신제어데이터, 통신BF, 송신완료
                set, 송신명령중
            if 송신완료:
                rst, 송신명령
                if 송신이상:
                    mov, 송신에러코드, 에러코드
        logic()

    def emit_수신(self, code):
        @inline
        def logic():
            ';*수신'
            if not 열기완료신호:
                rst, 수신명령
            if not 수신명령:
                rst, 수신명령중
            if not 수신완료:
                rst, 수신이상
            if 수신명령 and not 수신명령중 and 수신상태신호:
                'S.SOCRCV', '$U0', 컨넥션번호, 수신제어데이터, 통신BF, 수신완료
                set, 수신명령중
            if 수신완료:
                rst, 수신명령
                if 수신이상:
                    mov, 수신에러코드, 에러코드
        logic()

    def emit_control(self, code):
        self.emit_statement(code)
        @inline
        def logic():
            if f(열기완료신호):
                set, 닫기명령
            #if 열기명령:out(열기지연시간1, 20)
            #if 닫기명령:out(닫기지연시간1, 20)
            #if 열기지연시간1:rst(열기명령)
            #if 닫기지연시간1:rst(닫기명령)
            if (        not 열기명령 and not 열기명령중
                    and not 닫기명령 and not 닫기명령중
                    and not 송신명령 and not 송신명령중
                    and not 수신명령 and not 수신명령중):
                callp, 열기닫기송신수신
                #fcallp, 열기닫기송신수신
                if i():
                    call, 열기닫기송신수신
        logic()
        

        
        #if isinstance(self, RFIDPool.모듈.연결2):
        #    @inline
        #    def logic():
        #        if f(열기완료신호):
        #            set, 닫기명령
        #        if 열기명령:out(열기지연시간2, 20)
        #        if 닫기명령:out(닫기지연시간2, 20)
        #        if 열기지연시간2:rst(열기명령)
        #        if 닫기지연시간2:rst(닫기명령)
        #        if (        not 열기명령 and not 열기명령중
        #                and not 닫기명령 and not 닫기명령중
        #                and not 송신명령 and not 송신명령중
        #                and not 수신명령 and not 수신명령중):
        #            callp, 열기닫기송신수신
        #            #fcallp, 열기닫기송신수신
        #            if i():
        #                call, 열기닫기송신수신
        #    logic()
        
        
        
        
        # self.emit_monitoring(code)

    def emit_subroutine(self, code):
        self.emit_statement(code, '- 서버루틴')
        @inline
        def logic():
            열기닫기송신수신
            열기()
            닫기()
            송신()
            수신()
            ret,
        logic()

    @logic
    def emit_monitoring(self, code):
        if 열기완료신호 and 열기요구신호 and 수신상태신호 and 접속상태신호 and 에러코드 == 자국포트:
            pass
        if 열기명령 and 열기명령중 and 닫기명령 and 닫기명령중 and 송신명령 and 송신명령중 and 수신명령 and 수신명령중:
            pass


class QJ71E71_모듈(FaUnitEx):
    _열기완료신호 = Variable('INT', '%U0,%G0')
    _열기요구신호 = Variable('INT', '%U0,%G0')
    _수신상태신호 = Variable('INT', '%U0,%G0')
    _접속상태신호 = Variable('INT', '%X0')

    열기완료신호 = Variable('INT', 'd')
    열기요구신호 = Variable('INT', 'd')
    수신상태신호 = Variable('INT', 'd')
    접속상태신호 = Variable('BOOL', 'd')

    초기화완료 = Variable('BOOL', 'd')
    사용가능유닛없음 = Variable('BOOL', 'd')
    통신유닛할당완료 = Variable('BOOL', 'd')

    # D0P = Variable('DINT', 'd')
    # 임시P = Variable('DINT', 'd')
    # 복사버퍼 = Variable('INT', 'd', 10)

    def __init__(self, *args, module=0, conn_start=1, conn_count=1, **kwargs):
        super().__init__(*args, **kwargs)
        self.module = module
        self.모듈번호 = f'$U{self.module:X}'
        Uxx = f'%U{self.module:02X}'
        self.replace('_열기완료신호', f'{Uxx},%G20480')
        self.replace('_열기요구신호', f'{Uxx},%G20482')
        self.replace('_수신상태신호', f'{Uxx},%G20485')
        io = module * 0x10
        self.replace('_접속상태신호', f'%X{io + 0x19:04X}')
        ip = '192.168.1.200'
        _ip = struct.unpack('>L', inet_aton(ip))[0]
        self.test_ip = f'%H{_ip:08x}'

        self.연결 = []
        unitvars = self.__class__.vars  # pylint: disable=no-member
        for i in range(conn_count):
            컨넥션번호 = conn_start + i * 2
            연결 = QJ71E71_연결(self, 컨넥션번호)
            name = f'연결{컨넥션번호}'
            연결.name = name
            unitvars.append(name)
            #self.replace(name, 연결)
            setattr(self, name, 연결)
            self.연결.append(연결)

    @logic
    def emit_모듈정보복사(self, code):
        if true:
            mov, _열기완료신호, 열기완료신호
            mov, _열기요구신호, 열기요구신호
            mov, _수신상태신호, 수신상태신호
        if _접속상태신호:
            out, 접속상태신호

    def emit_control(self, code):
        self.emit_statement(code)
        self.emit_모듈정보복사(code)

        for c in self.연결:
            c.emit_control(code)

    def emit_subroutine(self, code):
        for c in self.연결:
            c.emit_subroutine(code)


class QJ71E71_연결(FaUnitEx):
    열기완료신호 = Variable('BOOL', '모듈.열기완료신호.0')
    열기요구신호 = Variable('BOOL', '모듈.열기요구신호.0')
    수신상태신호 = Variable('BOOL', '모듈.수신상태신호.0')
    접속상태신호 = Variable('*BOOL', '모듈.접속상태신호')

    열기명령 = Variable('BOOL', 'd')
    열기명령중 = Variable('BOOL', 'd')
    열기완료 = Variable('BOOL', 'd')
    열기이상 = Variable('BOOL', 'd')

    닫기명령 = Variable('BOOL', 'd')
    닫기명령중 = Variable('BOOL', 'd')
    닫기완료 = Variable('BOOL', 'd')
    닫기이상 = Variable('BOOL', 'd')

    송신명령 = Variable('BOOL', 'd')
    송신명령중 = Variable('BOOL', 'd')
    송신완료 = Variable('BOOL', 'd')
    송신이상 = Variable('BOOL', 'd')

    수신명령 = Variable('BOOL', 'd')
    수신명령중 = Variable('BOOL', 'd')
    수신완료 = Variable('BOOL', 'd')
    수신이상 = Variable('BOOL', 'd')

    열기제어Data = Variable('INT', 'd')
    열기에러코드 = Variable('INT', 'd')
    열기방식 = Variable('INT', 'd')
    자국포트 = Variable('INT', 'd')
    타국주소 = Variable('DINT', 'd')
    타국포트 = Variable('INT', 'd')
    #타국주소 = Variable('INT', 'd', 3)
    타국물리주소 = Variable('INT', 'd', 3)
    닫기제어D = Variable('INT', 'd')
    닫기에러코드 = Variable('INT', 'd')
    송신제어데이터 = Variable('INT', 'd')
    송신에러코드 = Variable('INT', 'd')
    수신제어데이터 = Variable('INT', 'd')
    수신에러코드 = Variable('INT', 'd')

    포트순번 = Variable('INT', 'd')
    에러코드 = Variable('INT', 'd')
    통신BF = Variable('INT', 'd', 200)

    열기닫기송신수신 = Variable('POINTER', 'p')

    def __init__(self, 모듈, 컨넥션번호, 종류='TCP', *args, **kwargs):
        super().__init__(*args, parent=모듈, **kwargs)
        self.모듈 = 모듈
        if not (1 <= 컨넥션번호 <= 16):
            raise ValueError(f'1-16 범위여야 합니다: {컨넥션번호}')
        self.컨넥션번호 = 컨넥션번호
        port_no = 0x8000 + (컨넥션번호 - 1) * 0x100
        self.기준포트번호 = f'%H{port_no:04x}'
        self.종류 = 종류
        self._컨넥션별_값_고치기(컨넥션번호)

    def _신호변수_비트번호_고치기(self, name, 비트번호):
        # 끝에서 두자리를 떼내고, 새 비트번호를 붙인다.
        variable = getattr(self.__class__, name)
        newvalue = f'{variable.expr[:-2]}.{비트번호:X}'
        # 클래스 변수는 모든 인스턴스에서 공유되므로
        # 값을 고친 변수는 클래스가 아니라 객체 변수로 새로 등록한다.
        self.replace(name, newvalue)

    def _컨넥션별_값_고치기(self, 컨넥션번호):
        비트번호 = 컨넥션번호 - 1
        self._신호변수_비트번호_고치기('열기완료신호', 비트번호)
        self._신호변수_비트번호_고치기('열기요구신호', 비트번호)
        self._신호변수_비트번호_고치기('수신상태신호', 비트번호)

    def emit_열기(self, code):
        @inline
        def logic(컨넥션번호):
            ';*열기'
            if 열기완료신호:
                rst, 열기명령
            if not 열기명령:
                rst, 열기명령중
            if not 열기완료:
                rst, 열기이상
            if 열기명령 and not 열기명령중 and 접속상태신호:
                # 0이면 파라메터에 설정하는 방식이고,
                # H8000이면 직접 지정하는 방식이다.
                mov, '%H8000', 열기제어Data
                # ① b0 고정 버퍼 사용 용도
                #     0: 송신용 또는 고정 버퍼 교신을 하지 않는다.
                #     1: 수신용
                # ② b1 교신 상대 생존확인
                #     0: 생존확인하지 않는다.
                #     1: 생존확인한다.
                # ③ b7 페어링 오픈
                #     0: 페어링 오픈하지 않는다.
                #     1: 페어링 오픈한다.
                # ④ b8 통신 방식(프로토콜)
                #     0: TCP/IP
                #     1: UDP/IP
                # ⑤ b9 고정 버퍼 교신의 수순 유무
                #     0: 수순
                #     1: 무수순
                # ⑥ b13 고정 버퍼 교신의 데이터 수신시 인터럽트 발행
                #     0: 인터럽트를 발행하지 않는다.
                #     1: 인터럽트를 발행한다.
                # ⑦ b14 오픈 방법
                #     00: Active 오픈 또는 UDP/IP
                #     10: Unpassive 오픈
                #     11: Fullpassive 오픈
                mov, '%H0283', 열기방식  # Active 무수순 TCP 페어링 생존확인 수신용
                # 같은 대상에 다시 연결할 때는 그냥은 8초을 기다려야 한다.
                # RFID는 연결하고 끊고를 반복하기 때문에 이러면 곤란하다.
                # 해결책은 자국포트를 매번 바꾸는 것이다.
                # 기준포트에 포트순번의 하위바이트를 더해서 자국포트로 사용한다.
                # 따라서 연결당 256개의 포트가 할당되어야 한다.
                # 포트순번은 연결을 닫을 때마다 1씩 증가시킨다.
                mov, 포트순번, '%Z0'
                wand, '%H00ff', '%Z0'
                '+', 기준포트번호, '%Z0', 자국포트
                #dmov, test_ip, 타국주소
                dmov, 타국주소, 타국주소
                # 502 포트를 사용하면 C1AF 에러가 발생한다.
                # 아직 정확한 원인을 모르지만,
                # 모듈이 502포트에 대해 제한을 가하는 것이 아닌가 짐작한다.
                # 그게 아니고는 설명이 되지 않는 문제다.
                #mov, 502, 타국포트
                mov, 7090, 타국포트
                fmov, '%Hffff', 타국물리주소, 3
                # ZP인 경우 초기 펄스가 on인 듯하다.
                # 서버루틴으로 옮겨 스캔에 노출되지 않은 상태에서
                # 처음으로 실행하면 열리질 않는다.
                # 여러번 테스트를 해본 결론은 off 상태로 적어도 한 스캔은 실행해서
                # 내부의 펄스 상태를 off로 바꿔야 한다는 거다.
                # 그래서 P를 뺐다. 어차피 열기명령중 때문에 두번 진입하지 않는다.
                # 나머지들도 마찬가지 결론이므로 모두 P를 뺀다.
                'Z.OPEN', 모듈.모듈번호, 컨넥션번호, 열기제어Data, 열기완료
                set, 열기명령중
            if 열기완료:
                rst, 열기명령
                if 열기이상:
                    mov, 열기에러코드, 에러코드
        logic(self.컨넥션번호)

    def emit_닫기(self, code):
        @inline
        def logic(컨넥션번호):
            ';*닫기'
            if not 열기완료신호 and not 열기요구신호:
                rst, 닫기명령
            if not 닫기명령:
                rst, 닫기명령중
            if not 닫기완료:
                rst, 닫기이상
            if 닫기명령 and not 닫기명령중:
                'Z.CLOSE', 모듈.모듈번호, 컨넥션번호, 닫기제어D, 닫기완료
                set, 닫기명령중
            if 닫기완료:
                inc, 포트순번
                rst, 닫기명령
                if 닫기이상:
                    mov, 닫기에러코드, 에러코드
        logic(self.컨넥션번호)

    def emit_송신(self, code):
        @inline
        def logic(컨넥션번호):
            ';*송신'
            if not 열기완료신호:
                rst, 송신명령
            if not 송신명령:
                rst, 송신명령중
            if not 송신완료:
                rst, 송신이상
            if 송신명령 and not 송신명령중:
                'Z.BUFSND', 모듈.모듈번호, 컨넥션번호, 송신제어데이터, 통신BF, 송신완료
                set, 송신명령중
            if 송신완료:
                rst, 송신명령
                if 송신이상:
                    mov, 송신에러코드, 에러코드
        logic(self.컨넥션번호 + 1)

    def emit_수신(self, code):
        @inline
        def logic(컨넥션번호):
            ';*수신'
            if not 열기완료신호:
                rst, 수신명령
            if not 수신명령:
                rst, 수신명령중
            if not 수신완료:
                rst, 수신이상
            if 수신명령 and not 수신명령중 and 수신상태신호:
                'Z.BUFRCV', 모듈번호, 컨넥션번호, 수신제어데이터, 통신BF, 수신완료
                set, 수신명령중
            if 수신완료:
                rst, 수신명령
                if 수신이상:
                    mov, 수신에러코드, 에러코드
        logic(self.컨넥션번호)

    def emit_control(self, code):
        self.emit_statement(code)
        @inline
        def logic():
            if f(열기완료신호):
                set, 닫기명령
            if (        not 열기명령 and not 열기명령중
                    and not 닫기명령 and not 닫기명령중
                    and not 송신명령 and not 송신명령중
                    and not 수신명령 and not 수신명령중):
                callp, 열기닫기송신수신
                #fcallp, 열기닫기송신수신
                if i():
                    call, 열기닫기송신수신
        logic()
        #self.emit_monitoring(code)

    def emit_subroutine(self, code):
        self.emit_statement(code, '- 서버루틴')
        @inline
        def logic():
            열기닫기송신수신
            열기()
            닫기()
            송신()
            수신()
            ret,
        logic()

    @logic
    def emit_monitoring(self, code):
        if 열기완료신호 and 열기요구신호 and 수신상태신호 and 접속상태신호 and 에러코드 == 자국포트:
            pass
        if 열기명령 and 열기명령중 and 닫기명령 and 닫기명령중 and 송신명령 and 송신명령중 and 수신명령 and 수신명령중:
            pass
            
@step_generate
class RFID_V680S(RFID_BaseUnit):
    __external_unit__ = True

    #읽기요구 = Variable('BOOL', 'd')
    #쓰기요구 = Variable('BOOL', 'd')
    #삭제요구 = Variable('BOOL', 'd')
    #완료 = Variable('BOOL', 'd')
    #이상 = Variable('BOOL', 'd')
    #통신완료 = Variable('BOOL', 'd')
    
    # 수정 : 구간 별 읽기요구로 변경
    읽기요구 = Variable('BOOL', 'pid[D57.0]')
    쓰기요구 = Variable('BOOL', 'pid[D57.1]')
    삭제요구 = Variable('BOOL', 'pid[D57.2]')
    완료 = Variable('BOOL', 'pid[D57.3]')
    이상 = Variable('BOOL', 'pid[D57.4]')
    통신완료 = Variable('BOOL', 'pid[D57.5]')
    KeyIn = Variable('BOOL', 'pid[d57.6]')

    요청번지 = Variable('INT', 'd')
    요청크기 = Variable('INT', 'd')
    요청정보 = FaUnitFactory(RFID_통신정보)

    요청결과코드 = Variable('INT', 'd')
    결과정상완료 = Variable('INT', '요청결과코드.0')
    요청에러코드 = Variable('INT', 'd')
    # 데이터는 한 워드에 한 바이트만 저장하는 형태로 운영한다.
    # 크기는 임의로 설정한 것이다. 필요하면 하위 클래스에서 조정한다.
    데이터버퍼 = Variable('INT', 'd', 100)
    
    # GlassCode 로 인하여 문자열 변환 버퍼
    # 변환버퍼P
    # 상수 - 문자, 문자 - 상수변환
    변환크기 = 6
    변환버퍼P = Variable('DINT','d',6)

    # D0P = Variable('*DINT', 'RFIDPool.모듈.D0P')
    # 분리버퍼 = Variable('*DINT', 'RFIDPool.복사버퍼')
    통신정보 = Variable('*OBJECT', 'RFIDPool.통신정보')

    요청스텝루틴 = Variable('POINTER', 'p')

    def __init__(self, *args, ip='192.168.1.200', RFIDDATA='R3000', **kwargs):
        super().__init__(*args, **kwargs)
        _ip = struct.unpack('>L', inet_aton(ip))[0]
        self.dest_ip = f'%H{_ip:08x}'
        self._new_pool('rfiddata', RFIDDATA)

    def pre_register(self, **kwargs):
        owner, rfidpool = self.lookup_variable('RFIDPool')
        # RFIDSystem과 소유관계는 아니기 때문에 (parent가 RFIDSystem이 아니다)
        # p 뱅크풀을 직접 연결시킨다.
        self._set_pool('p', rfidpool._get_pool('p'))
        self.RFIDPool = rfidpool
        rfidpool.add_rfidunit(self)

    def emit_데이터지우기(self, code):
        pass
        
    @logic
    def emit_명령확인(self, code):
        ';*명령확인'
        # 수정
        if p(읽기요구) or p(쓰기요구) or p(삭제요구):
            bkrst, 완료, 2
        데이터지우기()
        if step_running:
            if 읽기요구 or 쓰기요구 or 삭제요구:
                if p(읽기요구): rst, 읽기요구
                if p(쓰기요구): rst, 쓰기요구
                if p(삭제요구): rst, 삭제요구
                if i():
                    step_clear()
        if not step_running:
            if p(읽기요구):
                rst, 쓰기요구
                rst, 삭제요구
                set, 요청스텝_읽기요청
            if p(쓰기요구):
                rst, 삭제요구
                set, 요청스텝_쓰기요청
            if p(삭제요구):
                set, 요청스텝_삭제요청

    @logic
    def step_요청스텝_읽기요청(self, code):
        ';*읽기요청'
        if thisstep:
            요청번지크기설정()

            mov, 0, 요청정보.요청코드  # 읽기
            mov, 요청번지, 요청정보.요청번지
            mov, 요청크기, 요청정보.요청크기
            step_goto(요청스텝_요청공통)

    @logic
    def step_요청스텝_쓰기요청(self, code):
        ';*쓰기요청'
        if thisstep:
            요청번지크기설정()
            쓸데이터처리()

            mov, 1, 요청정보.요청코드  # 쓰기
            mov, 요청번지, 요청정보.요청번지
            mov, 요청크기, 요청정보.요청크기
            step_goto(요청스텝_요청공통)

    @logic
    def step_요청스텝_삭제요청(self, code):
        ';*삭제요청'
        if thisstep:
            요청번지크기설정()

            # 데이터 채우기는 명령이 따로 있는 것이 아니라
            # ha100 번지에 채울번지, 크기, 내용의 3워드를 기록하면 된다.
            mov, 요청번지, 데이터버퍼[0]
            swap, 데이터버퍼[0]
            mov, 요청크기, 데이터버퍼[1]
            swap, 데이터버퍼[1]
            mov, '%H2020', 데이터버퍼[2]  # 채울 값 - 공백
            wtob, 데이터버퍼[0], 데이터버퍼[0], 6

            mov, 1, 요청정보.요청코드  # 쓰기
            mov, '%Ha100', 요청정보.요청번지
            mov, 3, 요청정보.요청크기
            step_goto(요청스텝_요청공통)

    @logic
    def step_요청스텝_요청공통(self, code):
        ';*요청공통'
        if thisstep:
            mov, 10, 요청정보.연결종류  # 이더넷
            dmov, dest_ip, 요청정보.연결대상
            adrset, 데이터버퍼, 요청정보.데이터버퍼P
            mov, 0, 요청결과코드
            adrset, 요청결과코드, 요청정보.결과반환P
            step_goto()

    @logic
    def step_요청스텝_요청하기(self, code):
        ';*요청하기'
        if thisstep:
            bmov, 요청정보.할당P, 통신정보.할당P, 16
            call, RFIDPool.요청하기
            if 통신정보.할당완료:
                bmov, 통신정보.할당P, 요청정보.할당P, 16
                step_goto()

    @logic
    def step_요청스텝_결과대기(self, code):
        ';*결과대기'
        if thisstep:
            if 요청결과코드 != 0:
                if 요청결과코드 == 1:
                    if 요청정보.요청코드 == 0:
                        읽은데이터처리()
                    step_goto(요청스텝_완료)
                    out, 통신완료
                if not 통신완료:
                    step_goto(요청스텝_이상)

    @logic
    def step_요청스텝_완료(self, code):
        ';*완료'
        if thisstep:
            set, 완료
            # if false:
            #     step_clear()
            # step_goto()

    @logic
    def step_요청스텝_이상(self, code):
        ';*이상'
        if thisstep:
            set, 이상
            # step_goto()
            
        # 추가 210615
        if 완료 or 이상: bkrst, 읽기요구, 3
           
            

    def emit_요청번지크기설정(self, code):
        pass

    def emit_쓸데이터처리(self, code):
        pass

    def emit_읽은데이터처리(self, code):
        pass

    def emit_control(self, code):
        self.emit_statement(code)
        @inline
        def logic():
            step_running()
            명령확인()
            if step_running:
                call, 요청스텝루틴
                if i():
                    callp, 요청스텝루틴
                    # rst 코드가 실행되기를 기대했는데
                    # 모든 조건이 false로 평가되기 때문에
                    # 딱 코일을 끄는 용도다. 코일이 없으니 굳이 호출할 이유가 없다.
                    #fcallp, 요청스텝루틴
        logic()

    def emit_subroutine(self, code):
        self.emit_statement(code, '- 요청스텝 서버루틴')
        @inline
        def 요청스텝_서버루틴():
            요청스텝루틴
            step_control()
            ret,
        요청스텝_서버루틴()

    def emit_monitoring(self, code):
        self.emit_statement(code, '- 모니터링')
        @inline
        def monitoring():
            if 읽기요구 and 쓰기요구 and 삭제요구 and step_running and 요청스텝_읽기요청 and 요청스텝_쓰기요청 and 요청스텝_삭제요청:
                pass
            if 요청스텝_결과대기 and 요청스텝_완료 and 요청스텝_이상 and 요청결과코드 == 요청에러코드:
                pass
        monitoring()

    @logic
    def emit_test(self, code):
        if m200:
            mov, 0, 요청번지
            mov, 4, 요청크기
            fmovp, 0, 데이터버퍼, 4
            if not 완료:
                set, 읽기요구
            if 완료:
                rst, 읽기요구
                rst, m200
        if m201:
            mov, 0, 요청번지
            mov, 4, 요청크기
            '$mov', '$testisok', 데이터버퍼
            if not 완료:
                set, 쓰기요구
            if 완료:
                fmov, 0, 데이터버퍼, 4
                rst, 쓰기요구
                rst, m201
        if m202:
            mov, 0, 요청번지
            mov, 4, 요청크기
            if not 완료:
                set, 삭제요구
            if 완료:
                rst, 삭제요구
                rst, m202
        if m203:
            if not step_running:
                add, d100, d200
                if d200 > 15:
                    set, 읽기요구
                    rst, d200
            if 완료:
                rst, 읽기요구
        ';* m200 읽기요구'
        ';* m201 쓰기요구'
        ';* m202 삭제요구'
        ';* m202 반복'
        if m200 and m201 and m202 and m203:
            pass
        if ['$=', '$testisok', 데이터버퍼]:
            out, m210
        monitoring()


class FieldInfo:
    def __init__(self, name, index, length):
        self.name = name
        self.index = index
        self.length = length

    @property
    def word_length(self):
        return (self.length + 1) // 2


class SplitWriter(LogicWriter):
    pass
#     def bmov(self, index, f_name, count):
#         self.write(f'\nbmov, 데이터버퍼[{index}], {f_name}, {count}')

#     def wtob(self, data_index, byte_index, count):
#         self.write(f'\nwtob, 데이터버퍼[{data_index}], 분리버퍼[{byte_index}], {count}')

#     def btow(self, index, word, count):
#         self.write(f'\nbtow, 분리버퍼[{index}], {word}, {count}')

#     def fill(self, index):
#         self.write(f"\nmov, '%H20', 분리버퍼[{index}]")


class JoinWriter(LogicWriter):
    pass
#     def bmov(self, f_name, index, count):
#         self.write(f'\nbmov, {f_name}, 데이터버퍼[{index}], {count}')

#     def wtob(self, word, index, count):
#         self.write(f'\nwtob, {word}, 분리버퍼[{index}], {count}')

#     def btow(self, byte_index, data_index, count):
#         self.write(f'\nbtow, 분리버퍼[{byte_index}], 데이터버퍼[{data_index}], {count}')

#     def fill(self, index):
#         #self.write(f"\n'$mov', '$ ', 분리버퍼[{index}]")
#         self.write(f"\nmov, '%H20', 분리버퍼[{index}]")


class RFID_Structure(RFID_V680S):
    _start_ = 0
    _fields_ = []

    데이터나누기 = Variable('POINTER', 'p')
    데이터합치기 = Variable('POINTER', 'p')

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)

        cls._fields_preprocess()

        # 시작점은 워드경계에 맞아야 한다. 즉, 짝수여야 한다.
        # 워드단위로만 처리할 수 있는데, 홀수를 처리하려면
        # 나머지 반쪽은 기존 데이터에서 가져와야 한다.
        # 구현에 필요한 노력에 비해 효용이 낮다고 보고 제한한다.
        assert (cls._start_ % 2) == 0
        assert (len(cls._fields_) > 0)

        index = 0
        for i, (name, length) in enumerate(cls._fields_):
            # 필드 분리/결합 정보 고침
            field = FieldInfo(name, index, length)
            index += length + 1  # +1은 공백
            cls._fields_[i] = field

            # 필드이름의 변수 만들기
            #cls.vars.append(name)
            setattr(cls, name, Variable('INT', '__bank__rfiddata', field.word_length))

        cls.필드시작 = f'%K{cls._start_ // 2}'
        last_field = cls._fields_[-1]
        total_byte_size = last_field.index + last_field.length
        total_word_size = (total_byte_size + 1) // 2
        cls.필드크기 = f'%K{total_word_size}'
        #cls.필드크기바이트 = total_byte_size#f'%K{total_byte_size}'
        
        # 바이트가 아닌 워드 사이즈로 정리
        cls.필드크기바이트 = total_byte_size#f'%K{total_byte_size}'
        cls.필드크기워드 = total_word_size#f'%K{total_byte_size}'

        # 데이터버퍼의 크기를 조정한다.
        cls.데이터버퍼 = Variable('INT', 'd', total_byte_size)

    @classmethod
    def _fields_preprocess(cls):
        pass

    def emit_데이터지우기(self, code):
        첫필드 = self.__class__._fields_[0]
        데이터시작 = code._lookup(self, 첫필드.name)
        with code:
            if p(읽기요구):
                fmov, 0, 데이터시작, 필드크기바이트

    @logic
    def emit_요청번지크기설정(self, code):
        mov, 필드시작, 요청번지
        mov, 필드크기, 요청크기

    @logic
    def emit_쓸데이터처리(self, code):
        call, 데이터합치기

    @logic
    def emit_읽은데이터처리(self, code):
        call, 데이터나누기

    def emit_데이터나누기(self, code):
        lw = SplitWriter()

        cmd_count = 0
        for field in self._fields_:
            if cmd_count == 0:
                lw.write('\nif true:')
                lw.indent()
                
            # GlassCode 가 있는지 확인 후 상수 -> 문자로 변환
            #if field.name == 'GlassCode':
            #    # GLassCode 의 경우 상수를 RFID 에 문자열로 입력
            #    lw.write(f"\nfmov, '%H2020',변환버퍼P, 변환크기")
            #    lw.write(f'\nDABIN, 데이터버퍼[{field.index}], 변환버퍼P')
            #    lw.write(f'\nwtob, 변환버퍼P, {field.name}, {field.length}')
            #else:
                # RFID 읽은데이터 영역에 쓰기
            lw.write(f'\nbtow, 데이터버퍼[{field.index}], {field.name}, {field.length}')
            
            # 팔레트 ID 중(GS0001) 숫자 4자리 문자열을 상수로 변경
            #if field.name == 'SubPalletID':
            #    lw.write(f"\nfmov, '%H2020',DummyWord00, 4")
            #    # 팔레트 ID 중 숫자부분을 취출
            #    lw.write(f"\ndmov,SubPalletID[1],DummyWord01")
            #    lw.write(f"\nDABIN,DummyWord00,DummyWord04")
            #    lw.write(f"\nDABIN,DummyWord00,PLT코드")
            
            cmd_count += 1
            if cmd_count >= 20:
                lw.dedent()
                cmd_count = 0

        code.logic(lw.getvalue(), self)

    def emit_데이터합치기(self, code):
        lw = JoinWriter()
        lw.write('\nif true:')
        lw.indent()
        # 사이사이에 공백을 넣는 것보다 일단 전체를 공백으로 채우고 시작한다.
        lw.write(f"\nfmov, '%H0020', 데이터버퍼[0], {self.필드크기바이트}")
        cmd_count = 1
        for field in self._fields_:
            if cmd_count == 0:
                lw.write('\nif true:')
                lw.indent()
            ## GlassCode 가 있는지 확인 후 상수 -> 문자로 변환
            #if field.name == 'GlassCode':
            #    # GLassCode 의 경우 상수를 RFID 에 문자열로 입력
            #    lw.write(f"\nfmov, '%H2020',변환버퍼P, 변환크기")
            #    lw.write(f'\nBINDA, {field.name}, 변환버퍼P')
            #    lw.write(f'\nwtob, 변환버퍼P, 데이터버퍼[{field.index}], {field.length}')
            #else:
            lw.write(f'\nwtob, {field.name}, 데이터버퍼[{field.index}], {field.length}')
            
            cmd_count += 1
            if cmd_count >= 20:
                lw.dedent()
                cmd_count = 0
                
        code.logic(lw.getvalue(), self)
        
    #def emit_데이터합치기(self, code):
    #    lw = JoinWriter()
    #
    #    lw.write('\nif true:')
    #    lw.indent()
    #    # 사이사이에 공백을 넣는 것보다 일단 전체를 공백으로 채우고 시작한다.
    #    lw.write(f"\nfmov, '%H0020', 데이터버퍼[0], {self.필드크기바이트}")
    #    cmd_count = 1
    #    for field in self._fields_:
    #        if cmd_count == 0:
    #            lw.write('\nif true:')
    #            lw.indent()
    #        lw.write(f'\nwtob, {field.name}, 데이터버퍼[{field.index}], {field.length}')
    #        cmd_count += 1
    #        if cmd_count >= 20:
    #            lw.dedent()
    #            cmd_count = 0
    #
    #   code.logic(lw.getvalue(), self)

    def emit_데이터나누기_서버루틴(self, code):
        @inline
        def split():
            ';*데이터나누기 서버루틴'
            데이터나누기
            데이터나누기()
            ret,
        split()

    def emit_데이터합치기_서버루틴(self, code):
        @inline
        def join():
            ';*데이터합치기 서버루틴'
            데이터합치기
            데이터합치기()
            ret,
        join()

    def emit_subroutine(self, code):
        super().emit_subroutine(code)
        self.emit_데이터나누기_서버루틴(code)
        self.emit_데이터합치기_서버루틴(code)

# 2021.06.25
# RFID GLASS CODE 영역 추가.
# 기존 10번지 부터 시작을 8번지로 이동
class RFID_Fusing(RFID_Structure):
    _start_ = 10
    _fields_ = [
        ('MainPalletID', 8),
        ('GlassCode', 5),
        ('SubPalletID', 8),
        ('PanelID', 20),
        ('ModelID', 20),
        # ('날짜', 10),
        # ('오전오후', 2),
        # ('시간', 8)
        ]

    def __init_subclass__(cls, **kwargs):
        # 필드는 이미 변환되어 있으므로 이후의 상속에서는 클래스 초기화를 하면 안된다.
        pass

    @logic
    def emit_test(self, code):
        if m200:
            if not 완료:
                set, 읽기요구
            if 완료:
                rst, 읽기요구
                rst, m200
        if m201:
            '$mov', '$pallet', PalletID
            '$mov', '$panel', PanelID
            '$mov', '$model', ModelID
            if not 완료:
                set, 쓰기요구
            if 완료:
                fmov, 0, PalletID, 필드크기
                rst, 쓰기요구
                rst, m201
        if m202:
            if not 완료:
                set, 삭제요구
            if 완료:
                rst, 삭제요구
                rst, m202
        if m203:
            if not step_running:
                add, d100, d200
                if d200 > 15:
                    set, 읽기요구
                    rst, d200
            if 완료:
                rst, 읽기요구
        ';* m200 읽기요구'
        ';* m201 쓰기요구'
        ';* m202 삭제요구'
        ';* m202 반복'
        if m200 and m201 and m202 and m203:
            pass
        if ['$=', '$pallet', PalletID]:
            out, m210
        if ['$=', '$panel', PanelID]:
            out, m211
        if ['$=', '$model', ModelID]:
            out, m212
        monitoring()


class RFID_Aging(RFID_Structure):
    _start_ = 0
    _fields_ = [
        ('MainPalletID', 8),
        ('SubPalletID', 8),
        ('SubPanelID', 20),
        ('SubModelID', 20),
        ]

    @classmethod
    def _fields_preprocess(cls):
        # Sub 부분을 10개로 확장한다.
        sub_fields = cls._fields_[1:4]
        del cls._fields_[1:]
        for i in range(1, 11):
            for j in range(3):
                name, size = sub_fields[j]
                cls._fields_.append((f'{name}{i}', size))
                
def build(rfidsys):
    # line = rfidsys.line
    # output_dir = line.output_dir

    # main = FaCode()
    # rfidsys.emit_control(main)
    # sub = FaCode()
    # rfidsys.emit_subroutine(sub)

    # path = output_dir / 'RFIDSYS.csv'
    # line.output_codes(path, [main.link()], [sub.link()])

    build_program(rfidsys, 'RFIDSYS.csv')
