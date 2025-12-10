from .core import logic, inline, Variable, FaUnit, FaUnitFactory
from .rfid import FaUnitEx, FaRfidUnit, RFID_BaseUnit, RFID_통신정보
from .compiler import LogicSymbol, LogicWriter
from .tinystep import step_generate
from .device import DEVICE


class RFID_패킷함수인수(FaUnit):
    명령코드 = Variable('INT', 'd')
    요청번지 = Variable('INT', 'd')
    요청크기 = Variable('INT', 'd')
    통신BFP = Variable('DINT', 'd')
    데이터버퍼P = Variable('DINT', 'd')

    연결종류 = Variable('INT', 'd')
    유닛번호 = Variable('INT', 'd')
    헤드번호 = Variable('INT', 'd')

    결과코드 = Variable('INT', 'd')
    정상완료 = Variable('BOOL', '결과코드.0')
    읽기결과 = Variable('BOOL', '결과코드.1')
    쓰기결과 = Variable('BOOL', '결과코드.2')
    예외발생 = Variable('BOOL', '결과코드.F')
    응답크기 = Variable('INT', 'd')
    예외코드 = Variable('INT', 'd')


class RFID_MainSystem(FaRfidUnit):

    요청하기 = Variable('POINTER', 'p')
    명령패킷만들기 = Variable('POINTER', 'p')
    번호추가 = Variable('POINTER', 'p')
    FCS_추가 = Variable('POINTER', 'p')
    응답패킷검사하기 = Variable('POINTER', 'p')
    FCS_확인 = Variable('POINTER', 'p')
    HEX_변환 = Variable('POINTER', 'p')

    통신유닛할당 = Variable('POINTER', 'p')
    통신유닛해제 = Variable('POINTER', 'p')

    패킷에러 = Variable('BOOL', 'd')

    변환버퍼 = Variable('INT', 'd', 3)
    FCS_길이 = Variable('INT', 'd')
    FCS_워드길이 = Variable('INT', 'd')
    FCS_계산값 = Variable('INT', 'd', 2)
    FCS_수신값 = Variable('INT', 'd')
    HEX_버퍼 = Variable('INT', 'd', 2)
    변환버퍼 = Variable('INT', 'd', 3)
    패킷길이 = Variable('INT', 'd')
    종료코드 = Variable('INT', 'd')
    데이터길이 = Variable('INT', 'd')

    D0P = Variable('DINT', 'd')
    할당P = Variable('DINT', 'd')

    패킷버퍼 = Variable('INT', 'd', 300)
    패킷버퍼크기 = Variable('INT', f'%K{패킷버퍼.count}')

    패킷함수인수 = FaUnitFactory(RFID_패킷함수인수)
    통신정보 = FaUnitFactory(RFID_통신정보)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.modules = {}
        self.연결목록 = {}
        self._new_pool('p', 200)
        self._rfids = []
        self.add_channel(2, 1)

    def add_channel(self, module, channel):
        module_channel = (module, channel)
        if module_channel not in self.연결목록:
            clsvars = self.__class__.vars
            if module not in self.modules:
                module_name = f'C24_{module:02X}'
                clsvars.append(module_name)
                모듈 = QJ71C24N_모듈(module, parent=self)
                self.modules[module] = 모듈
                setattr(self, module_name, 모듈)
            물리연결 = self.modules[module].add_channel(channel)
            conn_name = f'연결{module:02X}_{channel}'
            clsvars.append(conn_name)
            연결 = RFID_연결(물리연결, parent=self)
            self.연결목록[module_channel] = 연결
            setattr(self, conn_name, 연결)
            return 연결
        else:
            return self.연결목록[module_channel]

    def add_rfidunit(self, rfidunit):
        assert isinstance(rfidunit, RFID_BaseUnit)
        if self._rfids is None:
            self._rfids = []
        self._rfids.append(rfidunit)
        return self.add_channel(rfidunit.module, rfidunit.channel)

    @logic
    def emit_요청하기_서버루틴_시리얼(self, code):
        # pylint: disable=undefined-variable
        ';*시리얼 요청하기 서버루틴'
        요청하기
        #요청하기_시리얼
        # if true:
        #     call, 통신유닛할당
        # if 통신정보.할당완료:
        #     rst, 통신정보.쓰기요청
        #     if 통신정보.요청코드 == 1:
        #         set, 통신정보.쓰기요청
        #     bmov, 통신정보.할당P, ['@', 통신정보.할당P], 16
        if true:
            out, m0
        ret,

    def emit_명령패킷만들기_서버루틴(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            ';*명령패킷 만들기'
            명령패킷만들기
            if true:
                #mov, 0, 패킷버퍼
                '$mov', '$@', 패킷버퍼
                call, 번호추가, 패킷함수인수.유닛번호, 2
            if 패킷함수인수.명령코드 == 1:
                '$+', '$RD', 패킷버퍼
            if 패킷함수인수.명령코드 == 2:
                '$+', '$WT', 패킷버퍼
            if true:
                '$+', '$A', 패킷버퍼
                call, 번호추가, 패킷함수인수.헤드번호, 1
                call, 번호추가, 패킷함수인수.요청번지, 4
            if 패킷함수인수.명령코드 == 1:
                call, 번호추가, 패킷함수인수.요청크기, 2
            if 패킷함수인수.명령코드 == 2:
                '$+', ['@', 패킷함수인수.데이터버퍼P], 패킷버퍼
            if true:
                call, FCS_추가
                '$+', '$*', 패킷버퍼
                #'$+', '$\r', 패킷버퍼
                mov, '%H0d', 변환버퍼[0]
                '$+', 변환버퍼[0], 패킷버퍼
            ret,
        logic()

    def emit_FCS_추가_서버루틴(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            ';*FCS 계산 추가'
            FCS_추가
            if true:
                len, 패킷버퍼, FCS_길이
                '+', FCS_길이, 1, FCS_워드길이
                sfr, FCS_워드길이, 1  # / 2
            if true:
                rst, '%Z0'
                mov, 0, FCS_계산값[0]
            'for', FCS_워드길이
            if true:
                wxor, 패킷버퍼['%Z0'], FCS_계산값[0]
                inc, '%Z0'
            next,
            if true:
                wtob, FCS_계산값[0], FCS_계산값[0], 2
                wxor, FCS_계산값[1], FCS_계산값[0]
                call, 번호추가, FCS_계산값[0], 2
            ret,
        logic()

    def emit_번호추가_서버루틴(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            ';*번호 문자변환 추가'
            ';* FD0 번호'
            ';* FD1 자리수'
            번호추가
            if true:
                rst, '%SM701'
                binha, '%FD0', 변환버퍼
                right, 변환버퍼, 변환버퍼, '%FD1'
                '$+', 변환버퍼, 패킷버퍼
            ret,
        logic()

    def emit_응답패킷검사하기_서버루틴(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            ';*응답패킷 검사하기'
            응답패킷검사하기
            if 패킷길이 < 11:
                out, 패킷에러
            if not 패킷에러:
                '-', 패킷길이, 11, 데이터길이
                wtob, 패킷버퍼, 패킷버퍼, 패킷길이
                mov, 데이터길이, '%Z0'
                if (['$<>', 패킷버퍼[0]['%Z0'], '$@']
                        or ['$<>', 패킷버퍼[9]['%Z0'], '$*']
                        or ['<>', 패킷버퍼[10]['%Z0'], '%H0d']):
                    set, 패킷에러
            if not 패킷에러:
                call, FCS_확인
            if not 패킷에러:
                call, HEX_변환, 패킷버퍼[5], 종료코드
                if 종료코드 != 0:
                    set, 패킷에러
            ret,
        logic()

    def emit_FCS_확인_서버루틴(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            ';*FCS 확인'
            FCS_확인
            if true:
                '-', 패킷길이, 4, FCS_길이
                mov, 0, '%Z0'
                mov, 0, FCS_계산값
            'for', FCS_길이
            if true:
                wxor, 패킷버퍼['%Z0'], FCS_계산값
                inc, '%Z0'
            next,
            if true:
                mov, 데이터길이, '%Z0'
                call, HEX_변환, 패킷버퍼[7], FCS_수신값
            if FCS_계산값 != FCS_수신값:
                mov, '%H1002', 종료코드
                rst, 패킷에러
            ret,
        logic()

    def emit_HEX_변환_서버루틴(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            ';*HEX 변환'
            HEX_변환
            if true:
                dmov, '%FD0', HEX_버퍼
                if HEX_버퍼[0] > '%H40':  # A-F
                    add, 9, HEX_버퍼[0]
                if HEX_버퍼[1] > '%H40':  # A-F
                    add, 9, HEX_버퍼[1]
                wand, '%H000f', HEX_버퍼[0]
                sfl, HEX_버퍼[0], 4
                wand, '%H000f', HEX_버퍼[1]
                wor, HEX_버퍼[1], HEX_버퍼[0]
                mov, HEX_버퍼[0], '%FD1'
            ret,
        logic()

    @logic
    def emit_통신유닛할당_서버루틴(self, code):
        # pylint: disable=undefined-variable
        ';*통신유닛 할당'
        통신유닛할당
        if ['d=', ['@', 통신정보.할당P], 0]:
            mov, 0, 통신정보.할당유닛번호
            'd-', 통신정보.할당P, D0P, 통신정보.할당유닛번지
            out, 통신정보.할당완료
        ret,

    @logic
    def emit_통신유닛해제_서버루틴(self, code):
        # pylint: disable=undefined-variable
        ';*통신유닛 해제'
        통신유닛해제
        if true:
            dmov, 0, ['@', 통신정보.할당P]
            dmov, 0, 통신정보.할당P
            set, 통신정보.해제완료
            rst, 통신정보.할당완료
        ret,

    def emit_시스템초기화(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            if true:
                adrset, '%D0', D0P
        logic()

    def emit_test(self, code):
        @inline
        def logic(연결):
            if true:
                out, '%M100'
            if '%M101':
                '$mov', '$RDA1000010*', 연결.통신BF
                mov, '%H0d', '%D400'
                '$+', '%D400', 연결.통신BF
                set, 연결.송신명령
                rst, '%M101'
            if not '%M101' and not 연결.송신명령:
                out, '%T610', 30
                if '%T610':
                    rst, '%T610'
                    set, '%M101'
            if 연결.수신요구신호:
                incp, '%D410'
            if 연결.수신에러신호:
                incp, '%D411'
            if 연결.수신요구신호 or 연결.수신에러신호:
                if not 연결.수신명령:
                    set, 연결.수신명령
            if 연결.에러발생신호 and '%M33':
                out, 에러리셋
        연결키 = list(self.연결목록.keys())[0] 
        logic(self.연결목록[연결키].연결)

    def emit_control(self, code):
        self.emit_시스템초기화(code)
        #self.emit_test(code)
        for rfid in self._rfids:
            rfid.emit_control(code)
        for 연결 in self.연결목록.values():
            연결.emit_control(code)
        for 모듈 in self.modules.values():
            모듈.emit_control(code)

    def emit_subroutine(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            pass
        # logic()
        self.emit_명령패킷만들기_서버루틴(code)
        self.emit_번호추가_서버루틴(code)
        self.emit_FCS_추가_서버루틴(code)
        self.emit_응답패킷검사하기_서버루틴(code)
        self.emit_FCS_확인_서버루틴(code)
        self.emit_HEX_변환_서버루틴(code)

        self.emit_통신유닛할당_서버루틴(code)
        self.emit_통신유닛해제_서버루틴(code)

        for rfid in self._rfids:
            rfid.emit_subroutine(code)
        for 연결 in self.연결목록.values():
            연결.emit_subroutine(code)
        for 모듈 in self.modules.values():
            모듈.emit_subroutine(code)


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

    통신스텝루틴 = Variable('POINTER', 'p')

    패킷함수인수 = Variable('*OBJECT', 'RFIDPool.패킷함수인수')
    통신정보 = Variable('*OBJECT', 'RFIDPool.통신정보')

    def __init__(self, 물리연결, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.연결 = 물리연결
        self.읽기최대 = 128
        self.읽기최대바이트 = self.읽기최대 * 2
        self.쓰기최대 = 128
        self.쓰기최대바이트 = self.쓰기최대 * 2

    def emit_할당확인(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            # 할당P에 기록된 값과 할당P 자신의 주소가 같아야 한다.
            if true:
                adrset, 요청정보.할당P, 할당P
                if ['d=', 할당P, 요청정보.할당P]:
                    out, 할당확인
            # 할당이 되지 않았으면 스텝을 진행하지 않는다.
            if not 할당확인:
                step_clear(통신스텝)
            step_running()
            # 할당되었으면 스텝을 시작한다.
            if 할당확인 and not 통신스텝_running:
                mov, 0, 결과코드
                # dmov, 요청정보.연결대상, 연결.타국주소
                set, 통신스텝_요청확인
            if 통신스텝_running:
                call, 통신스텝루틴
                if i():
                    callp, 통신스텝루틴
                    # rst 코드가 실행되기를 기대했는데
                    # 모든 조건이 false로 평가되기 때문에
                    # 딱 코일을 끄는 용도다. 코일이 없으니 굳이 호출할 이유가 없다.
                    #fcallp, 통신스텝루틴
        logic()

    @logic
    def step_통신스텝_요청확인(self, code):
        # pylint: disable=undefined-variable
        if thisstep:
            if not 요청정보.쓰기요청:
                step_goto(통신스텝_읽기시작)
            if 요청정보.쓰기요청:
                step_goto(통신스텝_쓰기시작)

    @logic
    def step_통신스텝_읽기시작(self, code):
        # pylint: disable=undefined-variable
        if thisstep:
            if 요청정보.요청크기 > 읽기최대:
                '+', 요청정보.요청번지, 읽기최대바이트, 다음번지
                '-', 요청정보.요청크기, 읽기최대바이트, 다음크기
                mov, 읽기최대바이트, 요청정보.요청크기
                # 데이터P는 바이트단위이므로 2배로 해야 한다.
                'd+', 요청정보.데이터버퍼P, 읽기최대바이트, 다음데이터P
                out, 범위초과
            if not 범위초과:
                mov, 0, 다음크기
            step_goto()

    @logic
    def step_통신스텝_읽기패킷(self, code):
        # pylint: disable=undefined-variable
        if thisstep:
            # inc, 식별자  # 패킷을 만들 때마다 식별자를 바꾼다.
            # mov, 식별자, 패킷함수인수.식별자
            mov, 요청정보.요청코드, 패킷함수인수.명령코드
            mov, 요청정보.요청번지, 패킷함수인수.요청번지
            mov, 요청정보.요청크기, 패킷함수인수.요청크기
            mov, 요청정보.연결종류, 패킷함수인수.연결종류
            dmov, 요청정보.연결대상, 패킷함수인수.유닛번호
            adrset, 연결.통신BF, 패킷함수인수.통신BFP
            dmov, 요청정보.데이터버퍼P, 패킷함수인수.데이터버퍼P
            call, RFIDPool.명령패킷만들기
            step_goto(통신스텝_송신하기)

    @logic
    def step_통신스텝_쓰기시작(self, code):
        # pylint: disable=undefined-variable
        if thisstep:
            if 요청정보.요청크기 > 쓰기최대:
                '+', 요청정보.요청번지, 쓰기최대바이트, 다음번지
                '-', 요청정보.요청크기, 쓰기최대바이트, 다음크기
                mov, 쓰기최대바이트, 요청정보.요청크기
                # 데이터P는 바이트단위이므로 2배로 해야 한다.
                'd+', 요청정보.데이터버퍼P, 쓰기최대바이트, 다음데이터P
                out, 범위초과
            if not 범위초과:
                mov, 0, 다음크기
            step_goto()

    @logic
    def step_통신스텝_쓰기패킷(self, code):
        # pylint: disable=undefined-variable
        if thisstep:
            # inc, 식별자  # 패킷을 만들 때마다 식별자를 바꾼다.
            # mov, 식별자, 패킷함수인수.식별자
            mov, 요청정보.요청코드, 패킷함수인수.명령코드
            mov, 요청정보.요청번지, 패킷함수인수.요청번지
            mov, 요청정보.요청크기, 패킷함수인수.요청크기
            adrset, 연결.통신BF, 패킷함수인수.통신BFP
            dmov, 요청정보.데이터버퍼P, 패킷함수인수.데이터버퍼P
            call, RFIDPool.명령패킷만들기
            step_goto(통신스텝_송신하기)

    @logic
    def step_통신스텝_송신하기(self, code):
        # pylint: disable=undefined-variable
        if thisstep:
            if not 연결.송신명령중:
                set, 연결.송신명령
            if 연결.송신완료:
                if 연결.송신이상:
                    set, 결과송신이상
                    rst, thisstep
                    set, 통신스텝_통신이상
                if not 연결.송신이상:
                    step_goto()

    @logic
    def step_통신스텝_수신하기(self, code):
        # pylint: disable=undefined-variable
        if thisstep:
            if not 연결.수신명령중:
                set, 연결.수신명령
            if 연결.수신완료:
                if 연결.수신이상:
                    set, 결과수신이상
                    step_goto(통신스텝_통신이상)
                if not 연결.수신이상:
                    step_goto()

    @logic
    def step_통신스텝_패킷분석(self, code):
        # pylint: disable=undefined-variable
        if thisstep:
            # mov, 식별자, 패킷함수인수.식별자
            dmov, 요청정보.데이터버퍼P, 패킷함수인수.데이터버퍼P
            adrset, 연결.통신BF, 패킷함수인수.통신BFP
            call, RFIDPool.응답패킷검사하기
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
                    step_goto(통신스텝_결과반환)

    @logic
    def step_통신스텝_통신이상(self, code):
        # pylint: disable=undefined-variable
        if thisstep:
            set, 결과통신이상
            mov, 연결.에러코드, 에러코드
            step_goto(통신스텝_결과반환)

    @logic
    def step_통신스텝_RFID이상(self, code):
        # pylint: disable=undefined-variable
        if thisstep:
            set, 결과RFID이상
            mov, 패킷함수인수.예외코드, 에러코드
            step_goto(통신스텝_결과반환)

    @logic
    def step_통신스텝_결과반환(self, code):
        # pylint: disable=undefined-variable
        if thisstep:
            adrset, 요청정보.할당P, 통신정보.할당P
            call, RFIDPool.통신유닛해제, 1
            dmov, 0, 요청정보.할당P
            dmov, 결과코드, ['@', 요청정보.결과반환P]
            step_goto()

    def emit_control(self, code):
        self.emit_statement(code)
        @inline
        def logic():
            # pylint: disable=undefined-variable
            할당확인()
        logic()
        #self.emit_test(code)

    def emit_subroutine(self, code):
        self.emit_statement(code, '- 통신스텝 서버루틴')
        @inline
        def logic():
            # pylint: disable=undefined-variable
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
            # pylint: disable=undefined-variable
            if p(m200):
                rst, 요청정보.쓰기요청  # 쓰기가 아니면 읽기다.
                mov, 0, 요청정보.요청코드
                mov, 0, 요청정보.요청번지
                mov, 4, 요청정보.요청크기
                set, m209
            if p(m201):
                dmov, 0, 요청정보.할당P
                fmov, 0, 테스트버퍼, 400
            if p(m202):
                set, 요청정보.쓰기요청  # 쓰기가 아니면 읽기다.
                mov, 1, 요청정보.요청코드
                mov, 0, 요청정보.요청번지
                mov, 4, 요청정보.요청크기
                '$mov', '$12345678', 테스트버퍼
                wtob, 테스트버퍼, 테스트버퍼, 8
                set, m209
            if p(m203):
                set, 요청정보.쓰기요청  # 쓰기가 아니면 읽기다.
                mov, 1, 요청정보.요청번지
                mov, 4, 요청정보.요청크기
                '$mov', '$87654321', 테스트버퍼
                wtob, 테스트버퍼, 테스트버퍼, 8
                set, m209
            if p(m204):
                rst, 요청정보.쓰기요청  # 쓰기가 아니면 읽기다.
                mov, 0, 요청정보.요청코드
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
                #dmov, test_ip, 요청정보.연결대상
                mov, 0, 요청정보.연결대상[0]
                mov, 1, 요청정보.연결대상[1]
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
            #if RFIDPool.사용중비트셋 == RFIDPool.회수비트셋 and 결과코드 == 에러코드:
            if 결과코드 == 에러코드:
                pass
            if ['d=', '%H00320031', 테스트버퍼]:  # 12
                out, m210
            if ['d=', '%H00370038', 테스트버퍼]:  # 87
                out, m211
            if ['d=', '%H0076006f', 테스트버퍼[226]]:  # ov
                out, m212
        테스트_통신유닛동작()


class QJ71C24N_모듈(FaUnitEx):
    def __init__(self, module, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.module = module
        self.모듈번호 = f'%U{self.module:02X}'
        self.연결 = {}

    def add_channel(self, channel):
        if channel in self.연결:
            return self.연결[channel]
        else:
            clsvars = self.__class__.vars
            name = f'채널{channel}'
            clsvars.append(name)
            연결 = QJ71C24N_채널(channel, parent=self)
            self.연결[channel] = 연결
            setattr(self, name, 연결)
            return 연결

    def emit_control(self, code):
        self.emit_statement(code)

        for c in self.연결.values():
            c.emit_control(code)

    def emit_subroutine(self, code):
        for c in self.연결.values():
            c.emit_subroutine(code)


class QJ71C24N_채널(FaUnitEx):
    워드비트설정 = Variable('INT', '%U0,%G150')  # 0 워드, 1 비트
    # 통신방식지정 = Variable('INT', '%U0,%G152')  # 0 전이중, 1 반이중
    수신종료코드지정 = Variable('INT', '%U0,%G165')  # CRLF, 혹은 1바이트
    # CRLF출력지정 = Variable('INT', '%U0,%G183')  # 0 미송신, 1 송신

    에러발생신호 = Variable('BOOL', '%X0E')
    에러리셋신호 = Variable('BOOL', '%Y0E')
    수신요구신호 = Variable('BOOL', '%X03')
    수신에러신호 = Variable('BOOL', '%X04')

    초기화완료 = Variable('BOOL', 'd')

    송신명령 = Variable('BOOL', 'd')
    송신명령중 = Variable('BOOL', 'd')
    송신완료 = Variable('BOOL', 'd')
    송신이상 = Variable('BOOL', 'd')

    수신명령 = Variable('BOOL', 'd')
    수신명령중 = Variable('BOOL', 'd')
    수신완료 = Variable('BOOL', 'd')
    수신이상 = Variable('BOOL', 'd')

    채널번호 = Variable('INT', 'd')
    에러코드 = Variable('INT', 'd')
    송신크기 = Variable('INT', 'd')

    수신채널 = Variable('INT', 'd')
    수신에러코드 = Variable('INT', 'd')
    수신크기 = Variable('INT', 'd')

    통신BF = Variable('INT', 'd', 135)
    수신버퍼 = Variable('INT', 'd', 135)

    송수신루틴 = Variable('POINTER', 'p')

    def __init__(self, channel=1, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert channel == 1 or channel == 2
        self.channel = channel

    def set_parent(self, parent):
        assert isinstance(parent, QJ71C24N_모듈)
        super().set_parent(parent)

    @property
    def 모듈(self):
        assert isinstance(self.parent, QJ71C24N_모듈)
        return self.parent

    def pre_register(self, **kwargs):
        super().pre_register(**kwargs)
        self._update()

    def _get_buffer_memory_variable(self, varname):
        variable = getattr(self, varname)
        assert isinstance(variable, Variable) and variable.expr[:2] == '%U'
        G_index = variable.expr.find('%G')
        assert G_index != -1
        G_address = int(variable.expr[G_index+2:])
        return variable, G_address

    def _update_buffer_memory(self, varname, Uxx, buffer_base):
        variable, G_address = self._get_buffer_memory_variable(varname)
        Gnnn = f'%G{buffer_base + G_address}'
        new_variable = Variable(variable.type, f'{Uxx},{Gnnn}')
        setattr(self, varname, new_variable)

    def _get_io_variable(self, varname):
        variable = getattr(self, varname)
        devname = variable.expr[:2]
        assert isinstance(variable, Variable) and devname in ('%X', '%Y')
        return variable.type, devname, variable.expr[2:]

    def _update_io(self, varname, io_base):
        type, devname, address = self._get_io_variable(varname)
        new_address = io_base + int(address, 16)
        new_variable = Variable(type, f'{devname}{new_address:04x}')
        setattr(self, varname, new_variable)

    def _update(self):
        Uxx = f'%U{self.모듈.module:02X}'
        buffer_base = (self.channel - 1) * 160  # 채널2 = 채널1 + 160
        self._update_buffer_memory('워드비트설정', Uxx, buffer_base)
        # self._update_buffer_memory('통신방식지정', Uxx, buffer_base)
        self._update_buffer_memory('수신종료코드지정', Uxx, buffer_base)
        # self._update_buffer_memory('CRLF출력지정', Uxx, buffer_base)
        io = self.모듈.module * 0x10
        io_base = io + (self.channel - 1) * 1
        self._update_io('에러발생신호', io_base)
        self._update_io('에러리셋신호', io_base)
        io_base = io + (self.channel - 1) * 7
        self._update_io('수신요구신호', io_base)
        self._update_io('수신에러신호', io_base)

    def emit_init(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            if not 초기화완료:
                mov, 1, 워드비트설정  # 비트
                # if false:
                #     mov, 0, 통신방식지정  # 전이중
                mov, '%H0d', 수신종료코드지정  # CR
                # if false:
                #     mov, 0, CRLF출력지정  # 미송신
                set, 초기화완료
        logic()

    def emit_에러리셋(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            if 에러리셋:
                if 에러발생신호:
                    out, 에러리셋신호
        logic()

    def emit_송신(self, code):
        @inline
        def logic(channel):
            # pylint: disable=undefined-variable
            if not 송신명령:
                rst, 송신명령중
            if not 송신완료:
                rst, 송신이상
            if 송신명령 and not 송신명령중:
                mov, channel, 채널번호
                mov, 0, 에러코드
                len, 통신BF, 송신크기
                'G.OUTPUT', 모듈.모듈번호, 채널번호, 통신BF, 송신완료
                set, 송신명령중
            if 송신완료:
                # 여기서 송신명령중도 같이 끄면
                # 명령측은 명령을 켤 때 반드시 송신완료도 같이 봐야 한다.
                # 하지만 한 스캔을 더 유지시키면
                # 송신명령중이 송신완료도 포함하는 셈이므로 송신명령중만으로 충분하다.
                rst, 송신명령
        logic(self.channel)

    def emit_수신(self, code):
        @inline
        def logic(channel):
            # pylint: disable=undefined-variable
            if not 수신명령:
                rst, 수신명령중
            if not 수신완료:
                rst, 수신이상
            if 수신명령 and not 수신명령중:
                mov, channel, 수신채널
                mov, 0, 수신에러코드
                mov, 0, 수신크기
                'G.INPUT', 모듈.모듈번호, 수신채널, 수신버퍼, 수신완료
                set, 수신명령중
            if 수신완료:
                rst, 수신명령
        logic(self.channel)

    def emit_control(self, code):
        self.emit_statement(code)
        self.emit_init(code)
        @inline
        def logic():
            # pylint: disable=undefined-variable
            if not 송신명령 and not 송신명령중 and not 수신명령 and not 수신명령중:
                if i():
                    call, 송수신루틴
                callp, 송수신루틴
                #fcallp, 송수신루틴
        logic()
        self.emit_에러리셋(code)
        # self.emit_monitoring(code)

    def emit_subroutine(self, code):
        self.emit_statement(code, '- 서버루틴')
        @inline
        def logic():
            # pylint: disable=undefined-variable
            송수신루틴
            송신()
            수신()
            ret,
        logic()


@step_generate
class RFID_V600(RFID_BaseUnit):
    읽기요구 = Variable('BOOL', 'd')
    쓰기요구 = Variable('BOOL', 'd')
    삭제요구 = Variable('BOOL', 'd')

    완료 = Variable('BOOL', 'd')
    이상 = Variable('BOOL', 'd')

    통신완료 = Variable('BOOL', 'd')

    요청번지 = Variable('INT', 'd')
    요청크기 = Variable('INT', 'd')
    요청정보 = FaUnitFactory(RFID_통신정보)

    요청결과코드 = Variable('INT', 'd')
    결과정상완료 = Variable('INT', '요청결과코드.0')
    요청에러코드 = Variable('INT', 'd')
    # 데이터는 한 워드에 한 바이트만 저장하는 형태로 운영한다.
    # 크기는 임의로 설정한 것이다. 필요하면 하위 클래스에서 조정한다.
    데이터버퍼 = Variable('INT', 'd', 100)

    통신정보 = Variable('*OBJECT', 'RFIDPool.통신정보')

    요청스텝루틴 = Variable('POINTER', 'p')

    def __init__(self, *args, module=0, channel=1, unitno=0, headno=1, RFIDDATA='R3000', rfidpool='RFIDPool', **kwargs):
        super().__init__(*args, **kwargs)
        self.module = module
        self.channel = channel
        self.unitno = unitno
        self.headno = headno
        self.rfidpool_name = rfidpool
        self._new_pool('rfiddata', RFIDDATA)

    def pre_register(self, **kwargs):
        owner, rfidpool = self.lookup_variable(self.rfidpool_name)
        # RFIDSystem과 소유관계는 아니기 때문에 (parent가 RFIDSystem이 아니다)
        # p 뱅크풀을 직접 연결시킨다.
        self._set_pool('p', rfidpool._get_pool('p'))
        self.RFIDPool = rfidpool
        rfidpool.add_rfidunit(self)

    @logic
    def emit_명령확인(self, code):
        # pylint: disable=undefined-variable
        ';*명령확인'
        if 요청스텝_running:
            if 읽기요구 or 쓰기요구 or 삭제요구:
                if p(읽기요구): rst, 읽기요구
                if p(쓰기요구): rst, 쓰기요구
                if p(삭제요구): rst, 삭제요구
                if i():
                    step_clear('요청스텝')
        if not 요청스텝_running:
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
        # pylint: disable=undefined-variable
        ';*읽기요청'
        if thisstep:
            #요청번지크기설정()

            mov, 0, 요청정보.요청코드  # 읽기
            mov, 요청번지, 요청정보.요청번지
            mov, 요청크기, 요청정보.요청크기
            step_goto(요청스텝_요청공통)

    @logic
    def step_요청스텝_쓰기요청(self, code):
        # pylint: disable=undefined-variable
        ';*쓰기요청'
        if thisstep:
            # 요청번지크기설정()
            # 쓸데이터처리()

            # mov, 1, 요청정보.요청코드  # 쓰기
            # mov, 요청번지, 요청정보.요청번지
            # mov, 요청크기, 요청정보.요청크기
            step_goto(요청스텝_요청공통)

    @logic
    def step_요청스텝_삭제요청(self, code):
        # pylint: disable=undefined-variable
        ';*삭제요청'
        if thisstep:
            # 요청번지크기설정()

            # # 데이터 채우기는 명령이 따로 있는 것이 아니라
            # # ha100 번지에 채울번지, 크기, 내용의 3워드를 기록하면 된다.
            # mov, 요청번지, 데이터버퍼[0]
            # swap, 데이터버퍼[0]
            # mov, 요청크기, 데이터버퍼[1]
            # swap, 데이터버퍼[1]
            # mov, '%H2020', 데이터버퍼[2]  # 채울 값 - 공백
            # wtob, 데이터버퍼[0], 데이터버퍼[0], 6

            # mov, 1, 요청정보.요청코드  # 쓰기
            # mov, '%Ha100', 요청정보.요청번지
            # mov, 3, 요청정보.요청크기
            step_goto(요청스텝_요청공통)

    @logic
    def step_요청스텝_요청공통(self, code):
        # pylint: disable=undefined-variable
        ';*요청공통'
        if thisstep:
            mov, 1, 요청정보.연결종류  # 422/485
            #mov, unitno, 요청정보.연결대상[0]
            mov, headno, 요청정보.연결대상[1]
            adrset, 데이터버퍼, 요청정보.데이터버퍼P
            mov, 0, 요청결과코드
            adrset, 요청결과코드, 요청정보.결과반환P
            step_goto()

    @logic
    def step_요청스텝_요청하기(self, code):
        # pylint: disable=undefined-variable
        ';*요청하기'
        if thisstep:
            bmov, 요청정보.할당P, 통신정보.할당P, 16
            call, RFIDPool.요청하기
            if 통신정보.할당완료:
                bmov, 통신정보.할당P, 요청정보.할당P, 16
                step_goto()

    @logic
    def step_요청스텝_결과대기(self, code):
        # pylint: disable=undefined-variable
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
        # pylint: disable=undefined-variable
        ';*완료'
        if thisstep:
            out, 완료
            # if false:
            #     step_clear()
            # step_goto()

    @logic
    def step_요청스텝_이상(self, code):
        # pylint: disable=undefined-variable
        ';*이상'
        if thisstep:
            out, 이상
            # step_goto()

    def emit_요청번지크기설정(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            out, temp
        logic()

    def emit_쓸데이터처리(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            out, temp
        logic()

    def emit_읽은데이터처리(self, code):
        @inline
        def logic():
            # pylint: disable=undefined-variable
            out, temp
        logic()

    def emit_control(self, code):
        self.emit_statement(code)
        @inline
        def logic():
            # pylint: disable=undefined-variable
            step_running()
            명령확인()
            if 요청스텝_running:
                call, 요청스텝루틴
                if i():
                    callp, 요청스텝루틴
        logic()

    def emit_subroutine(self, code):
        self.emit_statement(code, '- 요청스텝 서버루틴')
        @inline
        def 요청스텝_서버루틴():
            # pylint: disable=undefined-variable
            요청스텝루틴
            step_control()
            ret,
        요청스텝_서버루틴()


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


class JoinWriter(LogicWriter):
    pass


class RFID_Structure(RFID_V600):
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
        cls.필드크기바이트 = total_byte_size#f'%K{total_byte_size}'

        # 데이터버퍼의 크기를 조정한다.
        cls.데이터버퍼 = Variable('INT', 'd', total_byte_size)

    @classmethod
    def _fields_preprocess(cls):
        pass

    @logic
    def emit_요청번지크기설정(self, code):
        # pylint: disable=undefined-variable
        mov, 필드시작, 요청번지
        mov, 필드크기, 요청크기

    @logic
    def emit_쓸데이터처리(self, code):
        # pylint: disable=undefined-variable
        call, 데이터합치기

    @logic
    def emit_읽은데이터처리(self, code):
        # pylint: disable=undefined-variable
        call, 데이터나누기

    def emit_데이터나누기(self, code):
        lw = SplitWriter()

        cmd_count = 0
        for field in self._fields_:
            if cmd_count == 0:
                lw.write('\nif true:')
                lw.indent()
            lw.write(f'\nbtow, 데이터버퍼[{field.index}], {field.name}, {field.length}')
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
            lw.write(f'\nwtob, {field.name}, 데이터버퍼[{field.index}], {field.length}')
            cmd_count += 1
            if cmd_count >= 20:
                lw.dedent()
                cmd_count = 0

        code.logic(lw.getvalue(), self)

    def emit_데이터나누기_서버루틴(self, code):
        @inline
        def split():
            # pylint: disable=undefined-variable
            ';*데이터나누기 서버루틴'
            데이터나누기
            데이터나누기()
            ret,
        split()

    def emit_데이터합치기_서버루틴(self, code):
        @inline
        def join():
            # pylint: disable=undefined-variable
            ';*데이터합치기 서버루틴'
            데이터합치기
            데이터합치기()
            ret,
        join()

    def emit_subroutine(self, code):
        super().emit_subroutine(code)
        self.emit_데이터나누기_서버루틴(code)
        self.emit_데이터합치기_서버루틴(code)


class RFID_Fusing(RFID_Structure):
    _start_ = 10
    _fields_ = [
        ('PalletID', 8),
        ('PanelID', 20),
        ('ModelID', 20),
        # ('날짜', 10),
        # ('오전오후', 2),
        # ('시간', 8)
        ]

    @logic
    def emit_test(self, code):
        # pylint: disable=undefined-variable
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
            if not 요청스텝_running:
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

