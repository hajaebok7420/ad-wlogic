from .core import *
from .utils import to_zerohex


class FaServoUnit(FaUnit):
    def emit_main(self, code):
        with code.target('servo'):
            return super().emit_main(code)

class SERVO_위치확인(FaUnit):
    현재위치 = Variable('DINT', 'd')
    실행위치 = Variable('DINT', 'd')
    편집위치 = Variable('DINT', 'd')
    명령번호 = Variable('INT', 'd')
    위치번호 = Variable('INT', 'd')
    명령_상태 = Variable('INT', 'd')

    위치명령 = Variable('BOOL', '명령_상태.0')
    위치확인 = Variable('BOOL', '명령_상태.1')
    위치버튼 = Variable('BOOL', '명령_상태.2')
    위치램프 = Variable('BOOL', '명령_상태.3')
    근접확인 = Variable('BOOL', '명령_상태.4')
    #이동안전 = Variable('BOOL', '명령_상태.B')
    이동불가 = Variable('BOOL', '명령_상태.C')
    직전명령 = Variable('BOOL', '명령_상태.5')
    명령발생 = Variable('BOOL', '명령_상태.6')
    명령취소 = Variable('BOOL', '명령_상태.7')
    원점 = Variable('BOOL', '명령_상태.8')
    상대이동선택 = Variable('BOOL', '명령_상태.9')
    위치명령종료 = Variable('BOOL', '명령_상태.A')
    명령시작주소 = Variable('DINT', 'd')
    이동량 = Variable('DINT', 'd')

    def emit_control(self, code):
        with code:
            # 위치값 비교 (위치확인)
            if 원점  and d(실행위치 == 편집위치):
                out, 위치확인
            if 위치확인 or (위치명령 and 보통깜빡이):
                out, 위치램프
            if true:
                dsub, 실행위치, 현재위치, 이동량
            # if d(이동량 < 0):
            #     dneg, 이동량
            if ((d(이동량 > -10000) and d(이동량 < 10000)) ) and 원점  :
                out, 근접확인
            #if not 구간수동금지 and (위치버튼 or 동시위치버튼):
            if 위치버튼:
                ff, 위치명령
            if 명령발생:
                fmov, 0, AT(명령시작주소), 10
            if 위치명령:
                rst, 상대이동선택
                mov, 위치번호, 명령번호
            if 명령취소 and 명령번호 == 위치번호:
                mov, 0, 명령번호
            if 위치확인 or 위치명령종료:
                rst, 위치명령

class SERVO_MainSystem(FaServoUnit):
    # 근접확인_P = Variable('LABEL', 'p')
    위치확인_P = Variable('LABEL', 'p')
    위치확인 = let(SERVO_위치확인)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.use_index = False
        self._new_pool('p', 400)
        self._new_pool('d', 600)

    # def emit_근접확인_서브루틴(self, code):
    #     with code:
    #         ';*근접확인'
    #         ';* FD0: 현재위치'
    #         ';* FD1: 비교위치'
    #         ';* FY2: 결과'
    #         현재위치 = '%FD0'
    #         비교위치 = '%FD1'
    #         결과 = '%FY2'
    #         근접확인_P
    #         if true:
    #             dsub(비교위치, 현재위치, 이동량)
    #         # if 이동량 < 0:
    #         #     dneg(이동량)
    #         # if 이동량 < 200:
    #         #     out(결과)
    #         if d(이동량 > -200) and d(이동량 < 200):
    #             out(결과)
    #         ret,

    # def emit_근접확인(self, code, 기준위치, 비교위치, 결과):
    #     with code:
    #         call, 근접확인_P, 기준위치, 비교위치, 결과

    def emit_위치확인_서브루틴(self, code):
        with code:
            ';*위치확인'
            위치확인_P
            위치확인.control()
            ret,

            # # 위치값 비교 (위치확인)
            # f';*{self.lpno}-{self.pno}'
            # if 위치확인인수.원점 and d(위치확인인수.현재위치 == 위치확인인수.실행위치):
            #     out(위치확인)
            # if 위치확인 or (위치명령 and 보통깜빡이):
            #     out(위치램프)
            # # if true:
            # #     dsub(실행위치, 현재위치, 이동량)
            # # if 이동량 < 0:
            # #     dneg(이동량)
            # # # 위치근접
            # # if 이동량 < 200:
            # #     out(근접확인)
            # SERVOSYS.근접확인(현재위치, 실행위치, 근접확인)
            # if not 구간수동금지 and (위치버튼 or 동시위치버튼):
            #     ff(위치명령)
            # if p(위치명령):
            #     fmov, 0, 명령시작, 10
            #     set, 위치명령
            # if 위치명령:
            #     rst(상대이동선택)
            #     mov(위치번호, 명령번호)
            # if f(위치명령) and 명령번호 == 위치번호:
            #     mov(0, 명령번호)
            # if 위치확인 or 위치명령종료:
            #     rst(위치명령)

    def emit_control(self, code):
        pass
        # with code.subroutine():
        #     # self.emit_근접확인_서브루틴(code)
        #     self.emit_위치확인_서브루틴(code)


class 위치표(FaServoUnit):
    실행위치 = Variable('DINT', 'id[ZR0]')
    실행속도 = Variable('DINT', 'id[ZR1000]')
    
    편집위치 = Variable('DINT', 'id[D0]')
    편집속도 = Variable('DINT', 'id[D1000]')
    
    이전위치 = Variable('DINT', 'id[D2000]')
    블록크기 = Variable('INT', 'K100')

    버튼 = Variable('BOOL', 'bid[M0]')
    램프 = Variable('BOOL', 'bid[L0]')
    동시버튼 = Variable('BOOL', 'bid[M100]')
    동시램프 = Variable('BOOL', 'bid[L100]')
    # 버튼 = Variable('DINT', 'id[R400.0]')
    # 램프 = Variable('DINT', 'id[R410.0]')
    # 동시버튼 = Variable('DINT', 'id[R420.0]')
    # 동시램프 = Variable('DINT', 'id[R430.0]')

    선택버튼 = Variable('BOOL', 'M1041', local=False)
    설정요청 = Variable('BOOL', 'T1041', local=False)

    명령 = Variable('INT', 'd')
    상태 = Variable('INT', 'd')

    편집시작명령 = Variable('BOOL', '명령.0')
    편집적용명령 = Variable('BOOL', '명령.1')

    편집시작확인 = Variable('BOOL', '상태.0')
    편집적용확인 = Variable('BOOL', '상태.1')


    def __init__(self, *args, count=100, **kwargs):
        super().__init__(*args, **kwargs)
        self.count = count
        self._필드별배열_초기화(count)
        self.동시버튼 = Variable('BOOL', f'bid[M{count}]')
        self.동시램프 = Variable('BOOL', f'bid[L{count}]')

    def post_init(self, **kwds):
        servosys = self.lookup_value('SERVOSYS')
        self._set_pool('d', servosys._get_pool('d'))
        return True

    def _필드별배열_초기화(self, count):
        """필드별 배열
        필드별로 디바이스를 구분해서 사용한다.
        """
        addr = 0
        size = count * 2
        self.실행위치 = Variable('DINT', f'id[R{addr}]'); addr += size
        self.실행속도 = Variable('DINT', f'id[R{addr}]'); addr += size
        addr = 0
        self.편집위치 = Variable('DINT', f'id[D{addr}]'); addr += size
        self.편집속도 = Variable('DINT', f'id[D{addr}]'); addr += size
        self.이전위치 = Variable('DINT', f'id[D{addr}]'); addr += size
        self.블록크기 = Variable('INT', f'K{size}')

    def emit_편집시작(self, code):
        with code:
            bmov, 실행위치, 편집위치, 블록크기
            bmov, 실행속도, 편집속도, 블록크기

    def emit_편집적용(self, code):
        with code:
            bmov, 편집위치, 실행위치, 블록크기
            bmov, 편집속도, 실행속도, 블록크기

    def emit_control(self, code):
        with code:
            if 선택버튼:
                out, 설정요청, 30
                if 설정요청:
                    rst, 선택버튼
                    
            if 편집시작명령:
                if not 편집시작확인:
                    편집시작()
                out, 편집시작확인
                
                rst, 편집시작명령
                
            if 편집적용명령 or 설정요청:
                if not 편집적용확인:
                    편집적용()
                out, 편집적용확인
                rst, 편집적용명령

# 터치에서 서보 위치버튼 누르면 표시되는 스위치 색상 다르게 하기 위함.
#class 터치표(FaServoUnit):
#    램프 = Variable('DINT', 'id[L0]')

#==============================================================================================
# 
#==============================================================================================


# Servo Ready 및 Servo On IO 신호
class SERVO_Base_Module(FaServoUnit):
    _modules_ = {}

    Ready = Variable('BOOL', 'io[X0]')
    PLCReady = Variable('BOOL', 'io[Y0]')
    ServoOn = Variable('BOOL', 'io[Y1]')

    def __new__(cls, *args, module=0, **kwargs):
        self = super().__new__(cls)
        SERVO_Base_Module._modules_[module] = self
        return self

    def __init__(self, *args, module=0, **kwargs):
        super().__init__(*args, **kwargs)
        self.module = module
        self.io = module * 0x10

    def emit_control(self, code):
        with code:
            if true:
                out, PLCReady
            if Ready:
                out, ServoOn

FaServoModule = SERVO_Base_Module


class SERVO_QD75D_Module(SERVO_Base_Module):
    def emit_control(self, code):
        with code:
            if true:
                out(PLCReady)


class SERVO_QD77_Module(SERVO_Base_Module):
    pass


class SERVO_Base_Axis(FaServoUnit, NamelessMixin):
    Pr = Variable('INT')
    Md = Variable('INT')
    Cd = Variable('INT')
    Da = Variable('INT')
    Cx = Variable('INT')

    Pr8_속도제한값 = Variable('DINT', 'Pr[G10]')
    Pr9_가속시간0 = Variable('DINT', 'Pr[G12]')
    Pr10_감속시간0 = Variable('DINT', 'Pr[G14]')

    Md20_이송현재값 = Variable('DINT', 'Md[G800]')
    Md22_전송속도 = Variable('DINT', 'Md[G804]')
    Md23_축에러번호 = Variable('INT', 'Md[G806]')
    Md24_축경고번호 = Variable('INT', 'Md[G807]')
    Md26_축동작상태 = Variable('INT', 'Md[G809]')
    Md30_외부입력신호 = Variable('INT', 'Md[G816]')
    Md31_스테이터스 = Variable('INT', 'Md[G817]')
    Md108_서보Status  = Variable('INT', 'Md[G877]')
    Md109_회생부하율 = Variable('INT', 'Md[G878]')
    Md110_실효부하율 = Variable('INT', 'Md[G879]')
    Md111_피크부하율 = Variable('INT', 'Md[G880]')

    Cd3_위치결정기동No = Variable('INT', 'Cd[G1500]')
    Cd3_축에러리셋 = Variable('INT', 'Cd[G1502]')
    Cd17_조그속도 = Variable('DINT', 'Cd[G1518]')
    Cd100_서보오프지령 = Variable('DINT', 'Cd[G1551]')

    Da1_운전패턴 = Variable('INT', 'Da[G2000]')
    Da6_지령속도 = Variable('INT', 'Da[G2004]')
    Da8_위치결정No = Variable('INT', 'Da[G2006]')
    Da10_M코드 = Variable('INT', 'Da[G2001]')

    에러검출신호 = Variable('BOOL', 'io1[X8]')
    동작중신호 = Variable('BOOL', 'io1[X0C]')
    기동완료신호 = Variable('BOOL', 'io1[X10]')
    위치결정완료신호 = Variable('BOOL', 'io1[X14]')

    축정지신호 = Variable('BOOL', 'io1[Y4]')
    정전조그신호 = Variable('BOOL', 'io2[Y8]')
    역전조그신호 = Variable('BOOL', 'io2[Y9]')
    위치결정기동신호 = Variable('BOOL', 'io1[Y10]')

    브레이크해제신호 = Variable('BOOL', 'brake')

    def __init__(self, *args, module=0, axis=1, brake=None,   **kwargs):
        super().__init__(*args, **kwargs)
        self.module = module
        self.module_xx = to_zerohex(module)
        self.axis = axis - 1
        self.brake = brake

        self.io = module * 0x10
        self.io1 = self.io + self.axis
        self.io2 = self.io + self.axis * 2

        self.Pr = self.Pr.copy(f'U{self.module_xx},G{self.axis * 150}')
        self.Md = self.Md.copy(f'U{self.module_xx},G{self.axis * 100}')
        self.Cd = self.Cd.copy(f'U{self.module_xx},G{self.axis * 100}')
        self.Cx = self.Cx.copy(f'U{self.module_xx},G{self.axis * 10}')
        self.Da = self.Da.copy(f'U{self.module_xx},G{self.axis * 6000}')

        self.부하율정보사용 = True
        self.드라이버별신호사용 = False
        self.브레이크사용 = self.brake is not None

    def emit_서보입력(self, code):
        pass

    def emit_서보출력(self, code):
        pass

    def emit_서보부하율(self, code):
        if self.부하율정보사용:
            with code:
                mov, Md109_회생부하율, 회생부하
                mov, Md110_실효부하율, 부하율
                mov, Md111_피크부하율, 최대부하

class SERVO_QD75D_Axis(SERVO_Base_Axis):
    서보알람신호 = Variable('BOOL', 'x[0]')  # B접점
    #서보온확인 = Variable('BOOL', 'x[1]')  # B접점
    서보온신호 = Variable('BOOL', 'y[0]')
    알람리셋신호 = Variable('BOOL', 'y[1]')

    def __init__(self, *args, module=0, axis=1, **kwargs):
        super().__init__(*args, module=module, axis=axis, **kwargs)

        self.부하율정보사용 = False
        self.드라이버별신호사용 = True

    def post_init(self, **kwds):
        self.모듈 = SERVO_Base_Module._modules_[self.module]
        return True

    def emit_서보입력(self, code):
        with code:
            if 동작중신호: out, 동작중
            if 에러검출신호 or not 축.서보알람신호: out, 이상
            if 상태[[3]]: out, 원점요구  # 원점복귀 요구 플래그
            if 상태[[9]]: out, 경고  # 축 경고 검출
            if 외부신호[[0]]: out, RLS램프
            if 외부신호[[1]]: out, FLS램프
            if 외부신호[[6]]: out, DOG램프
            if 모듈.Ready :
                out, ReadyOn
                if not 이상:
                    out, ServoOn
            if f(준비됨) or p(이상) or not 제어전원확인:
                set(원점리셋)
            if p(상태[[4]]):
                rst(원점리셋)
            if not 원점리셋 : out, 원점
            if 기동완료신호: out, 위치결정기동완료
    def emit_일반서보입력(self, code):
        with code:
            if 동작중신호: out, 동작중
            if 에러검출신호 or not 서보알람신호: out, 이상
            if 상태[[3]]: out, 원점요구  # 원점복귀 요구 플래그
            if 상태[[9]]: out, 경고  # 축 경고 검출
            if 외부신호[[0]]: out, RLS램프
            if 외부신호[[1]]: out, FLS램프
            if 외부신호[[6]]: out, DOG램프
            if Ready :
                out, ReadyOn
                if not 이상:
                    out, ServoOn
            if not 원점요구: out, 원점
            if 기동완료신호: out, 위치결정기동완료
    def emit_서보출력(self, code):
        with code:
            if 증가조그출력 or 증가조그명령:
                out, 정전조그신호
            if 감소조그출력 or 감소조그명령 :
                out, 역전조그신호
            if false:
               rst(증가조그버튼)
               rst(감소조그버튼)
               rst(증가조그명령)
               rst(감소조그버튼)
               rst(동시증가조그버튼)
               rst(동시감소조그버튼)


            if 정지요청:
                out, 축정지신호

            # 드라이버로 서보온 신호를 보낸다.
            ';*서보 드라이버 서보온'
            if 서보온출력:
                out, 서보온신호

            # 드라이버의 알람을 리셋시킨다.
            # TODO:
            # 드라이버가 아닌 축의 이상일 때도 할건지 확인이 필요하다.
            ';*서보 드라이버 알람'
            if 이상 or  not 서보알람신호:
                if 구역.리셋 or (개별리셋 and 보통깜빡이) :
                    out, 알람리셋신호


class SERVO_QD77MS4_Axis(SERVO_Base_Axis):
    # 캠동기 제어용
    #Cd380 = Variable('INT')
    #동기제어기동신호 = Variable('BOOL', 'Cd380[G0.0]')
	#
    #def __init__(self, *args, module=0, axis=1, **kwargs):
    #    super().__init__(*args, module=module, axis=axis, **kwargs)
	#
    #    self.Cd380 = self.Cd380.copy(f'U{self.module_xx},G36320')
    #    self.동기제어기동신호 = self.동기제어기동신호.copy(f'{self.동기제어기동신호.get()}[{self.axis}]')


    def emit_서보입력(self, code):
        with code:
            if 동작중신호: out, 동작중
            if 에러검출신호: out, 이상
            if 상태[[3]]: out, 원점요구  # 원점복귀 요구 플래그
            if 상태[[9]]: out, 경고  # 축 경고 검출
            if 외부신호[[0]]: out, RLS램프
            if 외부신호[[1]]: out, FLS램프
            if 외부신호[[6]]: out, DOG램프
            if 서보상태[[0]]: out, ReadyOn
            if 서보상태[[1]]: out, ServoOn
            if not 원점요구: out, 원점
            if 기동완료신호: out, 위치결정기동완료

    def emit_서보출력(self, code):
        with code:
            if 증가조그출력:
                out, 정전조그신호
            if 감소조그출력:
                out, 역전조그신호

            if false:
               rst(증가조그버튼)
               rst(감소조그버튼)
               rst(증가조그명령)
               rst(감소조그버튼)
               rst(동시증가조그버튼)
               rst(동시감소조그버튼)
            if 정지요청:
                out, 축정지신호
                
class SERVO_QD77MS16_Axis(SERVO_QD77MS4_Axis):
    Cx = Variable('INT')

    Pr8_속도제한값 = Variable('DINT', 'Pr[G10]')
    Pr9_가속시간0 = Variable('DINT', 'Pr[G12]')
    Pr10_감속시간0 = Variable('DINT', 'Pr[G14]')

    Md20_이송현재값 = Variable('DINT', 'Md[G2400]')
    Md22_전송속도 = Variable('DINT', 'Md[G2404]')
    Md23_축에러번호 = Variable('INT', 'Md[G2406]')
    Md24_축경고번호 = Variable('INT', 'Md[G2407]')
    Md26_축동작상태 = Variable('INT', 'Md[G2409]')
    Md30_외부입력신호 = Variable('INT', 'Md[G2416]')
    Md31_스테이터스 = Variable('INT', 'Md[G2417]')
    Md108_서보Status  = Variable('INT', 'Md[G2477]')
    Md109_회생부하율 = Variable('INT', 'Md[G2478]')
    Md110_실효부하율 = Variable('INT', 'Md[G2479]')
    Md111_피크부하율 = Variable('INT', 'Md[G2480]')

    Cd3_위치결정기동No = Variable('INT', 'Cd[G4300]')
    Cd3_축에러리셋 = Variable('INT', 'Cd[G4302]')
    Cd17_조그속도 = Variable('DINT', 'Cd[G4318]')
    Cd100_서보오프지령 = Variable('DINT', 'Cd[G4351]')
    Cd380_캠동기 = Variable('INT', 'Cd[G36320]')
    Da1_운전패턴 = Variable('INT', 'Da[G6000]')
    Da9_드웰타임 = Variable('INT', 'Da[G6002]')
    Da20_보간대상축 = Variable('INT', 'Da[G6003]')
    Da6_지령속도 = Variable('INT', 'Da[G6004]')
    Da8_위치결정No = Variable('INT', 'Da[G6006]')
    Da10_M코드 = Variable('INT', 'Da[G6001]')

    동작중신호 = Variable('BOOL', 'io1[X10]')

    Cd180_축정지 = Variable('DINT', 'Cx[G30100]')
    Cd181_정전조그 = Variable('DINT', 'Cx[G30101]')
    Cd182_역전조그 = Variable('DINT', 'Cx[G30102]')
    위치결정기동신호 = Variable('BOOL', 'io1[Y10]')

    def __init__(self, *args, module=0, axis=1, **kwargs):
        super().__init__(*args, module=module, axis=axis, **kwargs)

        self.Da = self.Da.copy(f'U{self.module_xx},G{self.axis * 1000}')

    def emit_서보입력(self, code):
        with code:
            if 동작중신호: out, 동작중
            if 상태[[13]]: out, 이상  # 에러 검출
            if 상태[[3]]: out, 원점요구  # 원점복귀 요구 플래그
            if 상태[[9]]: out, 경고  # 축 경고 검출
            if 상태[[14]]: out, 위치결정기동완료  # 기동완료신호
            #if 상태[[15]]: out()  # 위치결정완료신호
            if 외부신호[[0]]: out, RLS램프
            if 외부신호[[1]]: out, FLS램프
            if 외부신호[[6]]: out, DOG램프
            if 서보상태[[0]]: out, ReadyOn
            if 서보상태[[1]]: out, ServoOn
            if not 원점요구: out, 원점

    def emit_서보출력(self, code):
        with code:
            if     증가조그출력 or 증가조그명령: mov, 1, Cd181_정전조그
            if not 증가조그출력 and not 증가조그명령: mov, 0, Cd181_정전조그
            if     감소조그출력 or 감소조그명령: mov, 1, Cd182_역전조그
            if not 감소조그출력 and not 감소조그명령: mov, 0, Cd182_역전조그

            if     정지요청: mov, 1, Cd180_축정지
            if not 정지요청: mov, 0, Cd180_축정지


class SERVO_Power(FaServoUnit):
    전원확인신호 = Variable('BOOL', 'x[0]')
    전원출력신호 = Variable('BOOL', 'y[0]')

    전원확인 = Variable('BOOL', 'd')

    def append_axis(self, axis):
        pass

    def emit_control(self, code):
        with code:
            pass


#==============================================================================================
# 
#==============================================================================================


class FaGlobalPositionItem(FaServoUnit):
    위치번호 = Variable('INT', 'K1')
    실행위치 = Variable('DINT', '위치표.실행위치')
    실행속도 = Variable('DINT', '위치표.실행속도')
    편집위치 = Variable('DINT', '위치표.편집위치')
    편집속도 = Variable('DINT', '위치표.편집속도')
    이전위치 = Variable('DINT', '위치표.이전위치')
    표버튼 = Variable('DINT', '위치표.버튼')
    표램프 = Variable('DINT', '위치표.램프')
    동시표버튼 = Variable('BOOL', '위치표.동시버튼')

    위치명령 = Variable('BOOL', 'pid[D40.0]')
    
    위치확인 = Variable('BOOL', 'pid[d50.0]')
    위치버튼 = Variable('BOOL', 'pid[R40.0]')
    위치램프 = Variable('BOOL', 'pid[R50.0]')
    근접확인 = Variable('BOOL', 'pid[D60.0]')  # 티칭위치로부터 미세이동량 범위 안에 있는 경우
    이동불가 = Variable('BOOL', 'pid[D70.0]')  # 티칭위치로부터 미세이동량 범위 보다 클경우 개별적용하기위치여
    동시위치버튼 = Variable('BOOL', 'pid[R60.0]')
    개별위치확인 = Variable('BOOL', 'pid[R70.0]')
    
    def __init__(self, *args, pno=0, **kwargs):
        super().__init__(*args, **kwargs)
        self.pno = pno
        pno2 = pno * 2
        self.실행위치 = self.실행위치.copy(f'{self.실행위치.get()}[{pno2}]')
        self.실행속도 = self.실행속도.copy(f'{self.실행속도.get()}[{pno2}]')
        self.편집위치 = self.편집위치.copy(f'{self.편집위치.get()}[{pno2}]')
        self.편집속도 = self.편집속도.copy(f'{self.편집속도.get()}[{pno2}]')
        self.이전위치 = self.이전위치.copy(f'{self.이전위치.get()}[{pno2}]')
        self.표버튼 = self.표버튼.copy(f'{self.표버튼.get()}[{pno}]')
        self.표램프 = self.표램프.copy(f'{self.표램프.get()}[{pno}]')
        self.동시표버튼 = self.동시표버튼.copy(f'{self.동시표버튼.get()}[{pno}]')

    def setup(self, lpno):
        self.lpno = lpno
        self.위치번호 = self.위치번호.copy(f'K{lpno + 1}')
        self.위치명령 = self.위치명령.copy(f'{self.위치명령.get()}[{lpno}]')
        self.위치확인 = self.위치확인.copy(f'{self.위치확인.get()}[{lpno}]')
        self.위치버튼 = self.위치버튼.copy(f'{self.위치버튼.get()}[{lpno}]')
        self.위치램프 = self.위치램프.copy(f'{self.위치램프.get()}[{lpno}]')
        self.근접확인 = self.근접확인.copy(f'{self.근접확인.get()}[{lpno}]')
        self.이동불가 = self.이동불가.copy(f'{self.이동불가.get()}[{lpno}]')
        self.동시위치버튼 = self.동시위치버튼.copy(f'{self.동시위치버튼.get()}[{lpno}]')
        self.개별위치확인 = self.개별위치확인.copy(f'{self.개별위치확인.get()}[{lpno}]')

    def emit_position_comment(self, code, name):
        with code:
            f';*{self.lpno+1}:{name}:pno={self.pno}'

    def emit_위치등록_호출형식(self, code, name):
        self.emit_position_comment(code, name)
        with code:
            인수 = SERVOSYS.위치확인
            if true:
                dmov, 실행위치, 인수.실행위치
                mov, 위치번호, 인수.위치번호
            if 위치명령  : out, 인수.위치명령
            if p(위치명령): out, 인수.명령발생
            if f(위치명령): out, 인수.명령취소
            if not 구간수동금지 and (위치버튼 or 동시위치버튼):
                out, 인수.위치버튼
            call, SERVOSYS.위치확인_P
            if 인수.위치명령 : out, 위치명령
            if 인수.위치확인: out, 위치확인
            if 인수.위치램프: out, 위치램프
            if 인수.근접확인: out, 근접확인

    def emit_위치등록(self, code, name):
        self.emit_position_comment(code, name)
        with code:
            if 원점  and d(현재위치 == 실행위치) and not 동작중:
                out, 위치확인
            if 위치확인 or (위치명령 and 보통깜빡이):
                out, 위치램프
            if true:
                #dsub, 편집위치, 현재위치, 이동량
                dsub, 실행위치, 현재위치, 이동량
            # if d(이동량 < 0):
            #     dneg, 이동량
            if ((d(이동량 > -2000) and d(이동량 < 2000)) ) and 원점  :
                out, 근접확인
            # SERVOSYS.근접확인(현재위치, 실행위치, 근접확인)
            if not 구간수동금지 and (위치버튼 or 동시위치버튼):
                ff, 위치명령
            if 이동불가: 
                rst(위치명령)
                rst(위치버튼)
                rst(동시위치버튼)
            if p(위치명령) :
                # 모두 지우고, 이 명령만 남긴다.
                fmov, 0, 명령시작, 10
                set, 위치명령
            if 위치명령 and not 이동불가:
                rst, 상대이동선택
                mov, 위치번호, 명령번호
            if f(위치명령)and 명령번호 == 위치번호:
                mov, 0, 명령번호
            if 위치확인 or 위치명령종료:
                rst, 위치명령

    def emit_위치읽기(self, code, name):
        self.emit_position_comment(code, name)
        with code:
            명령번호 = '%FD0'
            목표위치 = '%FD1'
            목표속도 = '%FD2'
            if 명령번호 == 위치번호:
                if 편집속도 > 최대속도 :
                    dmov, 최대속도, 편집속도
                dmov, 실행속도, 운전속도

                dmov, 실행위치, 목표위치
                dmov, 운전속도, 목표속도

    def emit_위치티칭(self, code, name):
        self.emit_position_comment(code, name)
        with code:
            # 티칭 값이 변경이 돼면 이전 값을 저장
            #if 이전위치버튼:
            #    out(이전위치_T, 30)
            if 이전위치_T:# 위치값 != 이전위치:
                #out(이전위치램프)
                dmov, 실행위치, 이전위치
                
            # 개별 서보 편집위치를 실행위치에 적용 
            if 위치적용_T:
               dmov, 편집위치, 실행위치
                
            if 표버튼 or 동시표버튼:
                if false:
                    set, 위치표.선택버튼
                rst, 상대이동선택
                dmov, 실행위치, 이동위치
                # dmov(편집속도, 이동속도)
                if 위치표.설정요청 :
                    dmov, 현재위치, 편집위치
            if d(실행위치 == 현재위치) \
                    or (d(실행위치 == 이동위치) and not 상대이동선택 and 보통깜빡이):
                out, 표램프
            

            
class FaPositionDef(FaUnit):
    def __init__(self, *args, pno=0, count=1, **kwargs):
        super().__init__(*args, **kwargs)
        self.pno = pno
        self.count = count


class 절대위치(FaPositionDef):
    pass

class SERVO_위치제어(FaServoUnit):
    현재위치 = Variable('DINT', 'id[R0]')
    서보위치 = Variable('DINT', 'id[R2]')
    #수동속도 = Variable('DINT', 'id[R26]')
    수동속도 = Variable('DINT', 'K100000')
    자동속도 = Variable('DINT', 'id[R28]')
    버튼 = Variable('INT', 'id[R4]')
    버튼2 = Variable('INT', 'id[D18]')
    
    전원버튼 = Variable('BOOL', '버튼.0')
    원점버튼 = Variable('BOOL', '버튼.1')
    이동버튼 = Variable('BOOL', '버튼.2')
    정지버튼 = Variable('BOOL', '버튼.3')
    증가조그버튼 = Variable('BOOL', '버튼.4')
    감소조그버튼 = Variable('BOOL', '버튼.5')
    상대버튼 = Variable('BOOL', '버튼.6')
    #고속버튼 = Variable('BOOL', '버튼.7')
    #중속버튼 = Variable('BOOL', '버튼.8')
    #저속버튼 = Variable('BOOL', '버튼.9')
    원점지정버튼 = Variable('BOOL', '버튼.A')
    강제해제버튼 = Variable('BOOL', '버튼.B')
    이전위치버튼 = Variable('BOOL', '버튼.C')
    데이터셋버튼 = Variable('BOOL', '버튼.E')
    위치적용버튼 = Variable('BOOL', '버튼.F')
    
    고속버튼 = Variable('BOOL', '버튼2.7')
    중속버튼 = Variable('BOOL', '버튼2.8')
    저속버튼 = Variable('BOOL', '버튼2.9')
    
    동작램프 = Variable('INT', 'id[R5]')
    동작램프1 = Variable('INT', 'id[D19]')
    전원램프 = Variable('BOOL', '동작램프.0')
    원점버튼램프 = Variable('BOOL', '동작램프.1')
    이동램프 = Variable('BOOL', '동작램프.2')
    정지램프 = Variable('BOOL', '동작램프.3')
    증가조그램프 = Variable('BOOL', '동작램프.4')
    감소조그램프 = Variable('BOOL', '동작램프.5')
    상대램프 = Variable('BOOL', '동작램프.6')
    고속램프 = Variable('BOOL', '동작램프1.7')
    중속램프 = Variable('BOOL', '동작램프1.8')
    저속램프 = Variable('BOOL', '동작램프1.9')
    원점지정램프 = Variable('BOOL', '동작램프.A')
    강제해제램프 = Variable('BOOL', '동작램프.B')
    이전위치램프 = Variable('BOOL', '동작램프.C')
    데이터셋램프 = Variable('BOOL', '동작램프.E')
    위치적용램프 = Variable('BOOL', '동작램프.F')
    
    상태램프 = Variable('INT', 'id[R7]')
    준비됨램프 = Variable('BOOL', '상태램프.0')
    동작중램프 = Variable('BOOL', '상태램프.1')
    이상램프 = Variable('BOOL', '상태램프.2')
    원점램프 = Variable('BOOL', '상태램프.3')
    RLS램프 = Variable('BOOL', '상태램프.4')
    DOG램프 = Variable('BOOL', '상태램프.5')
    FLS램프 = Variable('BOOL', '상태램프.6')

    이상코드 = Variable('INT', 'id[R8]')
    경고코드 = Variable('INT', 'id[R9]')
    가속시간 = Variable('DINT', 'id[R10]')
    감속시간 = Variable('DINT', 'id[R12]')
    이동위치 = Variable('DINT', 'id[R14]')
    이동속도 = Variable('DINT', 'id[R16]')
    설비원점 = Variable('DINT', 'id[R18]')
    서보원점 = Variable('DINT', 'id[R20]')
    증가한계 = Variable('DINT', 'id[R22]')
    감소한계 = Variable('DINT', 'id[R24]')

    # # 위치버튼 = Variable('DINT', 'id[R26]')
    # # 위치램프 = Variable('DINT', 'id[R28]')
    # 위치버튼 = Variable('INT', 'id[R26]')
    # 위치램프 = Variable('INT', 'id[R28]')

    회생부하 = Variable('INT', 'id[R30]')
    부하율 = Variable('INT', 'id[R31]')
    최대부하 = Variable('INT', 'id[R32]')
    제한부하 = Variable('INT', 'id[R33]')
    부하경고 = Variable('INT', 'id[R34]')
    #현재속도 = Variable('DINT', 'id[R36]')

    #============================================
    # 동시동작
    #============================================
    동시동작 = Variable('BOOL', 'id[R36]')

    # 서보동시기동 조그
    동시전원버튼 = Variable('BOOL', 'id[R36.0]')
    동시원점버튼 = Variable('BOOL', 'id[R36.1]')
    동시이동버튼 = Variable('BOOL', 'id[R36.2]')
    동시정지버튼 = Variable('BOOL', 'id[R36.3]')
    동시증가조그버튼 = Variable('BOOL', 'id[R36.4]')
    동시감소조그버튼 = Variable('BOOL', 'id[R36.5]')
    동시상대버튼 = Variable('BOOL', 'id[R36.6]')
    동시고속버튼 = Variable('BOOL', 'id[R36.7]')
    동시중속버튼 = Variable('BOOL', 'id[R36.8]')
    동시저속버튼 = Variable('BOOL', 'id[R36.9]')
    동시원점지정버튼 = Variable('BOOL', 'id[R36.A]')
    동시강제해제버튼 = Variable('BOOL', 'id[R36.B]')
    동시동작금지발생 = Variable('BOOL', 'id[R36.C]')
    #
    개별동작 = Variable('BOOL', 'id[R36.F]')

    동기기동 = Variable('BOOL', 'id[R37]')
    동기상대1 = Variable('BOOL', 'id[R37.0]')
    동기상대2 = Variable('BOOL', 'id[R37.1]')
    동기상대3 = Variable('BOOL', 'id[R37.2]')
    동기상대4 = Variable('BOOL', 'id[R37.3]')
    동기상대5 = Variable('BOOL', 'id[R37.4]')
    동기상대6 = Variable('BOOL', 'id[R37.5]')
    동기상대7 = Variable('BOOL', 'id[R37.6]')
    동기상대8 = Variable('BOOL', 'id[R37.7]')
    동기상대9 = Variable('BOOL', 'id[R37.8]')
    동기상대10 = Variable('BOOL', 'id[R37.9]')
    동기상대11 = Variable('BOOL', 'id[R37.A]')
    동기상대12 = Variable('BOOL', 'id[R37.B]')
    동기상대13 = Variable('BOOL', 'id[R37.C]')
    동기상대14 = Variable('BOOL', 'id[R37.D]')
    동기상대15 = Variable('BOOL', 'id[R37.E]')
    동기상대16 = Variable('BOOL', 'id[R37.F]')


    # 동시위치버튼 = Variable('INT', 'id[R38]')
    # 동시표버튼 = Variable('INT', 'id[R39]')

    개별속도 = Variable('DINT', 'id[R88]')

    조그저속 = Variable('DINT', 'id[R90]')
    조그중속 = Variable('DINT', 'id[R92]')
    조그고속 = Variable('DINT', 'id[R94]')
    운전속도 = Variable('DINT', 'id[R96]')
    최고속도 = Variable('DINT', 'id[R98]')

    # -------------------------------------------
    # 이동버튼을 누를 시 최대속도 (10.000mm/s)
    최대속도비율 = Variable('DINT', 'K10000')
    기본속도비율 = Variable('DINT', 'K1')
    최대조그속도 = Variable('DINT', 'K100000')  # 25.0%

    PowerOn_T = Variable('TIMER')
    ServoOn_T = Variable('TIMER')
    BrakeOff_T = Variable('TIMER')
    동작금지해제_T = Variable('TIMER')
    정지확인_T = Variable('TIMER')
    원점버튼_T = Variable('TIMER')
    원점동기버튼_T = Variable('TIMER')
    원점지정버튼_T = Variable('TIMER')
    위치결정_T = Variable('TIMER')
    이전위치_T = Variable('TIMER')
    데이터셋_T = Variable('TIMER')
    위치적용_T = Variable('TIMER')
    서보오프알람 = Variable('ALARM')
    원점이상알람 = Variable('ALARM')
    서보이상알람 = Variable('ALARM')

    동작금지알람 = Variable('ALARM')
    최대부하알람 = Variable('ALARM')
    부하경고알람 = Variable('ALARM')
    서보위치알람 = Variable('ALARM')
    서보위치값알람 = Variable('ALARM')
    
    softlimit = Variable('ALARM')

    # -------------------------------------------
    #전원감지 = Variable('BOOL', 'x[X0]')
    #Power = Variable('BOOL', 'y[Y0]')
    #Brake = Variable('BOOL', 'y[Y1]')
    # -------------------------------------------

    PowerOn = Variable('BOOL', 'id[M0]')
    ReadyOn = Variable('BOOL', 'id[M1]')
    ServoOn = Variable('BOOL', 'id[M2]')
    BrakeOff = Variable('BOOL', 'id[M3]')

    전원확인 = Variable('BOOL', 'id[M10]')
    전원출력 = Variable('BOOL', 'id[M11]')
    브레이크출력 = Variable('BOOL', 'id[M12]')
    정지출력 = Variable('BOOL', 'id[M13]')
    서보온출력 = Variable('BOOL', 'id[M14]')

    증가이동금지 = Variable('BOOL', 'id[M16]')
    감소이동금지 = Variable('BOOL', 'id[M17]')
    # 서보 각 위치별 센서 부착 시 위치도착 후 센서 미 감지시 알람
    위치이상발생 = Variable('BOOL', 'id[M18]')
    # 서보 피크 부하율 설정치 보다 높을 때
    최대부하이상 = Variable('BOOL', 'id[M19]')

    정지요청 = Variable('BOOL', 'id[M20]')
    명령금지 = Variable('BOOL', 'id[M21]')
    저속조그허용 = Variable('BOOL', 'id[M22]')
    수동조작가능 = Variable('BOOL', 'id[M23]')
    동작금지발생 = Variable('BOOL', 'id[M24]')
    강제해제 = Variable('BOOL', 'id[M25]')
    위치결정기동완료 = Variable('BOOL', 'id[M26]')
    부하경고발생 = Variable('BOOL', 'id[M27]')
    서보위치값이상 = Variable('BOOL', 'id[M28]')
    
    DataLimit이상 = Variable('BOOL', 'id[M29]')

    위치결정요청 = Variable('BOOL', 'id[M80]')
    위치결정지령 = Variable('BOOL', 'id[M81]')
    위치결정완료 = Variable('BOOL', 'id[M82]')
    위치결정이상 = Variable('BOOL', 'id[M83]')
    위치결정중 = Variable('BOOL', 'id[M84]')
    원점수행중 = Variable('BOOL', 'id[M85]')
    위치결정가능 = Variable('BOOL', 'id[M86]')
    위치명령종료 = Variable('BOOL', 'id[M87]')
    위치결정확정 = Variable('BOOL', 'id[M88]')
    위치결정준비 = Variable('BOOL', 'id[M89]')
    증가이동 = Variable('BOOL', 'id[M90]')
    감소이동 = Variable('BOOL', 'id[M91]')
    미세이동 = Variable('BOOL', 'id[M92]')
    개별속도적용= Variable('BOOL', 'id[M93]')
    
    속도변경요청 = Variable('BOOL', 'id[M98]')
    
    준비됨 = Variable('BOOL', 'id[L0]')
    동작중 = Variable('BOOL', 'id[L1]')
    이상 = Variable('BOOL', 'id[L2]')
    원점 = Variable('BOOL', 'id[L3]')
    원점요구 = Variable('BOOL', 'id[L4]')
    개별리셋 = Variable('BOOL', 'id[L5]')
    원점리셋 = Variable('BOOL', 'id[L6]')
    경고 = Variable('BOOL', 'id[L9]')
    전원명령 = Variable('BOOL', 'id[L10]')
    RMS보고사용 = Variable('BOOL', 'id[L11]') #lee
    증가조그출력 = Variable('BOOL', 'id[L12]')
    감소조그출력 = Variable('BOOL', 'id[L13]')
    증가조그명령 = Variable('BOOL', 'id[L14]')
    감소조그명령 = Variable('BOOL', 'id[L15]')
    증가조그금지 = Variable('BOOL', 'id[L16]')
    감소조그금지 = Variable('BOOL', 'id[L17]')
    보간제어선택 = Variable('BOOL', 'id[L30]')
    상대이동선택 = Variable('BOOL', 'id[L33]')

    명령코드 = Variable('DINT', 'id[D0]')

    현재속도 = Variable('DINT', 'id[D4]')
    최대속도 = Variable('DINT', 'id[D6]')
    외부신호 = Variable('INT', 'id[D12]')
    상태 = Variable('INT', 'id[D13]')
    축상태 = Variable('INT', 'id[D14]')
    서보상태 = Variable('INT', 'id[D15]')

    계산속도 = Variable('DINT', 'id[D20]')  # 주의: DINT 곱하기를 하므로 4워드에 영향을 준다.
    조그속도 = Variable('DINT', 'id[D24]')
    조그실속 = Variable('DINT', 'id[D26]')

    명령번호 = Variable('INT', 'id[d30]')
    지령번호 = Variable('INT', 'id[d31]')
    명령속도 = Variable('DINT', 'id[d32]')
    명령위치 = Variable('DINT', 'id[d34]')

    실행번호 = Variable('INT', 'id[D80]')
    목표위치 = Variable('DINT', 'id[D82]')
    목표속도 = Variable('DINT', 'id[D84]')
    실행위치 = Variable('DINT', 'id[D86]')
    실행속도 = Variable('DINT', 'id[D88]')

    비교위치 = Variable('DINT', 'id[D90]')
    인터락조그속도 = Variable('DINT', 'id[D92]')
    이동량 = Variable('DINT', 'id[D94]')

    # 실제 동작은 FaPositionItem에서 정의된 것을 따르므로
    # 고치려면 FaPositionItem의 것을 고쳐야 한다.
    위치버튼 = Variable('INT', 'id[R40]', 10)
    위치램프 = Variable('INT', 'id[R50]', 10)
    동시위치버튼 = Variable('INT', 'id[R60]', 10)

    #
    명령시작 = Variable('INT', 'id[D40]')
    위치명령 = Variable('INT', 'id[D40]', 10)  # 티칭위치로부터 미세이동량 범위 안에 있는 경우
    #위치확인 = Variable('INT', 'id[30]', 10)
    
    # 서보위치 확인 (위치이상 알람 확인)
    위치워드 = Variable('INT', 'id[d50]')
    
    위치확인 = Variable('INT', 'id[d50]', 10)
    위치근접 = Variable('INT', 'id[D60]', 10)
    위치근접1 = Variable('INT', 'id[D70]', 10)
    위치읽기_P = Variable('LABEL', 'p')

    축 = None
    전원 = None

    def __init__(self, *args, axis, **kwargs):
        super().__init__(*args, **kwargs)
        axis.set_parent(self)
        self.축 = self.axis = axis

        self.설비원점사용 =  False
        self.천분률속도사용 = False

        self._init_position()

    def post_init(self, **kwds):
        servosys = self.lookup_value('SERVOSYS')
        self._set_pool('p', servosys._get_pool('p'))
        return True

    def _init_position(self):
        """위치정의유닛(FaPositionDef)을 위치유닛(FaGlobalPositionItem)으로 바꾼다
        정의유닛의 count가 1보다 크면
        정의할 때의 이름 'OO위치'에 'OO위치1', 'OO위치2'처럼 번호가 추가된다.
        """
        pdefs = {}
        varnames = list(self.symbols.keys())
        for varname in varnames:
            value = getattr(self, varname)
            if isinstance(value, FaPositionDef):
                pdefs[varname] = value

        self.pdict = {}
        # 정의된 순서대로 내부 위치번호를 부여한다.
        lpno = 0
        pclass = FaGlobalPositionItem
        for pname, pdef in pdefs.items():
            multi = pdef.count > 1
            pno = pdef.pno
            index = varnames.index(pname)
            del varnames[index]
            for i in range(pdef.count):
                name = f'{pname}{i+1:02d}' if multi else pname
                p = pclass(pno=pno, name=name, parent=self); pno += 1
                p.setup(lpno); lpno += 1
                self.pdict[name] = p
                setattr(self, name, p)
                varnames.insert(index, name); index += 1
        self.plist = list(self.pdict.values())
        self._reorder_symbols(varnames)

    def emit_서보정보(self, code):
        def _현재위치():
            if self.설비원점사용:
                with code:
                    dmov, 축.Md20_이송현재값, 서보위치
                    dsub, 서보위치, 서보원점, 현재위치
                    dadd, 설비원점, 현재위치
            else:
                with code:
                    dmov, 축.Md20_이송현재값, 현재위치
        with code:
            if true:
                _현재위치()
                dmov, 축.Md22_전송속도, 현재속도
                #'D/', 현재속도 , 60 , 현재속도
                dmov, 축.Pr8_속도제한값, 최대속도
                #'D/', 최대속도 , 60 , 최대속도
                mov, 축.Md23_축에러번호, 이상코드
                mov, 축.Md24_축경고번호, 경고코드
                mov, 축.Md30_외부입력신호, 외부신호
                mov, 축.Md31_스테이터스, 상태
                mov, 축.Md26_축동작상태, 축상태
                mov, 축.Md108_서보Status , 서보상태
                축.서보부하율()

    def emit_서보입력(self, code):
        with code:
            축.서보입력()

    def emit_서보출력(self, code):
        with code:
            축.서보출력()

    def emit_이전위치(self, code):
        with code:
            if 이전위치버튼:
                out(이전위치_T, 20)
                if 이전위치_T:
                    out(이전위치램프)
                    if false:set(위치표.편집적용명령)
                        
            #if false and f(이전위치_T):
            #    if not RMS보고사용 :
            #       set(ECM변경보고)
            #    if RMS보고사용 :
            #       set(RMS변경보고)
            
    def emit_위치적용(self, code):
        with code:
            if 위치적용버튼:
                out(위치적용_T, 30)
                if 위치적용_T:
                    #dmov, 편집위치, 실행위치
                    out(위치적용램프)
                    
    def emit_데이터셋(self, code):
        with code:
            if 데이터셋버튼:
                out(데이터셋_T, 50)
                if 데이터셋_T:
                    dmov, 서보위치, 서보원점
                    out(데이터셋램프)
                    
    def emit_위치등록(self, code):
        with code:
            if 명령번호 == 0 and p() or 정지요청:
                out, 위치명령종료  # 명령취소
        호출형식 = False
        if 호출형식:
            with code:
                인수 = SERVOSYS.위치확인
                if 위치명령종료: out, 인수.위치명령종료
                if 원점: out, 인수.원점
                if true:
                    dmov, 현재위치, 인수.현재위치
                    adrset, 명령시작, 인수.명령시작주소
                    mov, 명령번호, 인수.명령번호
                if 상대이동선택: out, 인수.상대이동선택
            for name, p in self.pdict.items():
                p.emit_위치등록_호출형식(code, name)
            with code:
                if true:
                    mov, 인수.명령번호, 명령번호
                if 인수.상대이동선택: out, 상대이동선택
        else:
            for name, p in self.pdict.items():
                p.emit_위치등록(code, name)

    def emit_위치티칭(self, code):
        for name, p in self.pdict.items():
            p.emit_위치티칭(code, name)

    def emit_위치읽기_서브루틴(self, code):
        self.emit_statement(code, '- 위치읽기')
        with code:
            ';* FD0: 명령번호'
            ';* FD1: 목표위치'
            ';* FD2: 목표속도'
            위치읽기_P
        for name, p in self.pdict.items():
            p.emit_위치읽기(code, name)
        with code:
            ret,

    def emit_위치읽기(self, code):
        with code:
            call, 위치읽기_P, 명령번호, 목표위치, 목표속도

    def emit_브레이크해제확인(self, code):
        if self.축.브레이크사용:
            with code:
                if PowerOn and ServoOn:
                    # 서보ON에 맞춰서 브레이크가 풀리므로
                    # 브레이크가 풀릴 때까지 ServoOn 신호를 지연시킨다.
                    out, ServoOn_T, 20
                    if ServoOn_T:
                        out, ServoOn
                if 브레이크출력:
                    # 브레이크가 완전히 풀리기를 기다린다.
                    out, BrakeOff_T, 5
                    if BrakeOff_T:
                        out, BrakeOff
        else:
            with code:
                if true:
                    out, BrakeOff

    def emit_브레이크처리(self, code):
        if not self.축.브레이크사용:
            # 브레이크가 없다.
            return

        with code:
            if 강제해제버튼 and not 구간수동금지:
                ff, 강제해제
            if 전원출력:
                rst, 강제해제
            if 강제해제:
                out, 강제해제램프

        if self.축.드라이버별신호사용:
            with code:
                # 서보온이 드라이버에 배선된 물리적인 신호인 경우
                if 서보온출력 or (not 전원출력 and 강제해제):
                    out, 브레이크출력
                    out, 축.브레이크해제신호
        else:
            with code:
                if (전원출력 and ServoOn) or (not 전원출력 and 강제해제):
                    out, 브레이크출력
                    out, 축.브레이크해제신호

    def emit_서보온처리(self, code):
        if self.축.드라이버별신호사용:
            with code:
                # 서보온이 드라이버에 배선된 물리적인 신호인 경우
                if 전원출력 and ServoOn:
                    out, 서보온출력
        else:
            with code:
                if PowerOn:
                    mov, 0, 축.Cd100_서보오프지령
                if not PowerOn:
                    mov, 1, 축.Cd100_서보오프지령
                if 개별동작:
                    mov,0, 동기기동
                #if true:
                #    mov, 동기기동, 축.Cd380_캠동기

    def emit_servo_control(self, code):
        with code:
            데이터셋()
            #위치적용()
            서보정보()
            if 개별동작:
                fmov, 0, 동시동작, 4
                mov, 0, 동기기동
            서보입력()

            if 전원출력:
                out, PowerOn_T, 10
                if PowerOn_T:
                    out, PowerOn
            브레이크해제확인()
            if PowerOn and ReadyOn and ServoOn and BrakeOff:
                out, 준비됨

        with code:
            # ========================================
            # 알람
            # ========================================

            # 동작금지는 자동으로 풀리기 때문에 아주 짧은 경우 놓칠 수 있다.
            # 서보에 대해서는 일단 발생한 금지는 3초간 유지시켜 상황을 판단할 수 있도록 한다.
            # 알람 자체만 유지되는 것이지 동작에 영향을 주지는 않는다.
            if 증가조그금지 or 감소조그금지 or 명령금지 or 최대부하이상:
                if 축.동작중 or 축.위치결정지령: #lee 
                    set(동작금지발생)
            else:
                out(동작금지해제_T, 30)
                if 동작금지해제_T:
                    rst(동작금지발생)
            if 구역.리셋 or 긴에러리셋 or (개별리셋 and 보통깜빡이) :
                mov(1, 축.Cd3_축에러리셋)

        if self.축.부하율정보사용:
            with code:
                # 서보최대부하 제한.
                if true:
                    limit, 30, 300, 제한부하, 제한부하
                    limit, 10, 300, 부하경고, 부하경고
                if 에러리셋:
                    rst, 최대부하이상
                    rst, 부하경고발생
                if 준비됨 and 최대부하 > 제한부하:
                    set, 최대부하이상

                # 서보부하경고
                if true and false:
                    div, 제한부하, 10, 부하경고
                    mul, 부하경고, 8, 부하경고
                if 준비됨 and 최대부하 > 부하경고:
                    set, 부하경고발생
        else:
            with code:
                # 명령금지 조건에 포함되어 있으므로
                # 부하율을 사용하지 않더라도 지우기는 해야 한다.
                if true:
                    rst, 최대부하이상

        #with code:
        #    if false:
        #        out(서보위치값이상)
        #LEE
        with code:
            # ========================================
            # 가/감속
            # ========================================

            if 가속시간 <= 0:
                dmov(1000, 가속시간)
            if 감속시간 <= 0:
                dmov(1000, 감속시간)
            if true:
                dmov(가속시간, 축.Pr9_가속시간0)
                dmov(감속시간, 축.Pr10_감속시간0)

            # ========================================
            # 버튼
            # ========================================

            # 속도버튼
            if not 구간수동금지:
                if 저속버튼 or 동시저속버튼:
                    dmov(조그저속, 이동속도)
                if 중속버튼  or 동시중속버튼:
                    dmov(조그중속, 이동속도)
                if 고속버튼 or 동시고속버튼:
                    dmov(조그고속, 이동속도)
            if true:
                if 조그저속 > 100000 : dmov (100 ,조그저속)
                if 조그중속 > 100000 : dmov (500 ,조그중속)
                if 조그고속 > 100000 : dmov (100000 ,조그고속)
            if 이동속도 < 0:
                dmov(기본속도비율, 이동속도)
            if 이동속도 > 최대속도:
                dmov(최대속도, 이동속도)
                
            if p(저속버튼):
                bkrst(고속버튼, 3)
                set(저속버튼)
            if p(중속버튼):
                bkrst(고속버튼, 3)
                set(중속버튼)
            if p(고속버튼):
                bkrst(고속버튼, 3)
                set(고속버튼)
            if 저속버튼:
                out(저속램프)
            if 중속버튼:
                out(중속램프)
            if 고속버튼:
                out(고속램프)
            if not 저속버튼 and not 중속버튼 and not 고속버튼 and false:
                set(저속버튼)
                
            if not 서보티칭화면:
                bkrst(고속버튼, 3)
                set(저속버튼)
                
            # 정지버튼
            if (not 구간수동금지 and (정지버튼 or 동시정지버튼)) \
                    or 구역.비상정지 \
                    or 구역.일시정지 or not 제어전원확인:
                set(정지요청)

            # 이동버튼
            if not 구역.비상정지 and not 구간수동금지 and not 위치결정지령:
                out(수동조작가능)

        def _원점지정():
            if self.설비원점사용:
                with code:
                    if 원점지정버튼 or 동시원점지정버튼:
                        out(원점지정버튼_T, 15)
                        if 원점지정버튼_T:
                            dmov(서보위치, 서보원점)
                            out(원점지정램프)

        with code:
            if 수동조작가능:
                if 원점버튼 or 동시원점버튼:
                    out(원점버튼_T, 10)
                    if 원점버튼_T:
                        mov(9001, 명령번호)
                _원점지정()
                if 이동버튼 or 동시이동버튼:
                    mov(100, 명령번호)
                if 상대버튼 or 동시상대버튼:
                    ff(상대이동선택)

        with code:
            # ========================================
            # 조그
            # ========================================
            #if false:
            #    dmul(최대속도, 라인.저속, 조그저속)
            #    ddiv(조그저속, 1000, 조그저속)
            #    dmul(최대속도, 라인.중속, 조그중속)
            #    ddiv(조그중속, 1000, 조그중속)
            #    dmul(최대속도, 라인.고속, 조그고속)
            #    ddiv(조그고속, 1000, 조그고속)
            #    dmul(최대속도, 라인.운전속도, 운전속도)
            #    ddiv(운전속도, 1000, 운전속도)
            #LEE
            if 라인.운전속도 <= 0:
                dmov(100,라인.운전속도) 
            if true :
                dmov(이동속도, 조그속도)
                if 조그속도 > 최대조그속도:
                    dmov(최대조그속도, 조그속도)
                # 속도는 최고속도에 대한 %로 설정되므로,
                # 실제속도를 계산한다.
                #dmul(최대속도, 조그속도, 계산속도)
                # 천분률이므로 1000으로 나누는 것이 맞지만
                # 인터락 조그속도가 다시 이것의 절반이기 때문에
                # 다시 2로 나누는 것보다, 더하는 것이 계산에 유리하다.
                #ddiv(계산속도, 2000, 계산속도)
                #dadd(계산속도, 계산속도, 조그실속)
                dmov(조그속도, 조그실속)
               # dmul(조그실속, 60, 조그실속)
                dmov(조그실속, 축.Cd17_조그속도)
                # 인터락조그속도는 조그로 움직인 이동량을 유추하기 위한 것인데
                # 막 움직이기 시작했을 때는 대부분 조그속도에 미치지 않기 때문에
                # 조그속도의 절반만 반영한다.
                dmov(조그실속, 인터락조그속도)

            if 조그속도 <= 300: # 1%
                out(저속조그허용)
                
            if 준비됨 and not 구역.비상정지 and not 구간수동금지:
                if 증가조그버튼 or 동시증가조그버튼:
                    dadd(현재위치, 인터락조그속도, 비교위치)
                    if not 증가이동금지 or 저속조그허용:
                        out(증가조그출력)
                    if not 증가조그출력:
                        out(증가조그금지)
                if 감소조그버튼 or 동시감소조그버튼:
                    dsub(현재위치, 인터락조그속도, 비교위치)
                    if not 감소이동금지 or 저속조그허용:
                        out(감소조그출력)
                    if not 감소조그출력 :
                        out(감소조그금지)

            # ========================================
            # 동작위치
            #     실질적으로 이 축에 의해 운영되는 위치에 대한 정보로
            #     실제 상황에 따라 다르다.
            #     따라서 여기서는 그냥 이 위치에 등록이 된다는 것만을 규정한다.
            # ========================================

            위치등록()

            # ========================================
            # 위치결정
            # ========================================

            if 지령번호 == 0 and not 위치결정지령 and not 동작중:
                out(위치결정가능)
            if 위치결정가능 and 명령번호 != 0:
                mov(명령번호, 지령번호)
            # 동작중에 명령번호가 바뀌면 멈추게 한다.
            if ((위치결정지령 and not 위치결정완료) or 동작중) and 명령번호 != 지령번호 and false :
                set(정지요청)
            if 지령번호 != 0 and not 동작중 and not 이상 and not 정지요청:
                out(위치결정요청)
            if 명령번호 == 9001 or 지령번호 == 9001:
                out(원점수행중)
            if 위치결정요청:
                mov(지령번호, 실행번호)
            if 위치결정요청 and not 위치결정지령:
                out(위치결정준비)

            # 미리 설정된 위치로 이동하는 경우
            if 위치결정준비 and 실행번호 < 100:
                위치읽기()
                # sub(실행번호, 1, Z0)
                # add(Z0, Z0)
                # dmov(위치시작[Z0], 목표위치)

                # 속도값을 별도로 가지고 갈 경우 하기 코드가 추가.
                # dmov(속도시작[Z0], 목표속도)

                # 속도값을 [운전속도] % 로만 설정할 경우
                # dmov(명령속도, 목표속도)

            # 원래는 들여쓰기되어서 티칭위치로 이동할 때만 꺼져야 하는데
            # 상대이동에 대한 인식이 낮아 실수를 하는 경우가 많아서 막아버린 것이다.
            if true:
                rst(상대이동선택)

            # 수동으로 위치값을 입력하고 이동하는 경우
            ''' 수동으로 위치값을 입력하고 이동하는 경우'''
            if 위치결정준비 and 실행번호 == 100:
                dmov(이동속도, 목표속도)
                dmov(이동위치, 목표위치)
                if 상대이동선택:
                    dadd(현재위치, 목표위치)
            #if 위치결정준비:
            #    dmov(목표위치, 비교위치)

        def _실행속도():
            if self.천분률속도사용:
                with code:
                    # 천분률속도를 실제속도로 바꾼다.
                    dmul, 최대속도, 목표속도, 계산속도
                    ddiv, 계산속도, 1000, 계산속도
                    dmov, 계산속도, 실행속도
            else:
                with code:
                    dmov, 목표속도, 실행속도
                    if 실행속도 > 최대속도 : dmov(최대속도, 실행속도)
                    # 운전이 아닐 때 사용 돼는 속도
                    if (not 운전 or 저속테스트) and false:
                        #if 수동속도 <= 0 :
                        #    dmov(1, 수동속도)
                        #if 수동속도 > 최대조그속도:
                        #    dmov(최대조그속도, 수동속도)

                        if 수동속도 < 실행속도:
                            dmov(수동속도, 실행속도)
                    #dmul(실행속도, 60, 실행속도)
        #def _명령모드():
        #    if self.축.보간제어사용:
        #        with code:
        #            mov(명령코드, 축.Da1_운전패턴[Z0]) # 위치모드
        #    else:
        #        with code:
        #            #mov(H100, 축.Da1_운전패턴[Z0]) # 위치모드
        #            mov(명령코드, 축.Da1_운전패턴[Z0]) # 위치모드

        def _실행위치():
            if self.설비원점사용:
                with code:
                    # 설비좌표를 서보좌표로 바꾼다.
                    dsub, 목표위치, 설비원점, 실행위치
                    dadd, 실행위치, 서보원점, 실행위치
            else:
                with code:
                    dmov, 목표위치, 실행위치
                    mul(Z0, 10, Z0)
        with code:
            # 운전 데이터를 서보에 설정한다.
            if 위치결정준비 and 실행번호 <= 100:
                if 목표속도 <= 0:
                    dmov(100, 목표속도)
                _실행속도()
                _실행위치()
                sub(실행번호, 1, Z0)
                mul(Z0, 10, Z0)
                if not 보간제어선택 or 원점수행중: 
                    fmov(0, 축.Da1_운전패턴[Z0], 10) # 데이터를 지운다.
                if not 보간제어선택 or 원점수행중:
                    mov(H100, 축.Da1_운전패턴[Z0]) # 위치모드
                dmov(실행속도, 축.Da6_지령속도[Z0])
                dmov(실행위치, 축.Da8_위치결정No[Z0])
                
            if 위치결정준비:
                dmov(목표위치, 비교위치)
        with code:
            # ========================================
            # 인터락
            # ========================================

            if true:
                dsub(비교위치, 현재위치, 이동량)
            if 이동량 < 0:
                dneg(이동량)
            if 이동량 < 10000:
                out(미세이동)
            if 비교위치 > 현재위치:
                out(증가이동)
            if 비교위치 < 현재위치:
                out(감소이동)
            if 위치결정지령 and not 원점수행중:
                if (not 미세이동 and ((증가이동 and 증가이동금지 and not 증가조그출력) or (감소이동 and 감소이동금지 and not 감소조그출력)) or 최대부하이상) \
                    or ((증가한계 != 감소한계) and (비교위치 > 증가한계 or 비교위치 < 감소한계)):
                       out(명령금지)
                    
            if ((증가한계 != 감소한계) and (비교위치 > 증가한계 or 비교위치 < 감소한계)):
                out(DataLimit이상)
            #if 위치결정지령 and 최대부하이상:
            #    set(명령금지)
            if 명령금지:
                set(정지요청)
                rst(위치결정확정)

            # ========================================
            # 위치결정 실행
            # ========================================
            # 위치결정지령이 내려졌는데 1.5초내에 위치결정을 시작하지 않으면 취소한다.
            # 위치결정요청이 살아 있다면 위치결정지령이 다시 내려진다.
            if (위치결정지령 and not 위치결정기동완료) or (위치결정지령 and not 축.동작중):
                out(위치결정_T, 15)
                if 위치결정_T:
                    rst(위치결정지령)

            if 위치결정준비 and not 위치결정기동완료:
                mov(실행번호, 축.Cd3_위치결정기동No)
                set(위치결정지령)
            if 위치결정지령 and 위치결정확정:
                out(축.위치결정기동신호)
                
                if (위치결정중 or 이상) and not 동작중:
                    out(위치결정완료)
                    if 이상:
                        out(위치결정이상)
                rst(지령번호)
                rst(실행번호)
                # QD77에서 위치결정기동완료인데 동작중이 아닌 경우가 있다.
                # 동작중 신호가 늦는 것으로 보인다.
                # 그래서 둘 모두가 ON일 때를 위치결정중이라고 하고 이 때를 진짜 위치결정기동완료로 본다.
                if 위치결정기동완료 and 동작중:
                    out(위치결정중)
            # 프로그램의 다른 부분에서 설정하는 금지가 반영될 수 있도록
            # 위치결정요청을 위치결정지령으로 바꾸는 것을 한 스캔 지연시킨다.
            if 위치결정지령:
                out(위치결정확정)
            if 위치결정완료 or 구역.비상정지:
                rst(위치결정지령)
                #if 명령번호 == 지령번호:
                mov(0, 명령번호)
                mov(0, 지령번호)

            # ========================================
            # 전원 & 브레이크
            # ========================================

            # 전원은 축별로 구별되어 있지 않을 수 있고,
            # 브레이크는 없는 경우도 있기 때문에,
            # 전원확인이나
            # 전원과 브레이크에 대한 실제 출력은 밖에서 해줘야 한다.

            # 전원
            if (전원버튼 or 동시전원버튼)  and not 구간수동금지 :
                ff(전원명령)
            if p(구역.운전준비요청):
                set(전원명령)
            if p(제어전원확인):
                set(전원명령)
            if f(제어전원확인):
                rst(전원명령)
            if 전원명령 and (전원확인 or true):
                out(전원출력)
            if 전원출력 or (전원명령 and 보통깜빡이):
                out(전원램프)

            브레이크처리()
            서보온처리()

        with code:
            # ========================================
            # 정지
            # ========================================

            if 정지요청 or not 제어전원확인:
                rst(위치결정지령)
                mov(0, 명령번호)
                mov(0, 지령번호)
                mov(0, 실행번호)
                if not 동작중:
                    out(정지확인_T, 5)
                    if 정지확인_T:
                        rst(정지확인_T) #lee
                        rst(정지요청)

            # ========================================
            # 램프
            # ========================================

            if 준비됨:
                out(준비됨램프)
            if 동작중:
                out(동작중램프)
            if 이상:
                out(이상램프)
            if 원점:
                out(원점램프)

            if ((원점버튼 and not 구간수동금지)
                    or (위치결정지령 and 실행번호 == 9001 and 보통깜빡이)) or 원점:
                out(원점버튼램프)
            if ((이동버튼 and not 구간수동금지 and (
                            (not 명령금지 or (명령금지 and 동작금지깜빡이))))
                        or (위치결정지령 and 실행번호 <= 100 and 보통깜빡이)):
                out(이동램프)
            if ((정지버튼 and not 구간수동금지) or (정지요청 and 보통깜빡이)):
                out(정지램프)
            if 상대이동선택:
                out(상대램프)

            if not 구간수동금지:
                if 증가조그버튼:
                    out(증가조그램프)
                if 감소조그버튼:
                    out(감소조그램프)

            # ========================================
            # 서보출력
            # ========================================

            서보출력()
            이전위치()
            위치적용()

            # ========================================
            # 티칭
            # ========================================

            위치티칭()

    def emit_control(self, code):
        self.emit_servo_control(code)
        with code.subroutine():
            self.emit_위치읽기_서브루틴(code)

    def emit_서보이상조건(self, code):
        if self.축.드라이버별신호사용:
            # 드라이버 알람을 이상에 포함시킨다.
            # 서보알람신호는 B접점이다.
            with code:
                return lc(이상 or not 축.서보알람신호  or (경고 and false))
        else:
            with code:
                return lc(이상 or (경고 and false))

    def emit_alarm(self, code):
        with code:
            if 제어전원확인:
                if not 준비됨:
                    raise 서보오프알람 from ('이상', '서보오프')
                if 준비됨:
                    if not 원점:
                        raise 원점이상알람 from ('이상', '원점이상')
                    if 서보이상조건():
                        raise 서보이상알람 from ('이상', '서보이상')

        if self.축.부하율정보사용:
            # 부하율 관련 알람은 축에 부하율 정보가 있을 때만 포함한다.
            with code:
                if 최대부하이상:
                    raise 최대부하알람 from ('이상', '부하알람')

                if 부하경고발생:
                    raise 부하경고알람 from ('경고', '부하경고')

        with code:
            if 동작금지발생:
                raise 동작금지알람 from ('경고', '동작금지')
            #
            if 위치이상발생:
                raise 서보위치알람 from ('이상', '위치이상')
                
            if DataLimit이상:
                raise softlimit from ('이상', 'softlimit')
                
                
#일반 서보 위치 제어 여기가 시작
class 일반_위치제어(FaServoUnit):
    현재위치 = Variable('DINT', 'id[R0]')
    서보위치 = Variable('DINT', 'id[R2]')
    수동속도 = Variable('DINT', 'K100000')
    자동속도 = Variable('DINT', 'id[R28]')
    버튼 = Variable('INT', 'id[R4]')
    버튼2 = Variable('INT', 'id[D38]')
    전원버튼 = Variable('BOOL', '버튼.0')
    원점버튼 = Variable('BOOL', '버튼.1')
    이동버튼 = Variable('BOOL', '버튼.2')
    정지버튼 = Variable('BOOL', '버튼.3')
    증가조그버튼 = Variable('BOOL', '버튼.4')
    감소조그버튼 = Variable('BOOL', '버튼.5')
    상대버튼 = Variable('BOOL', '버튼.6')
    
    #고속버튼 = Variable('BOOL', '버튼.7')
    #중속버튼 = Variable('BOOL', '버튼.8')
    #저속버튼 = Variable('BOOL', '버튼.9')
    
    고속버튼 = Variable('BOOL', '버튼2.7')
    중속버튼 = Variable('BOOL', '버튼2.8')
    저속버튼 = Variable('BOOL', '버튼2.9')
    
    원점지정버튼 = Variable('BOOL', '버튼.A')
    강제해제버튼 = Variable('BOOL', '버튼.B')
    이전위치버튼 = Variable('BOOL', '버튼.C')
    데이터셋버튼 = Variable('BOOL', '버튼.E')
    위치적용버튼 = Variable('BOOL', '버튼.F')

    동작램프 = Variable('INT', 'id[R5]')
    전원램프 = Variable('BOOL', '동작램프.0')
    원점버튼램프 = Variable('BOOL', '동작램프.1')
    이동램프 = Variable('BOOL', '동작램프.2')
    정지램프 = Variable('BOOL', '동작램프.3')
    증가조그램프 = Variable('BOOL', '동작램프.4')
    감소조그램프 = Variable('BOOL', '동작램프.5')
    상대램프 = Variable('BOOL', '동작램프.6')
    고속램프 = Variable('BOOL', '동작램프.7')
    중속램프 = Variable('BOOL', '동작램프.8')
    저속램프 = Variable('BOOL', '동작램프.9')
    원점지정램프 = Variable('BOOL', '동작램프.A')
    강제해제램프 = Variable('BOOL', '동작램프.B')
    이전위치램프 = Variable('BOOL', '동작램프.C')
    데이터셋램프 = Variable('BOOL', '동작램프.E')
    위치적용램프 = Variable('BOOL', '동작램프.E')
    
    상태램프 = Variable('INT', 'id[R7]')
    준비됨램프 = Variable('BOOL', '상태램프.0')
    동작중램프 = Variable('BOOL', '상태램프.1')
    이상램프 = Variable('BOOL', '상태램프.2')
    원점램프 = Variable('BOOL', '상태램프.3')
    RLS램프 = Variable('BOOL', '상태램프.4')
    DOG램프 = Variable('BOOL', '상태램프.5')
    FLS램프 = Variable('BOOL', '상태램프.6')

    이상코드 = Variable('INT', 'id[R8]')
    경고코드 = Variable('INT', 'id[R9]')
    가속시간 = Variable('DINT', 'id[R10]')
    감속시간 = Variable('DINT', 'id[R12]')
    이동위치 = Variable('DINT', 'id[R14]')
    이동속도 = Variable('DINT', 'id[R16]')
    설비원점 = Variable('DINT', 'id[R18]')
    서보원점 = Variable('DINT', 'id[R20]')
    증가한계 = Variable('DINT', 'id[R22]')
    감소한계 = Variable('DINT', 'id[R24]')

    # # 위치버튼 = Variable('DINT', 'id[R26]')
    # # 위치램프 = Variable('DINT', 'id[R28]')
    # 위치버튼 = Variable('INT', 'id[R26]')
    # 위치램프 = Variable('INT', 'id[R28]')

    회생부하 = Variable('INT', 'id[R30]')
    부하율 = Variable('INT', 'id[R31]')
    최대부하 = Variable('INT', 'id[R32]')
    제한부하 = Variable('INT', 'id[R33]')
    부하경고 = Variable('INT', 'id[R34]')
    #현재속도 = Variable('DINT', 'id[R36]')

    #============================================
    # 동시동작
    #============================================
    동시동작 = Variable('BOOL', 'id[R36]')

    # 서보동시기동 조그
    동시전원버튼 = Variable('BOOL', 'id[R36.0]')
    동시원점버튼 = Variable('BOOL', 'id[R36.1]')
    동시이동버튼 = Variable('BOOL', 'id[R36.2]')
    동시정지버튼 = Variable('BOOL', 'id[R36.3]')
    동시증가조그버튼 = Variable('BOOL', 'id[R36.4]')
    동시감소조그버튼 = Variable('BOOL', 'id[R36.5]')
    동시상대버튼 = Variable('BOOL', 'id[R36.6]')
    동시고속버튼 = Variable('BOOL', 'id[R36.7]')
    동시중속버튼 = Variable('BOOL', 'id[R36.8]')
    동시저속버튼 = Variable('BOOL', 'id[R36.9]')
    동시원점지정버튼 = Variable('BOOL', 'id[R36.A]')
    동시강제해제버튼 = Variable('BOOL', 'id[R36.B]')
    동시동작금지발생 = Variable('BOOL', 'id[R36.C]')
    #
    개별동작 = Variable('BOOL', 'id[R36.F]')

    동기기동 = Variable('BOOL', 'id[R37]')
    동기상대1 = Variable('BOOL', 'id[R37.0]')
    동기상대2 = Variable('BOOL', 'id[R37.1]')
    동기상대3 = Variable('BOOL', 'id[R37.2]')
    동기상대4 = Variable('BOOL', 'id[R37.3]')
    동기상대5 = Variable('BOOL', 'id[R37.4]')
    동기상대6 = Variable('BOOL', 'id[R37.5]')
    동기상대7 = Variable('BOOL', 'id[R37.6]')
    동기상대8 = Variable('BOOL', 'id[R37.7]')
    동기상대9 = Variable('BOOL', 'id[R37.8]')
    동기상대10 = Variable('BOOL', 'id[R37.9]')
    동기상대11 = Variable('BOOL', 'id[R37.A]')
    동기상대12 = Variable('BOOL', 'id[R37.B]')
    동기상대13 = Variable('BOOL', 'id[R37.C]')
    동기상대14 = Variable('BOOL', 'id[R37.D]')
    동기상대15 = Variable('BOOL', 'id[R37.E]')
    동기상대16 = Variable('BOOL', 'id[R37.F]')


    # 동시위치버튼 = Variable('INT', 'id[R38]')
    # 동시표버튼 = Variable('INT', 'id[R39]')

    개별속도 = Variable('DINT', 'id[R88]')

    조그저속 = Variable('DINT', 'id[R90]')
    조그중속 = Variable('DINT', 'id[R92]')
    조그고속 = Variable('DINT', 'id[R94]')
    운전속도 = Variable('DINT', 'id[R96]')
    최고속도 = Variable('DINT', 'id[R98]')

    # -------------------------------------------
    # 이동버튼을 누를 시 최대속도 (10.000mm/s)
    최대속도비율 = Variable('DINT', 'K10000')
    기본속도비율 = Variable('DINT', 'K1')
    최대조그속도 = Variable('DINT', 'K10000')  # 25.0%

    PowerOn_T = Variable('TIMER')
    ServoOn_T = Variable('TIMER')
    BrakeOff_T = Variable('TIMER')
    동작금지해제_T = Variable('TIMER')
    정지확인_T = Variable('TIMER')
    원점버튼_T = Variable('TIMER')
    원점동기버튼_T = Variable('TIMER')
    원점지정버튼_T = Variable('TIMER')
    위치결정_T = Variable('TIMER')
    이전위치_T = Variable('TIMER')
    위치적용_T = Variable('TIMER')
    데이터셋_T = Variable('TIMER')
    서보오프알람 = Variable('ALARM')
    원점이상알람 = Variable('ALARM')
    서보이상알람 = Variable('ALARM')

    동작금지알람 = Variable('ALARM')
    최대부하알람 = Variable('ALARM')
    부하경고알람 = Variable('ALARM')
    서보위치알람 = Variable('ALARM')
    서보위치값알람 = Variable('ALARM')

    # -------------------------------------------
    #전원감지 = Variable('BOOL', 'x[X0]')
    #Power = Variable('BOOL', 'y[Y0]')
    #Brake = Variable('BOOL', 'y[Y1]')
    # -------------------------------------------

    PowerOn = Variable('BOOL', 'id[M0]')
    ReadyOn = Variable('BOOL', 'id[M1]')
    ServoOn = Variable('BOOL', 'id[M2]')
    BrakeOff = Variable('BOOL', 'id[M3]')

    전원확인 = Variable('BOOL', 'id[M10]')
    전원출력 = Variable('BOOL', 'id[M11]')
    브레이크출력 = Variable('BOOL', 'id[M12]')
    정지출력 = Variable('BOOL', 'id[M13]')
    서보온출력 = Variable('BOOL', 'id[M14]')

    증가이동금지 = Variable('BOOL', 'id[M16]')
    감소이동금지 = Variable('BOOL', 'id[M17]')
    # 서보 각 위치별 센서 부착 시 위치도착 후 센서 미 감지시 알람
    위치이상발생 = Variable('BOOL', 'id[M18]')
    # 서보 피크 부하율 설정치 보다 높을 때
    최대부하이상 = Variable('BOOL', 'id[M19]')

    정지요청 = Variable('BOOL', 'id[M20]')
    명령금지 = Variable('BOOL', 'id[M21]')
    저속조그허용 = Variable('BOOL', 'id[M22]')
    수동조작가능 = Variable('BOOL', 'id[M23]')
    동작금지발생 = Variable('BOOL', 'id[M24]')
    강제해제 = Variable('BOOL', 'id[M25]')
    위치결정기동완료 = Variable('BOOL', 'id[M26]')
    부하경고발생 = Variable('BOOL', 'id[M27]')
    서보위치값이상 = Variable('BOOL', 'id[M28]')

    위치결정요청 = Variable('BOOL', 'id[M80]')
    위치결정지령 = Variable('BOOL', 'id[M81]')
    위치결정완료 = Variable('BOOL', 'id[M82]')
    위치결정이상 = Variable('BOOL', 'id[M83]')
    위치결정중 = Variable('BOOL', 'id[M84]')
    원점수행중 = Variable('BOOL', 'id[M85]')
    위치결정가능 = Variable('BOOL', 'id[M86]')
    위치명령종료 = Variable('BOOL', 'id[M87]')
    위치결정확정 = Variable('BOOL', 'id[M88]')
    위치결정준비 = Variable('BOOL', 'id[M89]')
    증가이동 = Variable('BOOL', 'id[M90]')
    감소이동 = Variable('BOOL', 'id[M91]')
    미세이동 = Variable('BOOL', 'id[M92]')
    개별속도적용= Variable('BOOL', 'id[M93]')


    준비됨 = Variable('BOOL', 'id[L0]')
    동작중 = Variable('BOOL', 'id[L1]')
    이상 = Variable('BOOL', 'id[L2]')
    원점 = Variable('BOOL', 'id[L3]')
    원점요구 = Variable('BOOL', 'id[L4]')
    개별리셋 = Variable('BOOL', 'id[L5]')
    경고 = Variable('BOOL', 'id[L9]')
    전원명령 = Variable('BOOL', 'id[L10]')
    증가조그출력 = Variable('BOOL', 'id[L12]')
    감소조그출력 = Variable('BOOL', 'id[L13]')
    증가조그명령 = Variable('BOOL', 'id[L14]')
    감소조그명령 = Variable('BOOL', 'id[L15]')
    증가조그금지 = Variable('BOOL', 'id[L16]')
    감소조그금지 = Variable('BOOL', 'id[L17]')
    보간제어선택 = Variable('BOOL', 'id[L30]')
    상대이동선택 = Variable('BOOL', 'id[L33]')

    명령코드 = Variable('DINT', 'id[D0]')

    현재속도 = Variable('DINT', 'id[D4]')
    최대속도 = Variable('DINT', 'id[D6]')
    외부신호 = Variable('INT', 'id[D12]')
    상태 = Variable('INT', 'id[D13]')
    축상태 = Variable('INT', 'id[D14]')
    서보상태 = Variable('INT', 'id[D15]')

    계산속도 = Variable('DINT', 'id[D20]')  # 주의: DINT 곱하기를 하므로 4워드에 영향을 준다.
    조그속도 = Variable('DINT', 'id[D24]')
    조그실속 = Variable('DINT', 'id[D26]')

    명령번호 = Variable('INT', 'id[d30]')
    지령번호 = Variable('INT', 'id[d31]')
    명령속도 = Variable('DINT', 'id[d32]')
    명령위치 = Variable('DINT', 'id[d34]')

    실행번호 = Variable('INT', 'id[D80]')
    목표위치 = Variable('DINT', 'id[D82]')
    목표속도 = Variable('DINT', 'id[D84]')
    실행위치 = Variable('DINT', 'id[D86]')
    실행속도 = Variable('DINT', 'id[D88]')

    비교위치 = Variable('DINT', 'id[D90]')
    인터락조그속도 = Variable('DINT', 'id[D92]')
    이동량 = Variable('DINT', 'id[D94]')

    # 실제 동작은 FaPositionItem에서 정의된 것을 따르므로
    # 고치려면 FaPositionItem의 것을 고쳐야 한다.
    위치버튼 = Variable('INT', 'id[R40]', 10)
    위치램프 = Variable('INT', 'id[R50]', 10)
    동시위치버튼 = Variable('INT', 'id[R60]', 10)

    #
    명령시작 = Variable('INT', 'id[D40]')
    위치명령 = Variable('INT', 'id[D40]', 10)  # 티칭위치로부터 미세이동량 범위 안에 있는 경우
    위치확인 = Variable('INT', 'id[d30]', 10)
    위치근접 = Variable('INT', 'id[D60]', 10)
    위치근접1 = Variable('INT', 'id[D70]', 10)
    위치읽기_P = Variable('LABEL', 'p')

    def emit_alarm(self, code):
        with code:
            if 제어전원확인:
                if not 준비됨:
                    raise 서보오프알람 from ('이상', '서보오프')
                if 준비됨:
                    if not 원점:
                        raise 원점이상알람 from ('이상', '원점이상')
                    if 서보이상조건():
                        raise 서보이상알람 from ('이상', '서보이상')



        with code:
            if 동작금지발생:
                raise 동작금지알람 from ('경고', '동작금지')
            #
            if 위치이상발생:
                raise 서보위치알람 from ('이상', '위치이상')
                



#일반 서보 위치 제어 여기가 끝

            #if 증가한계 == 0 and 감소한계 == 0:
            #    rst(서보위치값이상)
            #if 서보위치값이상:
            #    raise 서보위치값알람 from ('이상', 'DATA이상')
            # LEE

# class QD77MS4_Axis(SERVO_위치제어):
#     def __init__(self, *args, module=0, axis=1, **kwargs):
#         super().__init__(*args, axis=SERVO_QD77MS4_Axis(module=module, axis=axis), **kwargs)
