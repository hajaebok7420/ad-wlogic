from .core import *


class FaDataUnit(FaUnit):
    def emit_main(self, code):
        with code.target('data_sbrt'):
            return super().emit_main(code)
            
class FaModelData(FaDataUnit):
    전체크기 = Variable('INT', 'K80')
    위치크기 = Variable('INT', 'K80')
    
    모델명 = Variable('INT', 'id[ZR0]')
    모델번호 = Variable('INT', 'id[ZR10]')
    제품크기 = Variable('INT', 'id[ZR11]')
    
    설정시작 = Variable('INT', 'id[ZR100]')
    
    위치시작 = Variable('INT', 'id[ZR200]')
    속도시작 = Variable('INT', 'id[ZR24000]')
    
    class Pack(FaDataUnit):
        Sbrt = Variable('POINTER')

        @logic()
        def emit_control(self, code):
            Sbrt
            if true:
                bmov(위치표.실행위치, 위치시작, 위치크기)
                bmov(위치표.실행속도, 속도시작, 위치크기)
            ret()

    class Unpack(FaDataUnit):
        Sbrt = Variable('POINTER')

        @logic()
        def emit_control(self, code):
            Sbrt
            if true:
                bmov(위치시작, 위치표.실행위치, 위치크기)
                bmov(위치시작, 위치표.실행속도, 위치크기)

            ret()
    Pack = Pack()
    Unpack = Unpack()
    
class FaModelCheck(FaDataUnit):
    #모델명 = '%FD0'
    #위치시작 = '%FD1'
    #모델번호 = '%FD2'
    #제품크기 = '%FD3'
    #모덜영역 = '%FD4'
    #포인터 = '%FD0'
    #모델저장 = Variable('INT', 'ZR500')

    class Pack(FaDataUnit):
        #Sbrt = Variable('POINTER')
        Sbrt = Variable('POINTER', 'Model_Subroutine')
        @logic()
        def emit_control(self, code):
            Sbrt
            if true:
                bkrst(모델완료,999)
            ret()

    #class Unpack(FaDataUnit):
    #    Sbrt = Variable('POINTER')
    #
    #    @logic()
    #    def emit_control(self, code):
    #        Sbrt
    #        if true:
    #            bmov(위치시작, 위치표.편집위치, 위치크기)
    #
    #        ret()

    Pack = Pack()
    #Unpack = Unpack()

class FaModelSystem(FaDataUnit):
    모델수 = Variable('INT', 'K105')
    
    모델수_1 = Variable('INT', 'K100')
    
    현재모델 = Variable('INT', 'R1080', 10)
    입력모델 = Variable('INT', 'D1080', 10)
    
    
    읽기버튼 = Variable('INT', 'R1098.0')
    쓰기버튼 = Variable('INT', 'R1098.1')
    복사버튼 = Variable('INT', 'R1098.2')
    이름변경버튼 = Variable('INT', 'R1098.3')
    변경가능 = Variable('INT', 'R1098.8')

    읽기램프 = Variable('INT', 'R1099.0')
    쓰기램프 = Variable('INT', 'R1099.1')
    복사램프 = Variable('INT', 'R1099.2')
    이름변경램프 = Variable('INT', 'R1099.3')
    
    이전입력 = Variable('INT', 'D1099')
    
    자동변경요청 = Variable('INT', 'R1099.8')
    자동저장완료 = Variable('INT', 'R1099.9')

    테이블 = Variable('INT', 'ZR152000', 3)
    이름표 = Variable('INT', 'ZR152000', 3)
    설정테이블 = Variable('INT', 'ZR152100', 10)
    
    #테이블 = Variable('INT', 'ZR33000', 3)
    #이름표 = Variable('INT', 'ZR28000', 3)
    
    읽기지연 = Variable('TIMER')
    쓰기지연 = Variable('TIMER')
    복사지연 = Variable('TIMER')
    이름변경지연 = Variable('TIMER')

    class Main(FaDataUnit):
        Sbrt = Variable('POINTER')
        @logic()
        def emit_control(self, code):
            Sbrt
            # 입력된 모델번호의 모델명을 가져온다.
            if 입력모델 < 1 or 입력모델 > 모델수:
                mov(1, 입력모델)
            if 현재모델 <=0 :
                mov(1, 현재모델)
            if 첫스캔:
                mov(0, 이전입력)
            if 입력모델 != 이전입력:
                call(SelectName.Sbrt, 입력모델)
                mov(입력모델, 이전입력)
            # 모델정보를 올린다.
            # 모델을 변경하는 것이므로 조건이 맞을 때만 가능하다.
            #if 구역.정지 or not 구간자동 or :  #확인
            #    out(변경가능)
                
            if 변경가능 and 읽기버튼:
                out(읽기지연, 15)
                if 읽기지연 or 자동변경요청:
                    callp(LoadModel.Sbrt, 입력모델)
                    out(읽기램프)
            # 모델정보를 저장한다.
            if 쓰기버튼:
                out(쓰기지연, 15)
                if 쓰기지연:
                    callp(SaveModel.Sbrt, 현재모델)
                    if 현재모델 == 입력모델:
                        mov(0, 이전입력)
                    out(쓰기램프)
            # 모델정보를 복사한다.
            if 복사버튼:
                out(복사지연, 15)
                if 복사지연:
                    callp(SaveModel.Sbrt, 입력모델)
                    out(복사램프)
            # 모델명을 바꾼다.
            if 이름변경버튼:
                out(이름변경지연, 15)
                if 이름변경지연:
                    callp(RenameModel.Sbrt)
                    out(이름변경램프)
            ret()
    Main = Main()

    class SelectName(FaDataUnit):
        Sbrt = Variable('POINTER')

        @logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                bmov(테이블[1][ZZ1], 입력모델[1], 11)
            ret()
    SelectName = SelectName()

    class LoadModel(FaDataUnit):
        Sbrt =Variable('POINTER')

        @logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                mov(FD0, 테이블[ZZ1])
                bmov(테이블[ZZ1], 모델.모델번호, 모델.전체크기)
                bmov(모델.모델명, 이름표[Z0], 10)
                bmov(모델.모델번호, 현재모델, 12)
                #bmov(모델.설정시작, 투입CV.투입CV1.모터.속도_설정값, 70)
                call(모델.Unpack.Sbrt)
            ret()
    LoadModel = LoadModel()

    class SaveModel(FaDataUnit):
        Sbrt = Variable('POINTER')

        @logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                bmov(현재모델[2], 이름표[Z0], 10)
                bmov(현재모델[1], 모델.제품크기, 11)
                call(모델.Pack.Sbrt)
                bmov(모델.모델번호, 테이블[ZZ1], 모델.전체크기)
                mov(FD0, 테이블[ZZ1])
            ret()
    SaveModel = SaveModel()

    class ModelIndex(FaDataUnit):
        Sbrt = Variable('POINTER')

        @logic()
        def emit_control(self, code):
            Sbrt
            if FD0 < 1 or FD0 > 모델수:
                mov(1, FD0)
            if true:
                fmov(0, DummyWord00, 6)
                sub(FD0, 1, Z0)
                mov(Z0, DummyWord00)
                mul(Z0, 10, Z0) # 이름표 인덱스 * 10
                dmul(DummyWord00, 3000, DummyWord02) # 테이블 인덱스 * 500
                dmov(DummyWord02, Z1 )
            ret()
    ModelIndex = ModelIndex()

    class RenameModel(FaDataUnit):
        Sbrt = Variable('POINTER')
        @logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt, 입력모델)
                bmov(입력모델[2], 이름표[Z0], 10)
                bmov(입력모델[2], 테이블[2][ZZ1], 10)
            if 입력모델 == 현재모델:
                bmov(입력모델[2], 모델.모델명, 10)
                bmov(입력모델[2], 현재모델[2], 10)
            ret()
    RenameModel = RenameModel()
    
#=======================================
# 개별 구간 모델 정보 (단독구간 모델확인)
#=======================================
class FaModel_Zone(FaDataUnit):
    Sbrt = Variable('POINTER')
    
    모델수 = Variable('INT', 'K105')
    
    모델수_1 = Variable('INT', 'K100')
    
    읽기버튼 = Variable('INT', 'id[ZR0.0]')
    쓰기버튼 = Variable('INT', 'id[ZR0.1]')
    복사버튼 = Variable('INT', 'id[ZR0.2]')
    이름변경버튼 = Variable('INT', 'id[ZR0.3]')
    이름복사버튼 = Variable('INT', 'id[ZR0.4]')
    
    읽기램프 = Variable('INT', 'id[ZR1.0]')
    쓰기램프 = Variable('INT', 'id[ZR1.1]')
    복사램프 = Variable('INT', 'id[ZR1.2]')
    이름변경램프 = Variable('INT', 'id[ZR1.3]')
    이름복사램프 = Variable('INT', 'id[ZR1.4]')
    
    구간모델정보 = Variable('DINT', 'id[ZR2]')
    자동변경요청 = Variable('INT', 'id[ZR2.0]')
    자동변경완료 = Variable('INT', 'id[ZR2.1]')
    모델변경완료 = Variable('INT', 'id[ZR2.2]')
    
    자동저장요청 = Variable('INT', 'id[ZR2.4]')
    자동저장완료 = Variable('INT', 'id[ZR2.5]')
    
    모델찾기요구 = Variable('BOOL', 'id[ZR3.0]')
    모델찾기완료 = Variable('BOOL', 'id[ZR3.1]')
    모델등록이상 = Variable('BOOL', 'id[ZR3.2]')
    
    변경가능 = Variable('INT', 'id[ZR3.8]')
    변경요구 = Variable('INT', 'id[ZR3.9]')
    작업중 = Variable('INT', 'id[ZR3.A]')
    
    이전입력 = Variable('INT', 'id[ZR9]')
    
    현재_모델번호 = Variable('INT', 'id[ZR10]')
    현재_제품크기 = Variable('INT', 'id[ZR11]')
    현재_모델명 = Variable('INT', 'id[ZR20]' , 10)
    
    # 선택모델
    입력_모델번호 = Variable('INT', 'id[ZR30]')
    입력_제품크기 = Variable('INT', 'id[ZR31]')
    입력_모델명 = Variable('INT', 'id[ZR40]', 10)
    
    # 이름변경
    이름변경_모델번호 = Variable('INT', 'id[ZR50]')
    이름변경_모델명 = Variable('INT', 'id[ZR60]', 10)
    
    찾기_모델번호 = Variable('INT', 'id[ZR70]')
    찾기_제품크기 = Variable('INT', 'id[ZR71]')
    찾기_완료번호 = Variable('INT', 'id[ZR72]')
    찾기_모델명 = Variable('INT', 'id[ZR80]', 10)

    읽기지연 = 변수('TIMER', 't[0]')
    쓰기지연 = 변수('TIMER', 't[1]')
    복사지연 = 변수('TIMER', 't[2]')
    이름변경지연 = 변수('TIMER', 't[3]')
    
    #전체크기 = Variable('INT', 'K3000')
    #위치크기 = Variable('INT', 'K2000')
    
    위치크기 = Variable('INT', 'id[ZR90]')
    전체크기 = Variable('INT', 'id[ZR91]')
    버퍼크기 = Variable('INT', 'id[ZR92]')
    
    설정데이터 = Variable('INT', 'id[ZR100]',10)
    
    # 실 사용위치 위치표
    편집위치 = Variable('INT', 'Position[D0]')
    편집속도 = Variable('INT', 'Position[D1000]')
    실행위치 = Variable('INT', 'Position[ZR0]')
    실행속도 = Variable('INT', 'Position[ZR1000]')
    
    # 저장위치
    저장_모델명 = Variable('INT', 'id[ZR200]',10)
    저장_설정시작 = Variable('INT', 'id[ZR210]',10)
    #저장_위치시작 = Variable('INT', 'id[ZR220]') # 외부에서 지정
    #저장_속도시작 = Variable('INT', 'id[ZR260]') # 외부에서 지정
    
    저장_위치시작 = Variable('INT', '저장위치')
    저장_속도시작 = Variable('INT', '저장속도')
    
    # 저장하기
    class Pack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P8]')
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                mov(설정데이터, 저장_설정시작[ZZ1])
                bmov(실행위치, 저장_위치시작[ZZ1], 위치크기)
                bmov(실행속도, 저장_속도시작[ZZ1], 위치크기)
            ret()
    # 불러오기
    class Unpack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P9]')
        #Sbrt = Variable('INT', 'id5[P9]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                mov(현재_모델번호, 이름변경_모델번호)
                mov(저장_설정시작[ZZ1],설정데이터)
                bmov(저장_위치시작[ZZ1], 실행위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 실행속도, 위치크기)
                bmov(저장_위치시작[ZZ1], 편집위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 편집속도, 위치크기)
            ret()
            
    Pack = Pack()
    Unpack = Unpack()
    
    # B_Label
    class Main(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P0]')
        #Sbrt = Variable('INT', 'id5[P0]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            # 입력된 모델번호의 모델명을 가져온다.
            if 입력_모델번호 < 1 or 입력_모델번호 > 모델수:
                mov(1, 입력_모델번호)
            if 현재_모델번호 <=0 :
                mov(1, 현재_모델번호)
            if 첫스캔:
                mov(0, 이전입력)
            if 입력_모델번호 != 이전입력:
                call(SelectName.Sbrt, 입력_모델번호)
                mov(입력_모델번호, 이전입력)
                
            # 모델정보를 올린다.
            # 모델을 변경하는 것이므로 조건이 맞을 때만 가능하다.
            if p(자동변경요청):rst(자동변경완료)
            if p(자동저장요청):rst(자동저장완료)
            if 구역.정지 or 자동변경요청 or (not 구간자동 and 실행스텝없음) :
                out(변경가능)
            if (not 읽기버튼 and not 쓰기버튼 and not 복사버튼 and not 이름변경버튼 and not 자동변경요청) and i()  :
                out(작업중)
            if 변경가능 and 읽기버튼 :
                out(읽기지연, 15)
            if 읽기지연 or (자동변경요청 and not 자동변경완료):
                if 변경가능:
                    callp(LoadModel.Sbrt, 입력_모델번호)
                    out(읽기램프)
            
            # 모델정보를 저장한다.
            if 쓰기버튼 or (자동저장요청 and not 자동저장완료):
                out(쓰기지연, 15)
                if 쓰기지연 or 자동저장요청:
                    callp(SaveModel.Sbrt, 현재_모델번호)
                    if 현재_모델번호 == 입력_모델번호:
                        mov(0, 이전입력)
                    out(쓰기램프)
                    if 자동저장요청:out(자동저장완료)
                    
            # 모델정보를 복사한다.
            if 복사버튼:
                out(복사지연, 15)
                if 복사지연:
                    callp(SaveModel.Sbrt, 입력_모델번호)
                    out(복사램프)
            # 모델명을 바꾼다.
            if 이름변경버튼:
                out(이름변경지연, 15)
                if 이름변경지연:
                    callp(RenameModel.Sbrt)
                    out(이름변경램프)
                    
            # 모델검색
            if 모델찾기요구 and not 모델찾기완료 and not 모델등록이상:
                call(ModelSearch.Sbrt)
            ret()
    Main = Main()
    
    class SelectName(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P1]')
        #Sbrt = Variable('INT', 'id5[P1]')
    
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #mov(테이블_제품크기[ZZ1], 입력_제품크기)
                bmov(저장_모델명[ZZ1], 입력_모델명, 10)
            ret()
    SelectName = SelectName()
    
    # 모델 불러오기
    class LoadModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P2]')
        #Sbrt = Variable('INT', 'id5[P2]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                mov(입력_모델번호,현재_모델번호)
                bmov(저장_모델명[ZZ1], 현재_모델명, 10)
                call(Unpack.Sbrt)
                if 자동변경요청:
                    set(자동변경완료)
            ret()
    LoadModel = LoadModel()
    
    #모델저장
    class SaveModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P3]')
        #Sbrt = Variable('INT', 'id5[P3]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #bmov(현재_모델명, 이름표_모델명[Z0], 10)
                bmov(현재_모델명, 저장_모델명[ZZ1], 10)
                #bmov(현재_제품크기, 버퍼_제품크기, 2)
                call(Pack.Sbrt)
                #bmov(버퍼_모델번호, 테이블_모델번호[ZZ1], 전체크기)
                #mov(FD0, 테이블_모델번호[ZZ1])
            ret()
    SaveModel = SaveModel()
    
    # 모델번호 확인
    class ModelIndex(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P4]')
        #Sbrt = Variable('INT', 'id5[P4]')
    
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if FD0 < 1 or FD0 > 모델수:
                mov(1, FD0)
            if true:
                #이름표를 서보데이터 저장영역으로 변경... 10100,10200
                mul(수량, 20,위치크기) 
                fmov(0, DummyWord00, 6)
                sub(FD0, 1, Z0)
                mov(Z0, DummyWord00)
                mul(Z0, 20, Z0)
                dmul(DummyWord00, 버퍼크기, DummyWord02)
                dmov(DummyWord02, Z1)
                
            ret()
    ModelIndex = ModelIndex()
    
    # 모델이름 변경
    class RenameModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P5]')
        #Sbrt = Variable('INT', 'id5[P5]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt, 이름변경_모델번호)
                #bmov(입력_모델명, 이름표_모델명[Z0], 10)
                #bmov(입력_모델명, 테이블_모델명[ZZ1], 10)
                bmov(이름변경_모델명, 저장_모델명[ZZ1], 10)
                
            if 이름변경_모델번호 == 현재_모델번호:
                bmov(이름변경_모델명, 현재_모델명, 10)
                bmov(이름변경_모델명, 현재_모델명, 10)
            ret()
    RenameModel = RenameModel()
    
    # 모델검색
    class ModelSearch(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P6]')
        #Sbrt = Variable('INT', 'id5[P6]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                rst(Z10)
                rst(Z11)
                rst(찾기_모델번호)
                rst(모델찾기완료)
                rst(모델변경완료)
            'for', 모델수
            # 모델이름이 문자 0보다 커야 함다:
            if true:mov(1,DummyWord40)
            if 모델정보 > H4141 and not 모델찾기완료:
                # 모델비교는 14자리(7워드만)
                'bkcmp<>', 모델정보, 저장_모델명[Z11], DummyBitWord40, 7
            # 비교는 14자리만 한다.
            if true:bkrst(d440.E,2)
            if DummyWord40 == 0:
                set(모델찾기완료)
                add(Z10,1,찾기_모델번호)
            if true:
                inc(z10)
                mul(Z10,버퍼크기, Z11)
            next()
            if 공용모델사용 and not 모델찾기완료:
                if OM65 or OM75 or OM77:set(모델찾기완료)
                if OM65:mov(공용모델65,찾기_모델번호)
                if OM75: mov(공용모델75,찾기_모델번호)
                if OM77: mov(공용모델77,찾기_모델번호)
            if 찾기_모델번호 < 1 or 찾기_모델번호 > 105:rst(모델찾기완료)
            if not 모델찾기완료: set(모델등록이상)
            if 모델찾기완료:mov(찾기_모델번호, 입력_모델번호)
            ret()
    ModelSearch = ModelSearch()
    
#=======================================
# 개별 구간 모델 정보 (단독구간 모델확인)
#=======================================
class FaModel_Zone1(FaModel_Zone):

    # 저장하기
    class Pack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P8]')
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                mov(설정데이터, 저장_설정시작[ZZ1])
                bmov(실행위치, 저장_위치시작[ZZ1], 위치크기)
                bmov(실행속도, 저장_속도시작[ZZ1], 위치크기)
            ret()
    # 불러오기
    class Unpack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P9]')
        #Sbrt = Variable('INT', 'id5[P9]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                mov(현재_모델번호, 이름변경_모델번호)
                mov(저장_설정시작[ZZ1],설정데이터)
                bmov(저장_위치시작[ZZ1], 실행위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 실행속도, 위치크기)
                bmov(저장_위치시작[ZZ1], 편집위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 편집속도, 위치크기)
            ret()
            
    Pack = Pack()
    Unpack = Unpack()
    
    # B_Label
    class Main(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P0]')
        #Sbrt = Variable('INT', 'id5[P0]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            # 입력된 모델번호의 모델명을 가져온다.
            if 입력_모델번호 < 1 or 입력_모델번호 > 모델수:
                mov(1, 입력_모델번호)
            if 현재_모델번호 <=0 :
                mov(1, 현재_모델번호)
            if 첫스캔:
                mov(0, 이전입력)
            if 입력_모델번호 != 이전입력:
                call(SelectName.Sbrt, 입력_모델번호)
                mov(입력_모델번호, 이전입력)
                
            # 모델정보를 올린다.
            # 모델을 변경하는 것이므로 조건이 맞을 때만 가능하다.
            if p(자동변경요청):rst(자동변경완료)
            if p(자동저장요청):rst(자동저장완료)
            if 구역.정지 or 자동변경요청 or (not 구간자동 and 실행스텝없음) :
                out(변경가능)
            if (not 읽기버튼 and not 쓰기버튼 and not 복사버튼 and not 이름변경버튼 and not 자동변경요청) and i()  :
                out(작업중)
            if 변경가능 and 읽기버튼 :
                out(읽기지연, 15)
            if 읽기지연 or (자동변경요청 and not 자동변경완료):
                if 변경가능:
                    callp(LoadModel.Sbrt, 입력_모델번호)
                    out(읽기램프)
            
            # 모델정보를 저장한다.
            if 쓰기버튼 or (자동저장요청 and not 자동저장완료):
                out(쓰기지연, 15)
                if 쓰기지연 or 자동저장요청:
                    callp(SaveModel.Sbrt, 현재_모델번호)
                    if 현재_모델번호 == 입력_모델번호:
                        mov(0, 이전입력)
                    out(쓰기램프)
                    if 자동저장요청:out(자동저장완료)
                    
            # 모델정보를 복사한다.
            if 복사버튼:
                out(복사지연, 15)
                if 복사지연:
                    callp(SaveModel.Sbrt, 입력_모델번호)
                    out(복사램프)
            # 모델명을 바꾼다.
            if 이름변경버튼:
                out(이름변경지연, 15)
                if 이름변경지연:
                    callp(RenameModel.Sbrt)
                    out(이름변경램프)
                    
            # 모델검색
            if 모델찾기요구 and not 모델찾기완료 and not 모델등록이상:
                call(ModelSearch.Sbrt)
            ret()
    Main = Main()
    
    class SelectName(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P1]')
        #Sbrt = Variable('INT', 'id5[P1]')
    
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #mov(테이블_제품크기[ZZ1], 입력_제품크기)
                bmov(저장_모델명[ZZ1], 입력_모델명, 10)
            ret()
    SelectName = SelectName()
    
    # 모델 불러오기
    class LoadModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P2]')
        #Sbrt = Variable('INT', 'id5[P2]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                mov(입력_모델번호,현재_모델번호)
                bmov(저장_모델명[ZZ1], 현재_모델명, 10)
                call(Unpack.Sbrt)
                if 자동변경요청:
                    set(자동변경완료)
            ret()
    LoadModel = LoadModel()
    
    #모델저장
    class SaveModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P3]')
        #Sbrt = Variable('INT', 'id5[P3]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #bmov(현재_모델명, 이름표_모델명[Z0], 10)
                bmov(현재_모델명, 저장_모델명[ZZ1], 10)
                #bmov(현재_제품크기, 버퍼_제품크기, 2)
                call(Pack.Sbrt)
                #bmov(버퍼_모델번호, 테이블_모델번호[ZZ1], 전체크기)
                #mov(FD0, 테이블_모델번호[ZZ1])
            ret()
    SaveModel = SaveModel()
    
    # 모델번호 확인
    class ModelIndex(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P4]')
        #Sbrt = Variable('INT', 'id5[P4]')
    
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if FD0 < 1 or FD0 > 모델수:
                mov(1, FD0)
            if true:
                #이름표를 서보데이터 저장영역으로 변경... 10100,10200
                mul(수량, 20,위치크기) 
                fmov(0, DummyWord00, 6)
                sub(FD0, 1, Z0)
                mov(Z0, DummyWord00)
                mul(Z0, 20, Z0)
                dmul(DummyWord00, 버퍼크기, DummyWord02)
                dmov(DummyWord02, Z1)
                
            ret()
    ModelIndex = ModelIndex()
    
    # 모델이름 변경
    class RenameModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P5]')
        #Sbrt = Variable('INT', 'id5[P5]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt, 이름변경_모델번호)
                #bmov(입력_모델명, 이름표_모델명[Z0], 10)
                #bmov(입력_모델명, 테이블_모델명[ZZ1], 10)
                bmov(이름변경_모델명, 저장_모델명[ZZ1], 10)
                
            if 이름변경_모델번호 == 현재_모델번호:
                bmov(이름변경_모델명, 현재_모델명, 10)
                bmov(이름변경_모델명, 현재_모델명, 10)
            ret()
    RenameModel = RenameModel()
    
    # 모델검색
    class ModelSearch(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P6]')
        #Sbrt = Variable('INT', 'id5[P6]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                rst(Z10)
                rst(Z11)
                rst(찾기_모델번호)
                rst(모델찾기완료)
                rst(모델변경완료)
            'for', 모델수
            # 모델이름이 문자 0보다 커야 함다:
            if true:mov(1,DummyWord40)
            if 모델정보 > H4141 and not 모델찾기완료:
                # 모델비교는 14자리(7워드만)
                'bkcmp<>', 모델정보, 저장_모델명[Z11], DummyBitWord40, 7
            # 비교는 14자리만 한다.
            if true:bkrst(d440.E,2)
            if DummyWord40 == 0:
                set(모델찾기완료)
                add(Z10,1,찾기_모델번호)
            if true:
                inc(z10)
                mul(Z10,버퍼크기, Z11)
            next()
            if 공용모델사용 and not 모델찾기완료:
                if OM65 or OM75 or OM77:set(모델찾기완료)
                if OM65:mov(공용모델65,찾기_모델번호)
                if OM75: mov(공용모델75,찾기_모델번호)
                if OM77: mov(공용모델77,찾기_모델번호)
            if 찾기_모델번호 < 1 or 찾기_모델번호 > 105:rst(모델찾기완료)
            if not 모델찾기완료: set(모델등록이상)
            if 모델찾기완료:mov(찾기_모델번호, 입력_모델번호)
            ret()
    ModelSearch = ModelSearch()
    
#=======================================
# 개별 구간 모델 정보 (단독구간 모델확인)
#=======================================
class FaModel_Zone2(FaModel_Zone):

    # 저장하기
    class Pack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P8]')
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                mov(설정데이터, 저장_설정시작[ZZ1])
                bmov(실행위치, 저장_위치시작[ZZ1], 위치크기)
                bmov(실행속도, 저장_속도시작[ZZ1], 위치크기)
            ret()
    # 불러오기
    class Unpack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P9]')
        #Sbrt = Variable('INT', 'id5[P9]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                mov(현재_모델번호, 이름변경_모델번호)
                mov(저장_설정시작[ZZ1],설정데이터)
                bmov(저장_위치시작[ZZ1], 실행위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 실행속도, 위치크기)
                bmov(저장_위치시작[ZZ1], 편집위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 편집속도, 위치크기)
            ret()
            
    Pack = Pack()
    Unpack = Unpack()
    
    # B_Label
    class Main(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P0]')
        #Sbrt = Variable('INT', 'id5[P0]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            # 입력된 모델번호의 모델명을 가져온다.
            if 입력_모델번호 < 1 or 입력_모델번호 > 모델수:
                mov(1, 입력_모델번호)
            if 현재_모델번호 <=0 :
                mov(1, 현재_모델번호)
            if 첫스캔:
                mov(0, 이전입력)
            if 입력_모델번호 != 이전입력:
                call(SelectName.Sbrt, 입력_모델번호)
                mov(입력_모델번호, 이전입력)
                
            # 모델정보를 올린다.
            # 모델을 변경하는 것이므로 조건이 맞을 때만 가능하다.
            if p(자동변경요청):rst(자동변경완료)
            if p(자동저장요청):rst(자동저장완료)
            if 구역.정지 or 자동변경요청 or (not 구간자동 and 실행스텝없음) :
                out(변경가능)
            if (not 읽기버튼 and not 쓰기버튼 and not 복사버튼 and not 이름변경버튼 and not 자동변경요청) and i()  :
                out(작업중)
            if 변경가능 and 읽기버튼 :
                out(읽기지연, 15)
            if 읽기지연 or (자동변경요청 and not 자동변경완료):
                if 변경가능:
                    callp(LoadModel.Sbrt, 입력_모델번호)
                    out(읽기램프)
            
            # 모델정보를 저장한다.
            if 쓰기버튼 or (자동저장요청 and not 자동저장완료):
                out(쓰기지연, 15)
                if 쓰기지연 or 자동저장요청:
                    callp(SaveModel.Sbrt, 현재_모델번호)
                    if 현재_모델번호 == 입력_모델번호:
                        mov(0, 이전입력)
                    out(쓰기램프)
                    if 자동저장요청:out(자동저장완료)
                    
            # 모델정보를 복사한다.
            if 복사버튼:
                out(복사지연, 15)
                if 복사지연:
                    callp(SaveModel.Sbrt, 입력_모델번호)
                    out(복사램프)
            # 모델명을 바꾼다.
            if 이름변경버튼:
                out(이름변경지연, 15)
                if 이름변경지연:
                    callp(RenameModel.Sbrt)
                    out(이름변경램프)
                    
            # 모델검색
            if 모델찾기요구 and not 모델찾기완료 and not 모델등록이상:
                call(ModelSearch.Sbrt)
            ret()
    Main = Main()
    
    class SelectName(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P1]')
        #Sbrt = Variable('INT', 'id5[P1]')
    
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #mov(테이블_제품크기[ZZ1], 입력_제품크기)
                bmov(저장_모델명[ZZ1], 입력_모델명, 10)
            ret()
    SelectName = SelectName()
    
    # 모델 불러오기
    class LoadModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P2]')
        #Sbrt = Variable('INT', 'id5[P2]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                mov(입력_모델번호,현재_모델번호)
                bmov(저장_모델명[ZZ1], 현재_모델명, 10)
                call(Unpack.Sbrt)
                if 자동변경요청:
                    set(자동변경완료)
            ret()
    LoadModel = LoadModel()
    
    #모델저장
    class SaveModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P3]')
        #Sbrt = Variable('INT', 'id5[P3]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #bmov(현재_모델명, 이름표_모델명[Z0], 10)
                bmov(현재_모델명, 저장_모델명[ZZ1], 10)
                #bmov(현재_제품크기, 버퍼_제품크기, 2)
                call(Pack.Sbrt)
                #bmov(버퍼_모델번호, 테이블_모델번호[ZZ1], 전체크기)
                #mov(FD0, 테이블_모델번호[ZZ1])
            ret()
    SaveModel = SaveModel()
    
    # 모델번호 확인
    class ModelIndex(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P4]')
        #Sbrt = Variable('INT', 'id5[P4]')
    
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if FD0 < 1 or FD0 > 모델수:
                mov(1, FD0)
            if true:
                #이름표를 서보데이터 저장영역으로 변경... 10100,10200
                mul(수량, 20,위치크기) 
                fmov(0, DummyWord00, 6)
                sub(FD0, 1, Z0)
                mov(Z0, DummyWord00)
                mul(Z0, 20, Z0)
                dmul(DummyWord00, 버퍼크기, DummyWord02)
                dmov(DummyWord02, Z1)
                
            ret()
    ModelIndex = ModelIndex()
    
    # 모델이름 변경
    class RenameModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P5]')
        #Sbrt = Variable('INT', 'id5[P5]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt, 이름변경_모델번호)
                #bmov(입력_모델명, 이름표_모델명[Z0], 10)
                #bmov(입력_모델명, 테이블_모델명[ZZ1], 10)
                bmov(이름변경_모델명, 저장_모델명[ZZ1], 10)
                
            if 이름변경_모델번호 == 현재_모델번호:
                bmov(이름변경_모델명, 현재_모델명, 10)
                bmov(이름변경_모델명, 현재_모델명, 10)
            ret()
    RenameModel = RenameModel()
    
    # 모델검색
    class ModelSearch(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P6]')
        #Sbrt = Variable('INT', 'id5[P6]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                rst(Z10)
                rst(Z11)
                rst(찾기_모델번호)
                rst(모델찾기완료)
                rst(모델변경완료)
            'for', 모델수
            # 모델이름이 문자 0보다 커야 함다:
            if true:mov(1,DummyWord40)
            if 모델정보 > H4141 and not 모델찾기완료:
                # 모델비교는 14자리(7워드만)
                'bkcmp<>', 모델정보, 저장_모델명[Z11], DummyBitWord40, 7
            # 비교는 14자리만 한다.
            if true:bkrst(d440.E,2)
            if DummyWord40 == 0:
                set(모델찾기완료)
                add(Z10,1,찾기_모델번호)
            if true:
                inc(z10)
                mul(Z10,버퍼크기, Z11)
            next()
            
#v22 Model찾기            
            if true:
                rst(z4)
                mov(0, 공용모델불가)
            'for', 모델수_1
            if 공용모델사용 and (모델정보[5] == 모델구분[z4]) and (0 != 모델정보[5]) and (H2020 != 모델정보[5]) and ( 0 != 모델구분[z4]):
                mov(1, 공용모델불가)
            if true:
                add(1, z4)
            next()
            
            
            if 공용모델사용 and not 공용모델사용가능체크 and not 모델찾기완료:
                if OM65 or OM75 or OM77:set(모델찾기완료)
                if OM65:mov(공용모델65,찾기_모델번호)
                if OM75: mov(공용모델75,찾기_모델번호)
                if OM77: mov(공용모델77,찾기_모델번호)
            if 찾기_모델번호 < 1 or 찾기_모델번호 > 105:rst(모델찾기완료)
            if not 모델찾기완료: set(모델등록이상)
            if 모델찾기완료:mov(찾기_모델번호, 입력_모델번호)
            ret()
    ModelSearch = ModelSearch()
    
#=======================================
# 개별 구간 모델 정보 (단독구간 모델확인)
#=======================================
class FaModel_Zone3(FaModel_Zone):
    
    # 저장하기
    class Pack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P8]')
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                mov(설정데이터, 저장_설정시작[ZZ1])
                bmov(실행위치, 저장_위치시작[ZZ1], 위치크기)
                bmov(실행속도, 저장_속도시작[ZZ1], 위치크기)
            ret()
    # 불러오기
    class Unpack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P9]')
        #Sbrt = Variable('INT', 'id5[P9]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                mov(현재_모델번호, 이름변경_모델번호)
                mov(저장_설정시작[ZZ1],설정데이터)
                bmov(저장_위치시작[ZZ1], 실행위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 실행속도, 위치크기)
                bmov(저장_위치시작[ZZ1], 편집위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 편집속도, 위치크기)
            ret()
            
    Pack = Pack()
    Unpack = Unpack()
    
    # B_Label
    class Main(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P0]')
        #Sbrt = Variable('INT', 'id5[P0]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            # 입력된 모델번호의 모델명을 가져온다.
            if 입력_모델번호 < 1 or 입력_모델번호 > 모델수:
                mov(1, 입력_모델번호)
            if 현재_모델번호 <=0 :
                mov(1, 현재_모델번호)
            if 첫스캔:
                mov(0, 이전입력)
            if 입력_모델번호 != 이전입력:
                call(SelectName.Sbrt, 입력_모델번호)
                mov(입력_모델번호, 이전입력)
                
            # 모델정보를 올린다.
            # 모델을 변경하는 것이므로 조건이 맞을 때만 가능하다.
            if p(자동변경요청):rst(자동변경완료)
            if p(자동저장요청):rst(자동저장완료)
            if 구역.정지 or 자동변경요청 or (not 구간자동 and 실행스텝없음) :
                out(변경가능)
            if (not 읽기버튼 and not 쓰기버튼 and not 복사버튼 and not 이름변경버튼 and not 자동변경요청) and i()  :
                out(작업중)
            if 변경가능 and 읽기버튼 :
                out(읽기지연, 15)
            if 읽기지연 or (자동변경요청 and not 자동변경완료):
                if 변경가능:
                    callp(LoadModel.Sbrt, 입력_모델번호)
                    out(읽기램프)
            
            # 모델정보를 저장한다.
            if 쓰기버튼 or (자동저장요청 and not 자동저장완료):
                out(쓰기지연, 15)
                if 쓰기지연 or 자동저장요청:
                    callp(SaveModel.Sbrt, 현재_모델번호)
                    if 현재_모델번호 == 입력_모델번호:
                        mov(0, 이전입력)
                    out(쓰기램프)
                    if 자동저장요청:out(자동저장완료)
                    
            # 모델정보를 복사한다.
            if 복사버튼:
                out(복사지연, 15)
                if 복사지연:
                    callp(SaveModel.Sbrt, 입력_모델번호)
                    out(복사램프)
            # 모델명을 바꾼다.
            if 이름변경버튼:
                out(이름변경지연, 15)
                if 이름변경지연:
                    callp(RenameModel.Sbrt)
                    out(이름변경램프)
                    
            # 모델검색
            if 모델찾기요구 and not 모델찾기완료 and not 모델등록이상:
                call(ModelSearch.Sbrt)
            ret()
    Main = Main()
    
    class SelectName(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P1]')
        #Sbrt = Variable('INT', 'id5[P1]')
    
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #mov(테이블_제품크기[ZZ1], 입력_제품크기)
                bmov(저장_모델명[ZZ1], 입력_모델명, 10)
            ret()
    SelectName = SelectName()
    
    # 모델 불러오기
    class LoadModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P2]')
        #Sbrt = Variable('INT', 'id5[P2]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                mov(입력_모델번호,현재_모델번호)
                bmov(저장_모델명[ZZ1], 현재_모델명, 10)
                call(Unpack.Sbrt)
                if 자동변경요청:
                    set(자동변경완료)
            ret()
    LoadModel = LoadModel()
    
    #모델저장
    class SaveModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P3]')
        #Sbrt = Variable('INT', 'id5[P3]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #bmov(현재_모델명, 이름표_모델명[Z0], 10)
                bmov(현재_모델명, 저장_모델명[ZZ1], 10)
                #bmov(현재_제품크기, 버퍼_제품크기, 2)
                call(Pack.Sbrt)
                #bmov(버퍼_모델번호, 테이블_모델번호[ZZ1], 전체크기)
                #mov(FD0, 테이블_모델번호[ZZ1])
            ret()
    SaveModel = SaveModel()
    
    # 모델번호 확인
    class ModelIndex(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P4]')
        #Sbrt = Variable('INT', 'id5[P4]')
    
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if FD0 < 1 or FD0 > 모델수:
                mov(1, FD0)
            if true:
                #이름표를 서보데이터 저장영역으로 변경... 10100,10200
                mul(수량, 20,위치크기) 
                fmov(0, DummyWord00, 6)
                sub(FD0, 1, Z0)
                mov(Z0, DummyWord00)
                mul(Z0, 20, Z0)
                dmul(DummyWord00, 버퍼크기, DummyWord02)
                dmov(DummyWord02, Z1)
                
            ret()
    ModelIndex = ModelIndex()
    
    # 모델이름 변경
    class RenameModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P5]')
        #Sbrt = Variable('INT', 'id5[P5]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt, 이름변경_모델번호)
                #bmov(입력_모델명, 이름표_모델명[Z0], 10)
                #bmov(입력_모델명, 테이블_모델명[ZZ1], 10)
                bmov(이름변경_모델명, 저장_모델명[ZZ1], 10)
                
            if 이름변경_모델번호 == 현재_모델번호:
                bmov(이름변경_모델명, 현재_모델명, 10)
                bmov(이름변경_모델명, 현재_모델명, 10)
            ret()
    RenameModel = RenameModel()
    
    # 모델검색
    class ModelSearch(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P6]')
        #Sbrt = Variable('INT', 'id5[P6]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                rst(Z10)
                rst(Z11)
                rst(찾기_모델번호)
                rst(모델찾기완료)
                rst(모델변경완료)
            'for', 모델수
            # 모델이름이 문자 0보다 커야 함다:
            if true:mov(1,DummyWord40)
            if 모델정보 > H4141 and not 모델찾기완료:
                # 모델비교는 14자리(7워드만)
                'bkcmp<>', 모델정보, 저장_모델명[Z11], DummyBitWord40, 7
            # 비교는 14자리만 한다.
            if true:bkrst(d440.E,2)
            if DummyWord40 == 0:
                set(모델찾기완료)
                add(Z10,1,찾기_모델번호)
            if true:
                inc(z10)
                mul(Z10,버퍼크기, Z11)
            next()
            if 공용모델사용 and not 모델찾기완료:
                if OM65 or OM75 or OM77:set(모델찾기완료)
                if OM65:mov(공용모델65,찾기_모델번호)
                if OM75: mov(공용모델75,찾기_모델번호)
                if OM77: mov(공용모델77,찾기_모델번호)
            if 찾기_모델번호 < 1 or 찾기_모델번호 > 105:rst(모델찾기완료)
            if not 모델찾기완료: set(모델등록이상)
            if 모델찾기완료:mov(찾기_모델번호, 입력_모델번호)
            ret()
    ModelSearch = ModelSearch()
    
#=======================================
# 개별 구간 모델 정보 (단독구간 모델확인)
#=======================================
class FaModel_Zone4(FaModel_Zone):
    
    # 저장하기
    class Pack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P8]')
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                mov(설정데이터, 저장_설정시작[ZZ1])
                bmov(실행위치, 저장_위치시작[ZZ1], 위치크기)
                bmov(실행속도, 저장_속도시작[ZZ1], 위치크기)
            ret()
    # 불러오기
    class Unpack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P9]')
        #Sbrt = Variable('INT', 'id5[P9]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                mov(현재_모델번호, 이름변경_모델번호)
                mov(저장_설정시작[ZZ1],설정데이터)
                bmov(저장_위치시작[ZZ1], 실행위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 실행속도, 위치크기)
                bmov(저장_위치시작[ZZ1], 편집위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 편집속도, 위치크기)
            ret()
            
    Pack = Pack()
    Unpack = Unpack()
    
    # B_Label
    class Main(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P0]')
        #Sbrt = Variable('INT', 'id5[P0]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            # 입력된 모델번호의 모델명을 가져온다.
            if 입력_모델번호 < 1 or 입력_모델번호 > 모델수:
                mov(1, 입력_모델번호)
            if 현재_모델번호 <=0 :
                mov(1, 현재_모델번호)
            if 첫스캔:
                mov(0, 이전입력)
            if 입력_모델번호 != 이전입력:
                call(SelectName.Sbrt, 입력_모델번호)
                mov(입력_모델번호, 이전입력)
                
            # 모델정보를 올린다.
            # 모델을 변경하는 것이므로 조건이 맞을 때만 가능하다.
            if p(자동변경요청):rst(자동변경완료)
            if p(자동저장요청):rst(자동저장완료)
            if 구역.정지 or 자동변경요청 or (not 구간자동 and 실행스텝없음) :
                out(변경가능)
            if (not 읽기버튼 and not 쓰기버튼 and not 복사버튼 and not 이름변경버튼 and not 자동변경요청) and i()  :
                out(작업중)
            if 변경가능 and 읽기버튼 :
                out(읽기지연, 15)
            if 읽기지연 or (자동변경요청 and not 자동변경완료):
                if 변경가능:
                    callp(LoadModel.Sbrt, 입력_모델번호)
                    out(읽기램프)
            
            # 모델정보를 저장한다.
            if 쓰기버튼 or (자동저장요청 and not 자동저장완료):
                out(쓰기지연, 15)
                if 쓰기지연 or 자동저장요청:
                    callp(SaveModel.Sbrt, 현재_모델번호)
                    if 현재_모델번호 == 입력_모델번호:
                        mov(0, 이전입력)
                    out(쓰기램프)
                    if 자동저장요청:out(자동저장완료)
                    
            # 모델정보를 복사한다.
            if 복사버튼:
                out(복사지연, 15)
                if 복사지연:
                    callp(SaveModel.Sbrt, 입력_모델번호)
                    out(복사램프)
            # 모델명을 바꾼다.
            if 이름변경버튼:
                out(이름변경지연, 15)
                if 이름변경지연:
                    callp(RenameModel.Sbrt)
                    out(이름변경램프)
                    
            # 모델검색
            if 모델찾기요구 and not 모델찾기완료 and not 모델등록이상:
                call(ModelSearch.Sbrt)
            ret()
    Main = Main()
    
    class SelectName(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P1]')
        #Sbrt = Variable('INT', 'id5[P1]')
    
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #mov(테이블_제품크기[ZZ1], 입력_제품크기)
                bmov(저장_모델명[ZZ1], 입력_모델명, 10)
            ret()
    SelectName = SelectName()
    
    # 모델 불러오기
    class LoadModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P2]')
        #Sbrt = Variable('INT', 'id5[P2]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                mov(입력_모델번호,현재_모델번호)
                bmov(저장_모델명[ZZ1], 현재_모델명, 10)
                call(Unpack.Sbrt)
                if 자동변경요청:
                    set(자동변경완료)
            ret()
    LoadModel = LoadModel()
    
    #모델저장
    class SaveModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P3]')
        #Sbrt = Variable('INT', 'id5[P3]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #bmov(현재_모델명, 이름표_모델명[Z0], 10)
                bmov(현재_모델명, 저장_모델명[ZZ1], 10)
                #bmov(현재_제품크기, 버퍼_제품크기, 2)
                call(Pack.Sbrt)
                #bmov(버퍼_모델번호, 테이블_모델번호[ZZ1], 전체크기)
                #mov(FD0, 테이블_모델번호[ZZ1])
            ret()
    SaveModel = SaveModel()
    
    # 모델번호 확인
    class ModelIndex(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P4]')
        #Sbrt = Variable('INT', 'id5[P4]')
    
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if FD0 < 1 or FD0 > 모델수:
                mov(1, FD0)
            if true:
                #이름표를 서보데이터 저장영역으로 변경... 10100,10200
                mul(수량, 20,위치크기) 
                fmov(0, DummyWord00, 6)
                sub(FD0, 1, Z0)
                mov(Z0, DummyWord00)
                mul(Z0, 20, Z0)
                dmul(DummyWord00, 버퍼크기, DummyWord02)
                dmov(DummyWord02, Z1)
                
            ret()
    ModelIndex = ModelIndex()
    
    # 모델이름 변경
    class RenameModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P5]')
        #Sbrt = Variable('INT', 'id5[P5]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt, 이름변경_모델번호)
                #bmov(입력_모델명, 이름표_모델명[Z0], 10)
                #bmov(입력_모델명, 테이블_모델명[ZZ1], 10)
                bmov(이름변경_모델명, 저장_모델명[ZZ1], 10)
                
            if 이름변경_모델번호 == 현재_모델번호:
                bmov(이름변경_모델명, 현재_모델명, 10)
                bmov(이름변경_모델명, 현재_모델명, 10)
            ret()
    RenameModel = RenameModel()
    
    # 모델검색
    class ModelSearch(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P6]')
        #Sbrt = Variable('INT', 'id5[P6]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                rst(Z10)
                rst(Z11)
                rst(찾기_모델번호)
                rst(모델찾기완료)
                rst(모델변경완료)
            'for', 모델수
            # 모델이름이 문자 0보다 커야 함다:
            if true:mov(1,DummyWord40)
            if 모델정보 > H4141 and not 모델찾기완료:
                # 모델비교는 14자리(7워드만)
                'bkcmp<>', 모델정보, 저장_모델명[Z11], DummyBitWord40, 7
            # 비교는 14자리만 한다.
            if true:bkrst(d440.E,2)
            if DummyWord40 == 0:
                set(모델찾기완료)
                add(Z10,1,찾기_모델번호)
            if true:
                inc(z10)
                mul(Z10,버퍼크기, Z11)
            next()
            if 공용모델사용 and not 모델찾기완료:
                if OM65 or OM75 or OM77:set(모델찾기완료)
                if OM65:mov(공용모델65,찾기_모델번호)
                if OM75: mov(공용모델75,찾기_모델번호)
                if OM77: mov(공용모델77,찾기_모델번호)
            if 찾기_모델번호 < 1 or 찾기_모델번호 > 105:rst(모델찾기완료)
            if not 모델찾기완료: set(모델등록이상)
            if 모델찾기완료:mov(찾기_모델번호, 입력_모델번호)
            ret()
    ModelSearch = ModelSearch()
    
#=======================================
# 개별 구간 모델 정보 (단독구간 모델확인)
#=======================================
class FaModel_Zone5(FaModel_Zone):
    
    # 저장하기
    class Pack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P8]')
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                mov(설정데이터, 저장_설정시작[ZZ1])
                bmov(실행위치, 저장_위치시작[ZZ1], 위치크기)
                bmov(실행속도, 저장_속도시작[ZZ1], 위치크기)
            ret()
    # 불러오기
    class Unpack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P9]')
        #Sbrt = Variable('INT', 'id5[P9]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                mov(현재_모델번호, 이름변경_모델번호)
                mov(저장_설정시작[ZZ1],설정데이터)
                bmov(저장_위치시작[ZZ1], 실행위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 실행속도, 위치크기)
                bmov(저장_위치시작[ZZ1], 편집위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 편집속도, 위치크기)
            ret()
            
    Pack = Pack()
    Unpack = Unpack()
    
    # B_Label
    class Main(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P0]')
        #Sbrt = Variable('INT', 'id5[P0]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            # 입력된 모델번호의 모델명을 가져온다.
            if 입력_모델번호 < 1 or 입력_모델번호 > 모델수:
                mov(1, 입력_모델번호)
            if 현재_모델번호 <=0 :
                mov(1, 현재_모델번호)
            if 첫스캔:
                mov(0, 이전입력)
            if 입력_모델번호 != 이전입력:
                call(SelectName.Sbrt, 입력_모델번호)
                mov(입력_모델번호, 이전입력)
                
            # 모델정보를 올린다.
            # 모델을 변경하는 것이므로 조건이 맞을 때만 가능하다.
            if p(자동변경요청):rst(자동변경완료)
            if p(자동저장요청):rst(자동저장완료)
            if 구역.정지 or 자동변경요청 or (not 구간자동 and 실행스텝없음) :
                out(변경가능)
            if (not 읽기버튼 and not 쓰기버튼 and not 복사버튼 and not 이름변경버튼 and not 자동변경요청) and i()  :
                out(작업중)
            if 변경가능 and 읽기버튼 :
                out(읽기지연, 15)
            if 읽기지연 or (자동변경요청 and not 자동변경완료):
                if 변경가능:
                    callp(LoadModel.Sbrt, 입력_모델번호)
                    out(읽기램프)
            
            # 모델정보를 저장한다.
            if 쓰기버튼 or (자동저장요청 and not 자동저장완료):
                out(쓰기지연, 15)
                if 쓰기지연 or 자동저장요청:
                    callp(SaveModel.Sbrt, 현재_모델번호)
                    if 현재_모델번호 == 입력_모델번호:
                        mov(0, 이전입력)
                    out(쓰기램프)
                    if 자동저장요청:out(자동저장완료)
                    
            # 모델정보를 복사한다.
            if 복사버튼:
                out(복사지연, 15)
                if 복사지연:
                    callp(SaveModel.Sbrt, 입력_모델번호)
                    out(복사램프)
            # 모델명을 바꾼다.
            if 이름변경버튼:
                out(이름변경지연, 15)
                if 이름변경지연:
                    callp(RenameModel.Sbrt)
                    out(이름변경램프)
                    
            # 모델검색
            if 모델찾기요구 and not 모델찾기완료 and not 모델등록이상:
                call(ModelSearch.Sbrt)
            ret()
    Main = Main()
    
    class SelectName(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P1]')
        #Sbrt = Variable('INT', 'id5[P1]')
    
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #mov(테이블_제품크기[ZZ1], 입력_제품크기)
                bmov(저장_모델명[ZZ1], 입력_모델명, 10)
            ret()
    SelectName = SelectName()
    
    # 모델 불러오기
    class LoadModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P2]')
        #Sbrt = Variable('INT', 'id5[P2]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                mov(입력_모델번호,현재_모델번호)
                bmov(저장_모델명[ZZ1], 현재_모델명, 10)
                call(Unpack.Sbrt)
                if 자동변경요청:
                    set(자동변경완료)
            ret()
    LoadModel = LoadModel()
    
    #모델저장
    class SaveModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P3]')
        #Sbrt = Variable('INT', 'id5[P3]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #bmov(현재_모델명, 이름표_모델명[Z0], 10)
                bmov(현재_모델명, 저장_모델명[ZZ1], 10)
                #bmov(현재_제품크기, 버퍼_제품크기, 2)
                call(Pack.Sbrt)
                #bmov(버퍼_모델번호, 테이블_모델번호[ZZ1], 전체크기)
                #mov(FD0, 테이블_모델번호[ZZ1])
            ret()
    SaveModel = SaveModel()
    
    # 모델번호 확인
    class ModelIndex(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P4]')
        #Sbrt = Variable('INT', 'id5[P4]')
    
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if FD0 < 1 or FD0 > 모델수:
                mov(1, FD0)
            if true:
                #이름표를 서보데이터 저장영역으로 변경... 10100,10200
                mul(수량, 20,위치크기) 
                fmov(0, DummyWord00, 6)
                sub(FD0, 1, Z0)
                mov(Z0, DummyWord00)
                mul(Z0, 20, Z0)
                dmul(DummyWord00, 버퍼크기, DummyWord02)
                dmov(DummyWord02, Z1)
                
            ret()
    ModelIndex = ModelIndex()
    
    # 모델이름 변경
    class RenameModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P5]')
        #Sbrt = Variable('INT', 'id5[P5]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt, 이름변경_모델번호)
                #bmov(입력_모델명, 이름표_모델명[Z0], 10)
                #bmov(입력_모델명, 테이블_모델명[ZZ1], 10)
                bmov(이름변경_모델명, 저장_모델명[ZZ1], 10)
                
            if 이름변경_모델번호 == 현재_모델번호:
                bmov(이름변경_모델명, 현재_모델명, 10)
                bmov(이름변경_모델명, 현재_모델명, 10)
            ret()
    RenameModel = RenameModel()
    
    # 모델검색
    class ModelSearch(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P6]')
        #Sbrt = Variable('INT', 'id5[P6]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                rst(Z10)
                rst(Z11)
                rst(찾기_모델번호)
                rst(모델찾기완료)
                rst(모델변경완료)
            'for', 모델수
            # 모델이름이 문자 0보다 커야 함다:
            if true:mov(1,DummyWord40)
            if 모델정보 > H4141 and not 모델찾기완료:
                # 모델비교는 14자리(7워드만)
                'bkcmp<>', 모델정보, 저장_모델명[Z11], DummyBitWord40, 7
            # 비교는 14자리만 한다.
            if true:bkrst(d440.E,2)
            if DummyWord40 == 0:
                set(모델찾기완료)
                add(Z10,1,찾기_모델번호)
            if true:
                inc(z10)
                mul(Z10,버퍼크기, Z11)
            next()
            
            if true:
                rst(z4)
                mov(0, 공용모델불가)
            'for', 모델수_1
            if 공용모델사용 and (모델정보[5] == 공용모델불가[z4]) and (0 != 모델정보[5]) and (H2020 != 모델정보[5]) and ( 0 != 공용모델불가[z4]):
                mov(1, 공용모델불가)
            if true:
                add(1, z4)
            next()
            
#B열 V22모델찾기
            if 공용모델사용 and not 공용모델사용가능체크 and not 모델찾기완료:
                if OM65 or OM75 or OM77:set(모델찾기완료)
                if OM65:mov(공용모델65,찾기_모델번호)
                if OM75: mov(공용모델75,찾기_모델번호)
                if OM77: mov(공용모델77,찾기_모델번호)
            if 찾기_모델번호 < 1 or 찾기_모델번호 > 105:rst(모델찾기완료)
            if not 모델찾기완료: set(모델등록이상)
            if 모델찾기완료:mov(찾기_모델번호, 입력_모델번호)
            ret()
    ModelSearch = ModelSearch()
    
#=======================================
# 개별 구간 모델 정보 (단독구간 모델확인)
#=======================================
class FaModel_Zone6(FaModel_Zone):

    # 저장하기
    class Pack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P8]')
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                mov(설정데이터, 저장_설정시작[ZZ1])
                bmov(실행위치, 저장_위치시작[ZZ1], 위치크기)
                bmov(실행속도, 저장_속도시작[ZZ1], 위치크기)
            ret()
    # 불러오기
    class Unpack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P9]')
        #Sbrt = Variable('INT', 'id5[P9]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                mov(현재_모델번호, 이름변경_모델번호)
                mov(저장_설정시작[ZZ1],설정데이터)
                bmov(저장_위치시작[ZZ1], 실행위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 실행속도, 위치크기)
                bmov(저장_위치시작[ZZ1], 편집위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 편집속도, 위치크기)
            ret()
            
    Pack = Pack()
    Unpack = Unpack()
    
    # B_Label
    class Main(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P0]')
        #Sbrt = Variable('INT', 'id5[P0]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            # 입력된 모델번호의 모델명을 가져온다.
            if 입력_모델번호 < 1 or 입력_모델번호 > 모델수:
                mov(1, 입력_모델번호)
            if 현재_모델번호 <=0 :
                mov(1, 현재_모델번호)
            if 첫스캔:
                mov(0, 이전입력)
            if 입력_모델번호 != 이전입력:
                call(SelectName.Sbrt, 입력_모델번호)
                mov(입력_모델번호, 이전입력)
                
            # 모델정보를 올린다.
            # 모델을 변경하는 것이므로 조건이 맞을 때만 가능하다.
            if p(자동변경요청):rst(자동변경완료)
            if p(자동저장요청):rst(자동저장완료)
            if 구역.정지 or 자동변경요청 or (not 구간자동 and 실행스텝없음) :
                out(변경가능)
            if (not 읽기버튼 and not 쓰기버튼 and not 복사버튼 and not 이름변경버튼 and not 자동변경요청) and i()  :
                out(작업중)
            if 변경가능 and 읽기버튼 :
                out(읽기지연, 15)
            if 읽기지연 or (자동변경요청 and not 자동변경완료):
                if 변경가능:
                    callp(LoadModel.Sbrt, 입력_모델번호)
                    out(읽기램프)
            
            # 모델정보를 저장한다.
            if 쓰기버튼 or (자동저장요청 and not 자동저장완료):
                out(쓰기지연, 15)
                if 쓰기지연 or 자동저장요청:
                    callp(SaveModel.Sbrt, 현재_모델번호)
                    if 현재_모델번호 == 입력_모델번호:
                        mov(0, 이전입력)
                    out(쓰기램프)
                    if 자동저장요청:out(자동저장완료)
                    
            # 모델정보를 복사한다.
            if 복사버튼:
                out(복사지연, 15)
                if 복사지연:
                    callp(SaveModel.Sbrt, 입력_모델번호)
                    out(복사램프)
            # 모델명을 바꾼다.
            if 이름변경버튼:
                out(이름변경지연, 15)
                if 이름변경지연:
                    callp(RenameModel.Sbrt)
                    out(이름변경램프)
                    
            # 모델검색
            if 모델찾기요구 and not 모델찾기완료 and not 모델등록이상:
                call(ModelSearch.Sbrt)
            ret()
    Main = Main()
    
    class SelectName(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P1]')
        #Sbrt = Variable('INT', 'id5[P1]')
    
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #mov(테이블_제품크기[ZZ1], 입력_제품크기)
                bmov(저장_모델명[ZZ1], 입력_모델명, 10)
            ret()
    SelectName = SelectName()
    
    # 모델 불러오기
    class LoadModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P2]')
        #Sbrt = Variable('INT', 'id5[P2]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                mov(입력_모델번호,현재_모델번호)
                bmov(저장_모델명[ZZ1], 현재_모델명, 10)
                call(Unpack.Sbrt)
                if 자동변경요청:
                    set(자동변경완료)
            ret()
    LoadModel = LoadModel()
    
    #모델저장
    class SaveModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P3]')
        #Sbrt = Variable('INT', 'id5[P3]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #bmov(현재_모델명, 이름표_모델명[Z0], 10)
                bmov(현재_모델명, 저장_모델명[ZZ1], 10)
                #bmov(현재_제품크기, 버퍼_제품크기, 2)
                call(Pack.Sbrt)
                #bmov(버퍼_모델번호, 테이블_모델번호[ZZ1], 전체크기)
                #mov(FD0, 테이블_모델번호[ZZ1])
            ret()
    SaveModel = SaveModel()
    
    # 모델번호 확인
    class ModelIndex(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P4]')
        #Sbrt = Variable('INT', 'id5[P4]')
    
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if FD0 < 1 or FD0 > 모델수:
                mov(1, FD0)
            if true:
                #이름표를 서보데이터 저장영역으로 변경... 10100,10200
                mul(수량, 20,위치크기) 
                fmov(0, DummyWord00, 6)
                sub(FD0, 1, Z0)
                mov(Z0, DummyWord00)
                mul(Z0, 20, Z0)
                dmul(DummyWord00, 버퍼크기, DummyWord02)
                dmov(DummyWord02, Z1)
                
            ret()
    ModelIndex = ModelIndex()
    
    # 모델이름 변경
    class RenameModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P5]')
        #Sbrt = Variable('INT', 'id5[P5]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt, 이름변경_모델번호)
                #bmov(입력_모델명, 이름표_모델명[Z0], 10)
                #bmov(입력_모델명, 테이블_모델명[ZZ1], 10)
                bmov(이름변경_모델명, 저장_모델명[ZZ1], 10)
                
            if 이름변경_모델번호 == 현재_모델번호:
                bmov(이름변경_모델명, 현재_모델명, 10)
                bmov(이름변경_모델명, 현재_모델명, 10)
            ret()
    RenameModel = RenameModel()
    
    # 모델검색
    class ModelSearch(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P6]')
        #Sbrt = Variable('INT', 'id5[P6]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                rst(Z10)
                rst(Z11)
                rst(찾기_모델번호)
                rst(모델찾기완료)
                rst(모델변경완료)
            'for', 모델수
            # 모델이름이 문자 0보다 커야 함다:
            if true:mov(1,DummyWord40)
            if 모델정보 > H4141 and not 모델찾기완료:
                # 모델비교는 14자리(7워드만)
                'bkcmp<>', 모델정보, 저장_모델명[Z11], DummyBitWord40, 7
            # 비교는 14자리만 한다.
            if true:bkrst(d440.E,2)
            if DummyWord40 == 0:
                set(모델찾기완료)
                add(Z10,1,찾기_모델번호)
            if true:
                inc(z10)
                mul(Z10,버퍼크기, Z11)
            next()
            

            
            
            if 공용모델사용 and not 모델찾기완료:
                if OM65 or OM75 or OM77:set(모델찾기완료)
                if OM65:mov(공용모델65,찾기_모델번호)
                if OM75: mov(공용모델75,찾기_모델번호)
                if OM77: mov(공용모델77,찾기_모델번호)
            if 찾기_모델번호 < 1 or 찾기_모델번호 > 105:rst(모델찾기완료)
            if not 모델찾기완료: set(모델등록이상)
            if 모델찾기완료:mov(찾기_모델번호, 입력_모델번호)
            ret()
    ModelSearch = ModelSearch()
    
#=======================================
# 개별 구간 모델 정보 (단독구간 모델확인)
#=======================================
class FaModel_Zone7(FaModel_Zone):

    # 저장하기
    class Pack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P8]')
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                mov(설정데이터, 저장_설정시작[ZZ1])
                bmov(실행위치, 저장_위치시작[ZZ1], 위치크기)
                bmov(실행속도, 저장_속도시작[ZZ1], 위치크기)
            ret()
    # 불러오기
    class Unpack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P9]')
        #Sbrt = Variable('INT', 'id5[P9]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                mov(현재_모델번호, 이름변경_모델번호)
                mov(저장_설정시작[ZZ1],설정데이터)
                bmov(저장_위치시작[ZZ1], 실행위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 실행속도, 위치크기)
                bmov(저장_위치시작[ZZ1], 편집위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 편집속도, 위치크기)
            ret()
            
    Pack = Pack()
    Unpack = Unpack()
    
    # B_Label
    class Main(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P0]')
        #Sbrt = Variable('INT', 'id5[P0]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            # 입력된 모델번호의 모델명을 가져온다.
            if 입력_모델번호 < 1 or 입력_모델번호 > 모델수:
                mov(1, 입력_모델번호)
            if 현재_모델번호 <=0 :
                mov(1, 현재_모델번호)
            if 첫스캔:
                mov(0, 이전입력)
            if 입력_모델번호 != 이전입력:
                call(SelectName.Sbrt, 입력_모델번호)
                mov(입력_모델번호, 이전입력)
                
            # 모델정보를 올린다.
            # 모델을 변경하는 것이므로 조건이 맞을 때만 가능하다.
            if p(자동변경요청):rst(자동변경완료)
            if p(자동저장요청):rst(자동저장완료)
            if 구역.정지 or 자동변경요청 or (not 구간자동 and 실행스텝없음) :
                out(변경가능)
            if (not 읽기버튼 and not 쓰기버튼 and not 복사버튼 and not 이름변경버튼 and not 자동변경요청) and i()  :
                out(작업중)
            if 변경가능 and 읽기버튼 :
                out(읽기지연, 15)
            if 읽기지연 or (자동변경요청 and not 자동변경완료):
                if 변경가능:
                    callp(LoadModel.Sbrt, 입력_모델번호)
                    out(읽기램프)
            
            # 모델정보를 저장한다.
            if 쓰기버튼 or (자동저장요청 and not 자동저장완료):
                out(쓰기지연, 15)
                if 쓰기지연 or 자동저장요청:
                    callp(SaveModel.Sbrt, 현재_모델번호)
                    if 현재_모델번호 == 입력_모델번호:
                        mov(0, 이전입력)
                    out(쓰기램프)
                    if 자동저장요청:out(자동저장완료)
                    
            # 모델정보를 복사한다.
            if 복사버튼:
                out(복사지연, 15)
                if 복사지연:
                    callp(SaveModel.Sbrt, 입력_모델번호)
                    out(복사램프)
            # 모델명을 바꾼다.
            if 이름변경버튼:
                out(이름변경지연, 15)
                if 이름변경지연:
                    callp(RenameModel.Sbrt)
                    out(이름변경램프)
                    
            # 모델검색
            if 모델찾기요구 and not 모델찾기완료 and not 모델등록이상:
                call(ModelSearch.Sbrt)
            ret()
    Main = Main()
    
    class SelectName(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P1]')
        #Sbrt = Variable('INT', 'id5[P1]')
    
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #mov(테이블_제품크기[ZZ1], 입력_제품크기)
                bmov(저장_모델명[ZZ1], 입력_모델명, 10)
            ret()
    SelectName = SelectName()
    
    # 모델 불러오기
    class LoadModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P2]')
        #Sbrt = Variable('INT', 'id5[P2]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                mov(입력_모델번호,현재_모델번호)
                bmov(저장_모델명[ZZ1], 현재_모델명, 10)
                call(Unpack.Sbrt)
                if 자동변경요청:
                    set(자동변경완료)
            ret()
    LoadModel = LoadModel()
    
    #모델저장
    class SaveModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P3]')
        #Sbrt = Variable('INT', 'id5[P3]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #bmov(현재_모델명, 이름표_모델명[Z0], 10)
                bmov(현재_모델명, 저장_모델명[ZZ1], 10)
                #bmov(현재_제품크기, 버퍼_제품크기, 2)
                call(Pack.Sbrt)
                #bmov(버퍼_모델번호, 테이블_모델번호[ZZ1], 전체크기)
                #mov(FD0, 테이블_모델번호[ZZ1])
            ret()
    SaveModel = SaveModel()
    
    # 모델번호 확인
    class ModelIndex(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P4]')
        #Sbrt = Variable('INT', 'id5[P4]')
    
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if FD0 < 1 or FD0 > 모델수:
                mov(1, FD0)
            if true:
                #이름표를 서보데이터 저장영역으로 변경... 10100,10200
                mul(수량, 20,위치크기) 
                fmov(0, DummyWord00, 6)
                sub(FD0, 1, Z0)
                mov(Z0, DummyWord00)
                mul(Z0, 20, Z0)
                dmul(DummyWord00, 버퍼크기, DummyWord02)
                dmov(DummyWord02, Z1)
                
            ret()
    ModelIndex = ModelIndex()
    
    # 모델이름 변경
    class RenameModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P5]')
        #Sbrt = Variable('INT', 'id5[P5]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt, 이름변경_모델번호)
                #bmov(입력_모델명, 이름표_모델명[Z0], 10)
                #bmov(입력_모델명, 테이블_모델명[ZZ1], 10)
                bmov(이름변경_모델명, 저장_모델명[ZZ1], 10)
                
            if 이름변경_모델번호 == 현재_모델번호:
                bmov(이름변경_모델명, 현재_모델명, 10)
                bmov(이름변경_모델명, 현재_모델명, 10)
            ret()
    RenameModel = RenameModel()
    
    # 모델검색
    class ModelSearch(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P6]')
        #Sbrt = Variable('INT', 'id5[P6]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                rst(Z10)
                rst(Z11)
                rst(찾기_모델번호)
                rst(모델찾기완료)
                rst(모델변경완료)
            'for', 모델수
            # 모델이름이 문자 0보다 커야 함다:
            if true:mov(1,DummyWord40)
            if 모델정보 > H4141 and not 모델찾기완료:
                # 모델비교는 14자리(7워드만)
                'bkcmp<>', 모델정보, 저장_모델명[Z11], DummyBitWord40, 7
            # 비교는 14자리만 한다.
            if true:bkrst(d440.E,2)
            if DummyWord40 == 0:
                set(모델찾기완료)
                add(Z10,1,찾기_모델번호)
            if true:
                out(Dummy46)
                inc(z10)
                mul(Z10,버퍼크기, Z11)
            next()
            if 공용모델사용 and not 모델찾기완료:
                if OM65 or OM75 or OM77:set(모델찾기완료)
                if OM65:mov(공용모델65,찾기_모델번호)
                if OM75: mov(공용모델75,찾기_모델번호)
                if OM77: mov(공용모델77,찾기_모델번호)
            if 찾기_모델번호 < 1 or 찾기_모델번호 > 105:rst(모델찾기완료)
            if not 모델찾기완료: set(모델등록이상)
            if 모델찾기완료:mov(찾기_모델번호, 입력_모델번호)
            ret()
    ModelSearch = ModelSearch()    
#=======================================
# 개별 구간 모델 정보 (단독구간 모델확인)
#=======================================
class FaModel_Zone8(FaModel_Zone):

    # 저장하기
    class Pack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P8]')
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                mov(설정데이터, 저장_설정시작[ZZ1])
                bmov(실행위치, 저장_위치시작[ZZ1], 위치크기)
                bmov(실행속도, 저장_속도시작[ZZ1], 위치크기)
            ret()
    # 불러오기
    class Unpack(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P9]')
        #Sbrt = Variable('INT', 'id5[P9]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                mov(현재_모델번호, 이름변경_모델번호)
                mov(저장_설정시작[ZZ1],설정데이터)
                bmov(저장_위치시작[ZZ1], 실행위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 실행속도, 위치크기)
                bmov(저장_위치시작[ZZ1], 편집위치, 위치크기)
                bmov(저장_속도시작[ZZ1], 편집속도, 위치크기)
            ret()
            
    Pack = Pack()
    Unpack = Unpack()
    
    # B_Label
    class Main(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P0]')
        #Sbrt = Variable('INT', 'id5[P0]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            # 입력된 모델번호의 모델명을 가져온다.
            if 입력_모델번호 < 1 or 입력_모델번호 > 모델수:
                mov(1, 입력_모델번호)
            if 현재_모델번호 <=0 :
                mov(1, 현재_모델번호)
            if 첫스캔:
                mov(0, 이전입력)
            if 입력_모델번호 != 이전입력:
                call(SelectName.Sbrt, 입력_모델번호)
                mov(입력_모델번호, 이전입력)
                
            # 모델정보를 올린다.
            # 모델을 변경하는 것이므로 조건이 맞을 때만 가능하다.
            if p(자동변경요청):rst(자동변경완료)
            if p(자동저장요청):rst(자동저장완료)
            if 구역.정지 or 자동변경요청 or (not 구간자동 and 실행스텝없음) :
                out(변경가능)
            if (not 읽기버튼 and not 쓰기버튼 and not 복사버튼 and not 이름변경버튼 and not 자동변경요청) and i()  :
                out(작업중)
            if 변경가능 and 읽기버튼 :
                out(읽기지연, 15)
            if 읽기지연 or (자동변경요청 and not 자동변경완료):
                if 변경가능:
                    callp(LoadModel.Sbrt, 입력_모델번호)
                    out(읽기램프)
            
            # 모델정보를 저장한다.
            if 쓰기버튼 or (자동저장요청 and not 자동저장완료):
                out(쓰기지연, 15)
                if 쓰기지연 or 자동저장요청:
                    callp(SaveModel.Sbrt, 현재_모델번호)
                    if 현재_모델번호 == 입력_모델번호:
                        mov(0, 이전입력)
                    out(쓰기램프)
                    if 자동저장요청:out(자동저장완료)
                    
            # 모델정보를 복사한다.
            if 복사버튼:
                out(복사지연, 15)
                if 복사지연:
                    callp(SaveModel.Sbrt, 입력_모델번호)
                    out(복사램프)
            # 모델명을 바꾼다.
            if 이름변경버튼:
                out(이름변경지연, 15)
                if 이름변경지연:
                    callp(RenameModel.Sbrt)
                    out(이름변경램프)
                    
            # 모델검색
            if 모델찾기요구 and not 모델찾기완료 and not 모델등록이상:
                call(ModelSearch.Sbrt)
            ret()
    Main = Main()
    
    class SelectName(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P1]')
        #Sbrt = Variable('INT', 'id5[P1]')
    
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #mov(테이블_제품크기[ZZ1], 입력_제품크기)
                bmov(저장_모델명[ZZ1], 입력_모델명, 10)
            ret()
    SelectName = SelectName()
    
    # 모델 불러오기
    class LoadModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P2]')
        #Sbrt = Variable('INT', 'id5[P2]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                mov(입력_모델번호,현재_모델번호)
                bmov(저장_모델명[ZZ1], 현재_모델명, 10)
                call(Unpack.Sbrt)
                if 자동변경요청:
                    set(자동변경완료)
            ret()
    LoadModel = LoadModel()
    
    #모델저장
    class SaveModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P3]')
        #Sbrt = Variable('INT', 'id5[P3]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt)
                #bmov(현재_모델명, 이름표_모델명[Z0], 10)
                bmov(현재_모델명, 저장_모델명[ZZ1], 10)
                #bmov(현재_제품크기, 버퍼_제품크기, 2)
                call(Pack.Sbrt)
                #bmov(버퍼_모델번호, 테이블_모델번호[ZZ1], 전체크기)
                #mov(FD0, 테이블_모델번호[ZZ1])
            ret()
    SaveModel = SaveModel()
    
    # 모델번호 확인
    class ModelIndex(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P4]')
        #Sbrt = Variable('INT', 'id5[P4]')
    
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if FD0 < 1 or FD0 > 모델수:
                mov(1, FD0)
            if true:
                #이름표를 서보데이터 저장영역으로 변경... 10100,10200
                mul(수량, 20,위치크기) 
                fmov(0, DummyWord00, 6)
                sub(FD0, 1, Z0)
                mov(Z0, DummyWord00)
                mul(Z0, 20, Z0)
                dmul(DummyWord00, 버퍼크기, DummyWord02)
                dmov(DummyWord02, Z1)
                
            ret()
    ModelIndex = ModelIndex()
    
    # 모델이름 변경
    class RenameModel(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P5]')
        #Sbrt = Variable('INT', 'id5[P5]')
        @logic
        #@logic()
        def emit_control(self, code):
            Sbrt
            if true:
                call(ModelIndex.Sbrt, 이름변경_모델번호)
                #bmov(입력_모델명, 이름표_모델명[Z0], 10)
                #bmov(입력_모델명, 테이블_모델명[ZZ1], 10)
                bmov(이름변경_모델명, 저장_모델명[ZZ1], 10)
                
            if 이름변경_모델번호 == 현재_모델번호:
                bmov(이름변경_모델명, 현재_모델명, 10)
                bmov(이름변경_모델명, 현재_모델명, 10)
            ret()
    RenameModel = RenameModel()
    
    # 모델검색
    class ModelSearch(FaDataUnit):
        Sbrt = Variable('INT', 'Pointer[P6]')
        #Sbrt = Variable('INT', 'id5[P6]')
        #@logic()
        @logic
        def emit_control(self, code):
            Sbrt
            if true:
                rst(Z10)
                rst(Z11)
                rst(찾기_모델번호)
                rst(모델찾기완료)
                rst(모델변경완료)
            'for', 모델수
            # 모델이름이 문자 0보다 커야 함다:
            if true:mov(1,DummyWord40)
            if 모델정보 > H4141 and not 모델찾기완료:
                # 모델비교는 14자리(7워드만)
                'bkcmp<>', 모델정보, 저장_모델명[Z11], DummyBitWord40, 7
            # 비교는 14자리만 한다.
            if true:bkrst(d440.E,2)
            if DummyWord40 == 0:
                set(모델찾기완료)
                add(Z10,1,찾기_모델번호)
            if true:
                out(Dummy47)
                inc(z10)
                mul(Z10,버퍼크기, Z11)
            next()
            
#v22 Model찾기            
#            if true:
#                rst(D900)
#                mov(0, 공용모델불가)
#            'for', 모델수_1
#            if 공용모델사용 and (모델정보[5] == 공용모델불가[D900]) and (0 != 모델정보[5]) and (H2020 != 모델정보[5]) and ( 0 != 공용모델불가[D900]):
#                mov(1, 공용모델불가)
#            if true:
#                add(1, D900)
#            next()

            if 공용모델사용 and not 모델찾기완료:
                if OM65 or OM75 or OM77:set(모델찾기완료) 
                if OM65:mov(공용모델65,찾기_모델번호)
                if OM75: mov(공용모델75,찾기_모델번호)
                if OM77: mov(공용모델77,찾기_모델번호)
            if 찾기_모델번호 < 1 or 찾기_모델번호 > 105:rst(모델찾기완료)
            if not 모델찾기완료: set(모델등록이상)
            if 모델찾기완료:mov(찾기_모델번호, 입력_모델번호)
            ret()
    ModelSearch = ModelSearch()
    
#=======================================
# 
#=======================================
   
class FaDummyModelSystem(FaDataUnit):
    읽기지연 = Variable('TIMER')
    쓰기지연 = Variable('TIMER')
    복사지연 = Variable('TIMER')
    이름변경지연 = Variable('TIMER')

# 사용자타이머
class FaScanTimer(FaDataUnit):
    Sbrt = Variable('POINTER', 'P190')

    CurrScan_ms = Variable('INT', 'SD520')
    CurrScan_us = Variable('INT', 'SD521')

    ScanTime_100ms = Variable('INT', 'D190')
    RestTime_us = Variable('DINT', 'D192')
    ScanTime_us = Variable('DINT', 'D194')

    @logic
    def emit_control(self, code):
        Sbrt
        if true:
            mul(CurrScan_ms, 1000, ScanTime_us)
            add(CurrScan_us, ScanTime_us)
            dadd(ScanTime_us, RestTime_us)
            ddiv(RestTime_us, 100000, ScanTime_100ms)
        ret()

    @logic
    def emit_적산(self, code, 값):
        add(ScanTime_100ms, 값)

# 구분 텍타임
class FaTactTime(FaDataUnit):
    항목수 = 8
    버퍼크기 = Variable('INT', 'K40')
    Sbrt = Variable('INT', 'id[P0]')
    측정값 = Variable('INT', 'id[D0]', 10)

    측정버퍼 = Variable('INT', 'id[D10]')
    측정 = Variable('BOOL', 'id[M0]', 10)
    측정시작 = Variable('BOOL', '측정[M0]')

    def emit_측정조건(self, code):
        pass

    def emit_시간적산(self, code, n):
        code.logic('add(사용자타이머.ScanTime_100ms, 측정값[{}])'.format(n), self)


    def emit_측정시간(self, code):
        src = []
        for i in range(1, self.항목수 + 1):
            src.append('if 측정[{0}]: 시간적산({0})'.format(i))
        code.logic('\n'.join(src), self)

    @logic
    def emit_control(self, code):
        Sbrt
        측정조건()
        if 측정시작:
            bmov(측정값, 측정버퍼, 버퍼크기)
            fmov(0, 측정값, 10)
        if true:
            시간적산(0)  # 전체시간
        측정시간()
        if 측정[1][K2M0] == 0:
            시간적산(9)  # 대기시간
        ret()

# 전체동작에 대한 TactTime
class FaTactTime2(FaDataUnit):
    항목수 = 8
    버퍼크기 = Variable('INT', 'K9')
    Sbrt = Variable('INT', 'id[P0]')
    측정값 = Variable('INT', 'id[D0]', 1)
    측정버퍼 = Variable('INT', 'id[D1]')
    측정 = Variable('BOOL', 'id[M0]', 10)
    측정시작 = Variable('BOOL', '측정[M0]')

    def emit_측정조건(self, code):
        pass

    def emit_시간적산(self, code, n):
        code.logic('add(사용자타이머.ScanTime_100ms, 측정값[{}])'.format(n), self)

    #def emit_측정시간(self, code):
    #    src = []
    #    for i in range(1, self.항목수 + 1):
    #        src.append('if 측정[{0}]: 시간적산({0})'.format(i))
    #    code.logic('\n'.join(src), self)

    @logic
    def emit_control(self, code):
        Sbrt
        측정조건()
        if 측정시작:
            if 측정값 > 9999 or 측정값 < 0: mov(9999,측정값)
            bmov(측정값, 측정버퍼, 버퍼크기)
            fmov(0, 측정값, 1)
        if true:
            시간적산(0)  # 전체시간
        #측정시간()
        #if 측정[1][K2M0] == 0:
        #    시간적산(9)  # 대기시간
        ret()

        #작업자 작업시간측정
class FaTactTime3(FaDataUnit):
    항목수 = 8
    버퍼크기 = Variable('INT', 'K9')
    Sbrt = Variable('INT', 'id[P0]')
    측정값 = Variable('INT', 'id[D0]', 1)
    측정버퍼 = Variable('INT', 'id[D1]')
    측정 = Variable('BOOL', 'id[M0]', 10)
    측정시작 = Variable('BOOL', '측정[M0]')

    def emit_측정조건(self, code):
        pass

    def emit_시간적산(self, code, n):
        code.logic('add(사용자타이머.ScanTime_100ms, 측정값[{}])'.format(n[1:]), self)

    #def emit_측정시간(self, code):
    #    src = []
    #    for i in range(1, self.항목수 + 1):
    #        src.append('if 측정[{0}]: 시간적산({0})'.format(i))
    #    code.logic('\n'.join(src), self)

    @logic
    def emit_control(self, code):
        Sbrt
        측정조건()

        if 도착확인:
            mov(검사시간_T,측정값)
        if 측정시작:
            bmov(측정값, 측정버퍼, 버퍼크기)
        # 전체시간
        #측정시간()
        #if 측정[1][K2M0] == 0:
        #    시간적산(9)  # 대기시간
        ret()

        #작업자 작업시간측정
class FaTactTime4(FaDataUnit):
    항목수 = 8
    버퍼크기 = Variable('INT', 'K9')
    Sbrt = Variable('INT', 'id[P0]')
    측정값 = Variable('INT', 'id[D0]', 1)
    측정버퍼 = Variable('INT', 'id[D1]')
    측정 = Variable('BOOL', 'id[M0]', 10)
    측정시작 = Variable('BOOL', '측정[M0]')

    def emit_측정조건(self, code):
        pass

    def emit_시간적산(self, code, n):
        code.logic('add(사용자타이머.ScanTime_100ms, 측정값[{}])'.format(n), self)


    def emit_측정시간(self, code):
        src = []
        for i in range(1, self.항목수 + 1):
            src.append('if 측정[{0}]: 시간적산({0})'.format(i))
        code.logic('\n'.join(src), self)

    @logic
    def emit_control(self, code):
        Sbrt
        측정조건()
        if 측정시작:
            bmov(측정값, 측정버퍼, 버퍼크기)
            fmov(0, 측정값, 1)
        if true:
            시간적산(0)  # 전체시간

        ret()
class FaTactTime44(FaDataUnit):
    항목수 = 8
    버퍼크기 = Variable('INT', 'K9')
    Sbrt = Variable('INT', 'id[P0]')
    측정값 = Variable('INT', 'id[D0]', 1)

    측정버퍼 = Variable('INT', 'id[D1]')
    측정 = Variable('BOOL', 'id[M0]', 10)
    측정시작 = Variable('BOOL', '측정[M0]')

    def emit_측정조건(self, code):
        pass

    def emit_시간적산(self, code, n):
        code.logic('add(사용자타이머.ScanTime_100ms, 측정값[{}])'.format(n), self)

    def emit_측정시간(self, code):
        src = []
        for i in range(1, self.항목수 + 1):
            src.append('if 측정[{0}]: 시간적산({0})'.format(i))
        code.logic('\n'.join(src), self)

    @logic
    def emit_control(self, code):
        Sbrt
        측정조건()
        if 측정시작:
            bmov(측정값, 측정버퍼, 버퍼크기)
            fmov(0, 측정값, 1)
        if true:
            시간적산(0)  # 전체시간
        측정시간()
        ret()
        
class PalletData(FaDataUnit):
    #구간정보 = Variable('INT', 'id[R8]')
    Sbrt = Variable('POINTER', 'P150')
    @logic
    def emit_control(self, code):
        Sbrt
        if true:
            bmov(구간.불량정보, Data, 15)
        ret()
class FaCarrierData(FaDataUnit):
    #구간정보 = Variable('INT', 'id[R8]')
    #Carrier_ID  = Variable('INT', 'id9[ZR40]')
    Car_ID= Variable('INT', 'id[ZR0]') #아스키들어옴
    Car_ID_Cal = Variable('INT', 'id[ZR10]') #아스키를 부동소수점 으로 변환
    Car_ID_No = Variable('INT', 'id[ZR20]') #아스키를 부동소수점 으로 변환

    정보시작 = Variable('INT', 'id[ZR0]') #아스키를 부동소수점 으로 변환
    DEVICE_ID = Variable('INT', 'id[ZR100]')
    Sbrt = Variable('POINTER', 'P1400')
    Index_No =  'K1000Z0'
    @logic
    def emit_control(self, code):
        Sbrt
        if true:
            bmov(CARRIER_ID , Car_ID , 3)
            'EVAL', Car_ID, Car_ID_Cal
            'INT2FLT', Car_ID_Cal, Car_ID_No
        if true:
            fmov(0, DummyWord00, 2)
            rst(z0)
            rst(z1)
            rst(z2)
            rst(z3)
        'for', 150
        if Car_ID_No == Index_No : 
            bmov(경로정보_1 , 정보시작[ZZ2], 100)
            bmov(DEVICEID[0], DEVICE_ID[ZZ2] , 400)

        if true:
            'd+', 500, DummyWord00
            dmov(DummyWord00, Z2)
            inc(Z0)
        next()
        if true :
            rst(Carrier_Data_Req)
        ret()
        
        


