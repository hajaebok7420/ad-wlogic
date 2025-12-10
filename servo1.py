from .core import *

class FaServoUnit(FaUnit):
    def emit_main(self, code):
        code = self.codes.new('servo')
        return super().emit_main(code)
        
# Servo Ready 및 Servo On IO 신호      
class FaServoModule(FaServoUnit):
    Ready = Variable('BOOL', 'io[X0]')
    PLCReady = Variable('BOOL', 'io[Y0]')
    ServoOn = Variable('BOOL', 'io[Y1]')

    def __init__(self, *args, module=0, **kwargs):
        super().__init__(*args, **kwargs)

        self.io = module * 0x10

    @logic()
    def emit_control(self, code):
        if true:
            out(PLCReady)
        if Ready:
            out(ServoOn)
            
# Servo Ready 및 Servo On IO 신호      
class QD75D_FaServoModule(FaServoUnit):
    Ready = Variable('BOOL', 'io[X0]')
    PLCReady = Variable('BOOL', 'io[Y0]')
    ServoOn = Variable('BOOL', 'io[Y1]')

    def __init__(self, *args, module=0, **kwargs):
        super().__init__(*args, **kwargs)

        self.io = module * 0x10

    @logic()
    def emit_control(self, code):
        if true:
            out(PLCReady)

            
class 위치표(FaServoUnit):
    좌표 = Variable('DINT', 'id[R0]')
    
    # 속도값 표기
    속도 = Variable('DINT', 'id[R20]')
    
    버튼 = Variable('DINT', 'id[M0]')
    램프 = Variable('DINT', 'id[L0]')
    
    # 동시기동을 위한 비트 불리
    #버튼영역 = e('k2'.버튼)

    선택버튼 = Variable('BOOL', 'M1041', local=False)
    설정요청 = Variable('BOOL', 'T1041', local=False)

    @logic()
    def emit_control(self, code):
        if 선택버튼:
            out(설정요청, K30)
            rst(선택버튼)
            
# 터치에서 서보 위치버튼 누르면 표시되는 스위치 색상 다르게 하기 위함.
#class 터치표(FaServoUnit):
#    램프 = Variable('DINT', 'id[L0]')
    
#=================================================================
# 위치10개
#=================================================================

# ========================================
# QD75D
# ========================================

class QD75D_FaServoAxis(FaServoUnit):
    현재위치 = Variable('DINT', 'id[R0]')
    서보위치 = Variable('DINT', 'id[R2]')

    버튼 = Variable('BOOL', 'id[R4]')
    전원버튼 = Variable('BOOL', 'id[R4.0]')
    원점버튼 = Variable('BOOL', 'id[R4.1]')
    이동버튼 = Variable('BOOL', 'id[R4.2]')
    정지버튼 = Variable('BOOL', 'id[R4.3]')
    증가조그버튼 = Variable('BOOL', 'id[R4.4]')
    감소조그버튼 = Variable('BOOL', 'id[R4.5]')
    상대버튼 = Variable('BOOL', 'id[R4.6]')
    고속버튼 = Variable('BOOL', 'id[R4.7]')
    중속버튼 = Variable('BOOL', 'id[R4.8]')
    저속버튼 = Variable('BOOL', 'id[R4.9]')
    원점지정버튼 = Variable('BOOL', 'id[R4.A]')
    강제해제버튼 = Variable('BOOL', 'id[R4.B]')
    
    # 이전위치 저장을 위한 버튼 추가.
    이전위치버튼 = Variable('BOOL', 'id[R4.C]')
    
    # 서보개별/동시 운전버튼
    #개별운전  = Variable('BOOL', 'id[R4.D]')
    
    
    동작램프 = Variable('BOOL', 'id[R5]')
    전원램프 = Variable('BOOL', 'id[R5.0]')
    원점버튼램프 = Variable('BOOL', 'id[R5.1]')
    이동램프 = Variable('BOOL', 'id[R5.2]')
    정지램프 = Variable('BOOL', 'id[R5.3]')
    증가조그램프 = Variable('BOOL', 'id[R5.4]')
    감소조그램프 = Variable('BOOL', 'id[R5.5]')
    상대램프 = Variable('BOOL', 'id[R5.6]')
    고속램프 = Variable('BOOL', 'id[R5.7]')
    중속램프 = Variable('BOOL', 'id[R5.8]')
    저속램프 = Variable('BOOL', 'id[R5.9]')
    원점지정램프 = Variable('BOOL', 'id[R5.A]')
    강제해제램프 = Variable('BOOL', 'id[R5.B]')
    
    # 이전위치 저장을 위한 추가.
    이전위치램프 = Variable('BOOL', 'id[R5.C]')
    
    
    # 상태램프
    상태램프 = Variable('BOOL', 'id[R7]')
    준비됨램프 = Variable('BOOL', 'id[R7.0]')
    동작중램프 = Variable('BOOL', 'id[R7.1]')
    이상램프 = Variable('BOOL', 'id[R7.2]')
    원점램프 = Variable('BOOL', 'id[R7.3]')
    RLS램프 = Variable('BOOL', 'id[R7.4]')
    DOG램프 = Variable('BOOL', 'id[R7.5]')
    FLS램프 = Variable('BOOL', 'id[R7.6]')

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

    #위치버튼 = Variable('DINT', 'id[R26]')
    위치버튼 = Variable('INT', 'id[R26]')
    #위치램프 = Variable('DINT', 'id[R28]')
    위치램프 = Variable('INT', 'id[R28]')
    
    #
    회생부하 = Variable('INT', 'id[R30]')
    부하율 = Variable('INT', 'id[R31]')
    최대부하 = Variable('INT', 'id[R32]')
    제한부하 = Variable('INT', 'id[R34]')
    부하경고 = Variable('INT', 'id[R35]')
    
    #============================================
    # FaServoAxis QD75D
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
    
    개별동작 = Variable('BOOL', 'id[R36.F]')
    동시위치버튼 = Variable('INT', 'id[R38]')
    동시표버튼 = Variable('INT', 'id[R39]')
    
    # 내부위치값을 담기 위한 것이다.
    # 이후 60워드는 다른 용도로 사용하면 안된다.
    위치시작 = Variable('DINT', 'id[R40]')
    
    속도시작 = Variable('DINT', 'id[R60]')
    #속도시작 = Variable('DINT', '위치표.속도')

    # -------------------------------------------

    최대속도비율 = Variable('DINT', 'K1000')
    기본속도비율 = Variable('DINT', 'K1')
    최대조그속도 = Variable('DINT', 'K250')

    PowerOn_T = Variable('TIMER')
    ServoOn_T = Variable('TIMER')
    BrakeOff_T = Variable('TIMER')
    동작금지해제_T = Variable('TIMER')
    정지확인_T = Variable('TIMER')
    원점버튼_T = Variable('TIMER')
    원점지정버튼_T = Variable('TIMER')
    위치결정_T = Variable('TIMER')
    # 이전위치 저장을 위한 추가.
    이전위치_T = Variable('TIMER')
    
    서보오프알람 = Variable('ALARM')
    원점이상알람 = Variable('ALARM')
    서보이상알람 = Variable('ALARM')
    동작금지알람 = Variable('ALARM')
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
    
    # QD75D 타입 사용 시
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
    
    # 내부적으로 30개의 위치명령이 가능하므로
    # 이 이후로 30개를 비워야 한다.
    # 같은 이후로 L은 상태와 램프를 위해 60개를
    # D는 상대번호를 위해 30개를
    # R은 내부위치값을 위해 30개(60워드)를 비워야 한다.
    명령시작 = Variable('BOOL', 'id[M40]')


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

    #============================================
    # FaServoAxis QD75D
    #============================================
    
    준비됨 = Variable('BOOL', 'id[L0]')
    동작중 = Variable('BOOL', 'id[L1]')
    이상 = Variable('BOOL', 'id[L2]')
    원점 = Variable('BOOL', 'id[L3]')
    원점요구 = Variable('BOOL', 'id[L4]')
    
    경고 = Variable('BOOL', 'id[L9]')
    전원명령 = Variable('BOOL', 'id[L10]')
    증가조그출력 = Variable('BOOL', 'id[L12]')
    감소조그출력 = Variable('BOOL', 'id[L13]')
    증가조그금지 = Variable('BOOL', 'id[L16]')
    감소조그금지 = Variable('BOOL', 'id[L17]')
    상대이동선택 = Variable('BOOL', 'id[L33]')

    현재속도 = Variable('DINT', 'id[D4]')
    최대속도 = Variable('DINT', 'id[D6]')
    외부신호 = Variable('INT', 'id[D12]')
    상태 = Variable('INT', 'id[D13]')
    축상태 = Variable('INT', 'id[D14]')
    서보상태 = Variable('INT', 'id[D15]')
    
    계산속도 = Variable('DINT', 'id[D20]')  # 주의: DINT 곱하기를 하므로 4워드에 영향을 준다.
    조그속도 = Variable('DINT', 'id[D24]')
    조그실속 = Variable('DINT', 'id[D26]')

    명령번호 = Variable('INT', 'id[D30]')
    지령번호 = Variable('INT', 'id[D31]')
    명령속도 = Variable('DINT', 'id[D32]')
    명령위치 = Variable('DINT', 'id[D34]')

    위치근접 = Variable('DINT', 'id[D38]')  # 티칭위치로부터 미세이동량 범위 안에 있는 경우
    
    # 배열위치가 지정되는 경우 상대번호를 지정한다.
    # 이후 30개를 비워야 한다.
    #상대시작 = Variable('DINT', 'id[D40]') # 이전위치 값으로 사용

    조그저속 = Variable('DINT', 'id[R90]')
    조그중속 = Variable('DINT', 'id[R92]')
    조그고속 = Variable('DINT', 'id[R94]')
    운전속도 = Variable('DINT', 'id[R96]')
    최고속도 = Variable('DINT', 'id[R98]')

    실행번호 = Variable('INT', 'id[D80]')
    목표위치 = Variable('DINT', 'id[D82]')
    목표속도 = Variable('DINT', 'id[D84]')
    실행위치 = Variable('DINT', 'id[D86]')
    실행속도 = Variable('DINT', 'id[D88]')

    비교위치 = Variable('DINT', 'id[D90]')
    인터락조그속도 = Variable('DINT', 'id[D92]')
    이동량 = Variable('DINT', 'id[D94]')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
        # 정의된 순서대로 내부 위치번호를 부여한다.
        self.plist = []
        lpno = 0
        for var in self.vars:
            p = getattr(self, var)
            if isinstance(p, FaPositionItem):
                self.plist.append(p)
                p.setup(lpno)
                lpno += 1
                
    def emit_서보입력(self, code):
        pass
        
    def emit_서보출력(self, code):
        pass
        
    def emit_이전위치(self, code):
        pass
        
    def emit_위치등록(self, code):
        for p in self.plist:
            p.emit_위치등록(code)
            
    def emit_위치티칭(self, code):
        for p in self.plist:
            p.emit_위치티칭(code)
            
    @logic()
    def emit_control(self, code):
        # ========================================
        # 서보정보 QD75D
        # ========================================
        if true:
            dmov(Md20_이송현재값, 서보위치)
            dsub(서보위치, 서보원점, 현재위치)
            dadd(설비원점, 현재위치)
            dmov(Md22_전송속도, 현재속도)
            dmov(Pr8_속도제한값, 최대속도)
            mov(Md23_축에러번호, 이상코드)
            mov(Md24_축경고번호, 경고코드)
            mov(Md30_외부입력신호, 외부신호)
            mov(Md31_스테이터스, 상태)
            mov(Md26_축동작상태, 축상태)
        if 개별동작:fmov(0, 동시동작, 4)
            

        서보입력()

        if 전원출력:
            out(PowerOn_T, 2)
            if PowerOn_T:
                out(PowerOn)
        if PowerOn and ServoOn:
            # 서보ON에 맞춰서 브레이크가 풀리므로
            # 반드시 지연을 줘야 한다.
            # QD75D 축카드의 경우 시간은 2초 
            out(ServoOn_T, 20)
            if ServoOn_T:
                out(ServoOn)
        if 브레이크출력:
            out(BrakeOff_T, 5)
            if BrakeOff_T:
                out(BrakeOff)
        #if PowerOn and ReadyOn and ServoOn:
        #    out(서보온출력)
        if PowerOn and ReadyOn and ServoOn and BrakeOff:
            out(준비됨)

        # ========================================
        # 알람 QD75D
        # ========================================

        # 동작금지는 자동으로 풀리기 때문에 아주 짧은 경우 놓칠 수 있다.
        # 서보에 대해서는 일단 발생한 금지는 3초간 유지시켜 상황을 판단할 수 있도록 한다.
        # 알람 자체만 유지되는 것이지 동작에 영향을 주지는 않는다.
        if 증가조그금지 or 감소조그금지 or 명령금지:# or 최대부하이상:
            set(동작금지발생)
        else:
            out(동작금지해제_T, 30)
            if 동작금지해제_T:
                rst(동작금지발생)
        if 구역.리셋:
            mov(1, Cd5_축에러리셋)
            
        #if not 개별운전 and 동작금지발생:
        #    out(동시동작금지발생)
        
        # 서보최대부하 제한.
        if true:
            limit(1, 300, 제한부하, 제한부하 )
        if 에러리셋:
                rst(최대부하이상)
        if 준비됨 and 최대부하 > 제한부하:
                set(최대부하이상)
                
        # 서보부하경고
        if true:
            div(제한부하, 10, 부하경고)
            mul(부하경고, 8, 부하경고)
        if 에러리셋:
                rst(부하경고발생)
        if 준비됨 and 최대부하 > 부하경고:
                set(부하경고발생)    
                
        if false:
            out(서보위치값이상)

        # ========================================
        # 가/감속 QD75D
        # ========================================

        if 가속시간 <= 0:
            dmov(1000, 가속시간)
        if 감속시간 <= 0:
            dmov(1000, 감속시간)
        if true:
            dmov(가속시간, Pr9_가속시간0)
            dmov(감속시간, Pr10_감속시간0)

        # ========================================
        # 버튼
        # ========================================
        if true:
            limit(1, 150, 라인.저속, 라인.저속)
            limit(1, 150, 라인.중속, 라인.중속)
            limit(1, 150, 라인.고속, 라인.고속)
            limit(1, 150, 이동속도, 이동속도)

        # 속도버튼
        if not 구간수동금지:
            if 저속버튼 or 동시저속버튼:
                dmov(라인.저속, 이동속도)
            if 중속버튼 or 동시중속버튼:
                dmov(라인.중속, 이동속도)
            if 고속버튼 or 동시고속버튼:
                dmov(라인.고속, 이동속도)
        #if 이동속도 < 0:
        #    dmov(기본속도비율, 이동속도)
        #if 이동속도 > 최대속도비율:
        #    dmov(최대속도비율, 이동속도)
        if 이동속도 < 라인.중속:
            out(저속램프)
        if 이동속도 > 라인.저속 and 이동속도 < 라인.고속:
            out(중속램프)
        if 이동속도 > 라인.중속:
            out(고속램프)

        # 정지버튼
        if (not 구간수동금지 and (정지버튼 or 동시정지버튼)) \
                or 구역.비상정지 \
                or 구역.일시정지:
            set(정지요청)

        # 이동버튼
        if not 구역.비상정지 and not 구간수동금지 and not 위치결정지령:
            out(수동조작가능)

        if 수동조작가능:
            if 원점버튼 or 동시원점버튼:
                out(원점버튼_T, 10)
                if 원점버튼_T:
                    mov(9001, 명령번호)
            if 원점지정버튼 or 동시원점지정버튼:
                out(원점지정버튼_T, 15)
                if 원점지정버튼_T:
                    dmov(서보위치, 서보원점)
                    out(원점지정램프)
            if 이동버튼 or 동시이동버튼:
                mov(100, 명령번호)
            if 상대버튼 or 동시상대버튼:
                ff(상대이동선택)

        # ========================================
        # 조그
        # ========================================
		
        if true:
            dmul(최대속도, 라인.저속, 조그저속)
            ddiv(조그저속, 1000, 조그저속)
            dmul(최대속도, 라인.중속, 조그중속)
            ddiv(조그중속, 1000, 조그중속)
            dmul(최대속도, 라인.고속, 조그고속)
            ddiv(조그고속, 1000, 조그고속)
            dmul(최대속도, 라인.운전속도, 운전속도)
            ddiv(운전속도, 1000, 운전속도)

        if 조그속도 != 이동속도:
            dmov(이동속도, 조그속도)
            if 조그속도 > 최대조그속도:
                dmov(최대조그속도, 조그속도)
            # 속도는 최고속도에 대한 %로 설정되므로,
            # 실제속도를 계산한다.
            dmul(최대속도, 조그속도, 계산속도)
            # 천분률이므로 1000으로 나누는 것이 맞지만
            # 인터락 조그속도가 다시 이것의 절반이기 때문에
            # 다시 2로 나누는 것보다, 더하는 것이 계산에 유리하다.
            ddiv(계산속도, 2000, 계산속도)
            dadd(계산속도, 계산속도, 조그실속)
            dmov(조그실속, Cd17_조그속도)
            # 인터락조그속도는 조그로 움직인 이동량을 유추하기 위한 것인데
            # 막 움직이기 시작했을 때는 대부분 조그속도에 미치지 않기 때문에
            # 조그속도의 절반만 반영한다.
        if true:
            #dmov(조그실속, 인터락조그속도)
            # 인터락 조그속도를 5.00mm/s 로 지정한다
            dmov(5000, 인터락조그속도)

        if 조그속도 <= 10: # 1%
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
                if not 감소조그출력:
                    out(감소조그금지)

        # ========================================
        # 동작위치
        #     실질적으로 이 축에 의해 운영되는 위치에 대한 정보로
        #     실제 상황에 따라 다르다.
        #     따라서 여기서는 그냥 이 위치에 등록이 된다는 것만을 규정한다.
        # ========================================
        if 명령번호 == 0 and p() or 정지요청:
            out(위치명령종료) # 명령취소

        위치등록()

        # ========================================
        # 위치결정
        # ========================================

        if 지령번호 == 0 and not 위치결정지령 and not 동작중:
            out(위치결정가능)
        if 위치결정가능 and 명령번호 != 0:
            mov(명령번호, 지령번호)
        # 동작중에 명령번호가 바뀌면 멈추게 한다.
        if ((위치결정지령 and not 위치결정완료) or 동작중) and 명령번호 != 지령번호:
            set(정지요청)
        if 지령번호 != 0 and not 동작중 and not 이상 and not 정지요청:
            out(위치결정요청)
        if 지령번호 == 9001:
            out(원점수행중)
        if 위치결정요청:
            mov(지령번호, 실행번호)
        if 위치결정요청 and not 위치결정지령:
            out(위치결정준비)

        # 미리 설정된 위치로 이동하는 경우
        if 위치결정준비 and 실행번호 < 100:
            sub(실행번호, 1, Z0)
            add(Z0, Z0)
            dmov(위치시작[Z0], 목표위치)
            
            # 속도값을 별도로 가지고 갈 경우 하기 코드가 추가.
            dmov(속도시작[Z0], 목표속도)
            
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
        if 위치결정준비:
            dmov(목표위치, 비교위치)

        # 운전 데이터를 서보에 설정한다.
        if 위치결정준비 and 실행번호 <= 100:
            # 천분률속도를 실제속도로 바꾼다.
            if 목표속도 <= 0:
                dmov(라인.운전속도, 목표속도)
            dmul(최대속도, 목표속도, 계산속도)
            ddiv(계산속도, 1000, 계산속도)
            dmov(계산속도, 실행속도)
            
            # 위치별 개별속도 설정 - 서보 개별속도 설정 시
            dmov(목표속도, 실행속도)
            
            # 설비좌표를 서보좌표로 바꾼다.
            dsub(목표위치, 설비원점, 실행위치)
            dadd(실행위치, 서보원점, 실행위치)
            sub(실행번호, 1, Z0)
            mul(Z0, 10, Z0)
            fmov(0, Da1_운전패턴[Z0], 10) # 데이터를 지운다.
            mov(H100, Da1_운전패턴[Z0]) # 위치모드
            dmov(실행속도, Da6_지령속도[Z0])
            dmov(실행위치, Da8_위치결정No[Z0])

        # ========================================
        # 인터락 QD75D
        # ========================================

        if true:
            dsub(비교위치, 현재위치, 이동량)
        if 이동량 < 0:
            dneg(이동량)
        if 이동량 < 100:
            out(미세이동)
        if 비교위치 > 현재위치:
            out(증가이동)
        if 비교위치 < 현재위치:
            out(감소이동)
        if 위치결정지령 and not 원점수행중:
            if (not 미세이동 and ((증가이동 and 증가이동금지) or (감소이동 and 감소이동금지)) or 최대부하이상) \
            or ((증가한계 != 감소한계) and (비교위치 > 증가한계 or 비교위치 < 감소한계)):
                out(명령금지)
        #if 위치결정지령 and 최대부하이상:
        #    set(명령금지)
        if 명령금지:
            set(정지요청)
            rst(위치결정확정)

        # ========================================
        # 위치결정 실행  QD75D
        # ========================================
        # 위치결정지령이 내려졌는데 1.5초내에 위치결정을 시작하지 않으면 취소한다.
        # 위치결정요청이 살아 있다면 위치결정지령이 다시 내려진다.
        if 위치결정지령 and not 위치결정기동완료:
            out(위치결정_T, 15)
            if 위치결정_T:
                rst(위치결정지령)
        if 위치결정준비 and not 위치결정기동완료:
            mov(실행번호, Cd3_위치결정기동No)
            set(위치결정지령)
        if 위치결정지령 and 위치결정확정:
            out(위치결정기동신호)
            if (위치결정중 or 이상) and not 동작중:
                out(위치결정완료)
                if 이상:
                    out(위치결정이상)
            # QD77에서 위치결정기동완료인데 동작중이 아닌 경우가 있다.
            # 동작중 신호가 늦는 것으로 보인다.
            # 그래서 둘 모두가 ON일 때를 위치결정중이라고 하고 이 때를 진짜 위치결정기동완료로 본다.          
            if 위치결정기동완료 and 동작중:
                out(위치결정중)
        # 프로그램의 다른 부분에서 설정하는 금지가 반영될 수 있도록
        # 위치결정요청을 위치결정지령으로 바꾸는 것을 한 스캔 지연시킨다.
        if 위치결정지령:
            out(위치결정확정)
        if 위치결정완료:
            rst(위치결정지령)
            if 명령번호 == 지령번호:
                mov(0, 명령번호)
                mov(0, 지령번호)

        # ========================================
        # 전원 & 브레이크 QD75D
        # ========================================

        # 전원은 축별로 구별되어 있지 않을 수 있고,
        # 브레이크는 없는 경우도 있기 때문에,
        # 전원확인이나
        # 전원과 브레이크에 대한 실제 출력은 밖에서 해줘야 한다.

        # 전원
        if 전원버튼 and not 구간수동금지 :
            ff(전원명령)
        if p(구역.운전준비요청):
            set(전원명령)
        if p(제어전원확인):
            set(전원명령)
        if 전원명령 and (전원확인 or true):
            out(전원출력)
        if 전원출력 or (전원명령 and 보통깜빡이):
            out(전원램프)

        # 브레이크
        if 강제해제버튼 and not 구간수동금지:
            ff(강제해제)
        if 전원출력:
            rst(강제해제)
        if 강제해제:
            out(강제해제램프)
        #if (전원출력 and ServoOn) or (not 전원출력 and 강제해제):
        if 서보온출력 or (not 전원출력 and 강제해제):
            out(브레이크출력)
        if 전원출력 and ServoOn:
            out(서보온출력)
        
            
        # 서보ON off 지령 - 1 이면 오프
        #if not 전원출력 and 브레이크출력:
        #    mov(1, Cd100_서보오프지령)
        #else:
        #    mov(0, Cd100_서보오프지령)

        # ========================================
        # 정지 QD75D
        # ========================================

        if 정지요청:
            rst(위치결정지령)
            mov(0, 명령번호)
            mov(0, 지령번호)
            if not 동작중:
                out(정지확인_T, 5)
                if 정지확인_T:
                    rst(정지요청)

        # ========================================
        # 램프  QD75D
        # ========================================

        if 준비됨:
            out(준비됨램프)
        if 동작중:
            out(동작중램프)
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
        # 서보출력  QD75D
        # ========================================

        서보출력()
        이전위치()
            
        # ========================================
        # 티칭  QD75D
        # ========================================
        
        위치티칭()
        
    @logic
    def emit_alarm(self, code):
        if 제어전원확인:
            if not 준비됨:
                raise 서보오프알람 from ('이상', '서보오프')
            if 준비됨:
                if not 원점:
                    raise 원점이상알람 from ('이상', '원점이상')
                #if 이상 or 최대부하이상 or (경고 and false):
                if 이상 or not 서보알람 or (경고 and false):
                    raise 서보이상알람 from ('이상', '서보이상')
        #if 부하경고발생:
        #    raise 부하경고알람 from ('경고', '부하경고')
        if 동작금지발생:
            raise 동작금지알람 from ('경고', '동작금지')
        # 
        if 위치이상발생:
            raise 서보위치알람 from ('이상', '위치이상')
            
        if 증가한계 == 0 and 감소한계 == 0:
            rst(서보위치값이상)
        if 서보위치값이상:
            raise 서보위치값알람 from ('이상', 'DATA이상')
            
# ========================================
# QD75MS
# ========================================
class FaServoAxis(FaServoUnit):
    현재위치 = Variable('DINT', 'id[R0]')
    서보위치 = Variable('DINT', 'id[R2]')

    버튼 = Variable('BOOL', 'id[R4]')
    전원버튼 = Variable('BOOL', 'id[R4.0]')
    원점버튼 = Variable('BOOL', 'id[R4.1]')
    이동버튼 = Variable('BOOL', 'id[R4.2]')
    정지버튼 = Variable('BOOL', 'id[R4.3]')
    증가조그버튼 = Variable('BOOL', 'id[R4.4]')
    감소조그버튼 = Variable('BOOL', 'id[R4.5]')
    상대버튼 = Variable('BOOL', 'id[R4.6]')
    고속버튼 = Variable('BOOL', 'id[R4.7]')
    중속버튼 = Variable('BOOL', 'id[R4.8]')
    저속버튼 = Variable('BOOL', 'id[R4.9]')
    원점지정버튼 = Variable('BOOL', 'id[R4.A]')
    강제해제버튼 = Variable('BOOL', 'id[R4.B]')
    
    # 이전위치 저장을 위한 버튼 추가.
    이전위치버튼 = Variable('BOOL', 'id[R4.C]')
    
    # 서보개별/동시 운전버튼
    #개별운전  = Variable('BOOL', 'id[R4.D]')
    
    
    동작램프 = Variable('BOOL', 'id[R5]')
    전원램프 = Variable('BOOL', 'id[R5.0]')
    원점버튼램프 = Variable('BOOL', 'id[R5.1]')
    이동램프 = Variable('BOOL', 'id[R5.2]')
    정지램프 = Variable('BOOL', 'id[R5.3]')
    증가조그램프 = Variable('BOOL', 'id[R5.4]')
    감소조그램프 = Variable('BOOL', 'id[R5.5]')
    상대램프 = Variable('BOOL', 'id[R5.6]')
    고속램프 = Variable('BOOL', 'id[R5.7]')
    중속램프 = Variable('BOOL', 'id[R5.8]')
    저속램프 = Variable('BOOL', 'id[R5.9]')
    원점지정램프 = Variable('BOOL', 'id[R5.A]')
    강제해제램프 = Variable('BOOL', 'id[R5.B]')
    
    # 이전위치 저장을 위한 추가.
    이전위치램프 = Variable('BOOL', 'id[R5.C]')
    
    
    # 상태램프
    상태램프 = Variable('BOOL', 'id[R7]')
    준비됨램프 = Variable('BOOL', 'id[R7.0]')
    동작중램프 = Variable('BOOL', 'id[R7.1]')
    이상램프 = Variable('BOOL', 'id[R7.2]')
    원점램프 = Variable('BOOL', 'id[R7.3]')
    RLS램프 = Variable('BOOL', 'id[R7.4]')
    DOG램프 = Variable('BOOL', 'id[R7.5]')
    FLS램프 = Variable('BOOL', 'id[R7.6]')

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

    #위치버튼 = Variable('DINT', 'id[R26]')
    위치버튼 = Variable('INT', 'id[R26]')
    #위치램프 = Variable('DINT', 'id[R28]')
    위치램프 = Variable('INT', 'id[R28]')

    회생부하 = Variable('INT', 'id[R30]')
    부하율 = Variable('INT', 'id[R31]')
    최대부하 = Variable('INT', 'id[R32]')
    제한부하 = Variable('INT', 'id[R34]')
    부하경고 = Variable('INT', 'id[R35]')
    #현재속도 = Variable('DINT', 'id[R36]')
    
    #============================================
    # 서보동시동작 FaServoAxis QD75MS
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
    
    개별동작 = Variable('BOOL', 'id[R36.F]')
    동시위치버튼 = Variable('INT', 'id[R38]')
    동시표버튼 = Variable('INT', 'id[R39]')
    
    # 내부위치값을 담기 위한 것이다.
    # 이후 60워드는 다른 용도로 사용하면 안된다.
    위치시작 = Variable('DINT', 'id[R40]')
    
    속도시작 = Variable('DINT', 'id[R60]')
    #속도시작 = Variable('DINT', '위치표.속도')

    # -------------------------------------------

    최대속도비율 = Variable('DINT', 'K1000')
    기본속도비율 = Variable('DINT', 'K1')
    최대조그속도 = Variable('DINT', 'K250')

    PowerOn_T = Variable('TIMER')
    ServoOn_T = Variable('TIMER')
    BrakeOff_T = Variable('TIMER')
    동작금지해제_T = Variable('TIMER')
    정지확인_T = Variable('TIMER')
    원점버튼_T = Variable('TIMER')
    원점지정버튼_T = Variable('TIMER')
    위치결정_T = Variable('TIMER')
    # 이전위치 저장을 위한 추가.
    이전위치_T = Variable('TIMER')

    서보오프알람 = Variable('ALARM')
    원점이상알람 = Variable('ALARM')
    서보이상알람 = Variable('ALARM')
    동작금지알람 = Variable('ALARM')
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
    
    # 내부적으로 30개의 위치명령이 가능하므로
    # 이 이후로 30개를 비워야 한다.
    # 같은 이후로 L은 상태와 램프를 위해 60개를
    # D는 상대번호를 위해 30개를
    # R은 내부위치값을 위해 30개(60워드)를 비워야 한다.
    명령시작 = Variable('BOOL', 'id[M40]')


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

    준비됨 = Variable('BOOL', 'id[L0]')
    동작중 = Variable('BOOL', 'id[L1]')
    이상 = Variable('BOOL', 'id[L2]')
    원점 = Variable('BOOL', 'id[L3]')
    원점요구 = Variable('BOOL', 'id[L4]')
    경고 = Variable('BOOL', 'id[L9]')
    전원명령 = Variable('BOOL', 'id[L10]')
    증가조그출력 = Variable('BOOL', 'id[L12]')
    감소조그출력 = Variable('BOOL', 'id[L13]')
    증가조그금지 = Variable('BOOL', 'id[L16]')
    감소조그금지 = Variable('BOOL', 'id[L17]')
    상대이동선택 = Variable('BOOL', 'id[L33]')

    현재속도 = Variable('DINT', 'id[D4]')
    최대속도 = Variable('DINT', 'id[D6]')
    외부신호 = Variable('INT', 'id[D12]')
    상태 = Variable('INT', 'id[D13]')
    축상태 = Variable('INT', 'id[D14]')
    서보상태 = Variable('INT', 'id[D15]')
    
    계산속도 = Variable('DINT', 'id[D20]')  # 주의: DINT 곱하기를 하므로 4워드에 영향을 준다.
    조그속도 = Variable('DINT', 'id[D24]')
    조그실속 = Variable('DINT', 'id[D26]')

    명령번호 = Variable('INT', 'id[D30]')
    지령번호 = Variable('INT', 'id[D31]')
    명령속도 = Variable('DINT', 'id[D32]')
    명령위치 = Variable('DINT', 'id[D34]')

    위치근접 = Variable('DINT', 'id[D38]')  # 티칭위치로부터 미세이동량 범위 안에 있는 경우
    
    # 배열위치가 지정되는 경우 상대번호를 지정한다.
    # 이후 30개를 비워야 한다.
    #상대시작 = Variable('DINT', 'id[D40]') # 이전위치 값으로 사용

    조그저속 = Variable('DINT', 'id[R90]')
    조그중속 = Variable('DINT', 'id[R92]')
    조그고속 = Variable('DINT', 'id[R94]')
    운전속도 = Variable('DINT', 'id[R96]')
    최고속도 = Variable('DINT', 'id[R98]')

    실행번호 = Variable('INT', 'id[D80]')
    목표위치 = Variable('DINT', 'id[D82]')
    목표속도 = Variable('DINT', 'id[D84]')
    실행위치 = Variable('DINT', 'id[D86]')
    실행속도 = Variable('DINT', 'id[D88]')

    비교위치 = Variable('DINT', 'id[D90]')
    인터락조그속도 = Variable('DINT', 'id[D92]')
    이동량 = Variable('DINT', 'id[D94]')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
        # 정의된 순서대로 내부 위치번호를 부여한다.
        self.plist = []
        lpno = 0
        for var in self.vars:
            p = getattr(self, var)
            if isinstance(p, FaPositionItem):
                self.plist.append(p)
                p.setup(lpno)
                lpno += 1
                
    def emit_서보입력(self, code):
        pass
        
    def emit_서보출력(self, code):
        pass
        
    def emit_이전위치(self, code):
        pass
        
    def emit_위치등록(self, code):
        for p in self.plist:
            p.emit_위치등록(code)
            
    def emit_위치티칭(self, code):
        for p in self.plist:
            p.emit_위치티칭(code)
            
    @logic()
    def emit_control(self, code):
        # ========================================
        # 서보정보 QD75MS
        # ========================================
        if true:
            dmov(Md20_이송현재값, 서보위치)
            dsub(서보위치, 서보원점, 현재위치)
            dadd(설비원점, 현재위치)
            dmov(Md22_전송속도, 현재속도)
            dmov(Pr8_속도제한값, 최대속도)
            mov(Md23_축에러번호, 이상코드)
            mov(Md24_축경고번호, 경고코드)
            mov(Md30_외부입력신호, 외부신호)
            mov(Md31_스테이터스, 상태)
            mov(Md26_축동작상태, 축상태)
            mov(Md108_서보Status , 서보상태)
            mov(Md109_회생부하율, 회생부하)
            mov(Md110_실효부하율, 부하율)
            mov(Md111_피크부하율, 최대부하)
        if 개별동작:fmov(0, 동시동작, 4)
            

        서보입력()

        if 전원출력:
            out(PowerOn_T, 2)
            if PowerOn_T:
                out(PowerOn)
        if PowerOn and ServoOn:
            # 서보ON에 맞춰서 브레이크가 풀리므로
            # 반드시 지연을 줘야 한다.
            out(ServoOn_T, 5)
            if ServoOn_T:
                out(ServoOn)
        if 브레이크출력:
            out(BrakeOff_T, 5)
            if BrakeOff_T:
                out(BrakeOff)
        if PowerOn and ReadyOn and ServoOn and BrakeOff:
            out(준비됨)

        # ========================================
        # 알람
        # ========================================

        # 동작금지는 자동으로 풀리기 때문에 아주 짧은 경우 놓칠 수 있다.
        # 서보에 대해서는 일단 발생한 금지는 3초간 유지시켜 상황을 판단할 수 있도록 한다.
        # 알람 자체만 유지되는 것이지 동작에 영향을 주지는 않는다.
        if 증가조그금지 or 감소조그금지 or 명령금지 or 최대부하이상:
            set(동작금지발생)
        else:
            out(동작금지해제_T, 30)
            if 동작금지해제_T:
                rst(동작금지발생)
        if 구역.리셋:
            mov(1, Cd5_축에러리셋)
            
        #if not 개별운전 and 동작금지발생:
        #    out(동시동작금지발생)
        
        # 서보최대부하 제한.
        if true:
            limit(1, 300, 제한부하, 제한부하 )
        if 에러리셋:
                rst(최대부하이상)
        if 준비됨 and 최대부하 > 제한부하:
                set(최대부하이상)
                
        # 서보부하경고
        if true:
            div(제한부하, 10, 부하경고)
            mul(부하경고, 8, 부하경고)
        if 에러리셋:
                rst(부하경고발생)
        if 준비됨 and 최대부하 > 부하경고:
                set(부하경고발생)    
                
        if false:
            out(서보위치값이상)

        # ========================================
        # 가/감속
        # ========================================

        if 가속시간 <= 0:
            dmov(1000, 가속시간)
        if 감속시간 <= 0:
            dmov(1000, 감속시간)
        if true:
            dmov(가속시간, Pr9_가속시간0)
            dmov(감속시간, Pr10_감속시간0)

        # ========================================
        # 버튼
        # ========================================
        if true:
            limit(1, 150, 라인.저속, 라인.저속)
            limit(1, 150, 라인.중속, 라인.중속)
            limit(1, 150, 라인.고속, 라인.고속)
            limit(1, 150, 이동속도, 이동속도)

        # 속도버튼
        if not 구간수동금지:
            if 저속버튼 or 동시저속버튼:
                dmov(라인.저속, 이동속도)
            if 중속버튼 or 동시중속버튼:
                dmov(라인.중속, 이동속도)
            if 고속버튼 or 동시고속버튼:
                dmov(라인.고속, 이동속도)
        #if 이동속도 < 0:
        #    dmov(기본속도비율, 이동속도)
        #if 이동속도 > 최대속도비율:
        #    dmov(최대속도비율, 이동속도)
        if 이동속도 < 라인.중속:
            out(저속램프)
        if 이동속도 > 라인.저속 and 이동속도 < 라인.고속:
            out(중속램프)
        if 이동속도 > 라인.중속:
            out(고속램프)

        # 정지버튼
        if (not 구간수동금지 and (정지버튼 or 동시정지버튼)) \
                or 구역.비상정지 \
                or 구역.일시정지:
            set(정지요청)

        # 이동버튼
        if not 구역.비상정지 and not 구간수동금지 and not 위치결정지령:
            out(수동조작가능)

        if 수동조작가능:
            if 원점버튼 or 동시원점버튼:
                out(원점버튼_T, 10)
                if 원점버튼_T:
                    mov(9001, 명령번호)
            if 원점지정버튼 or 동시원점지정버튼:
                out(원점지정버튼_T, 15)
                if 원점지정버튼_T:
                    dmov(서보위치, 서보원점)
                    out(원점지정램프)
            if 이동버튼 or 동시이동버튼:
                mov(100, 명령번호)
            if 상대버튼 or 동시상대버튼:
                ff(상대이동선택)

        # ========================================
        # 조그
        # ========================================
		
        if true:
            dmul(최대속도, 라인.저속, 조그저속)
            ddiv(조그저속, 1000, 조그저속)
            dmul(최대속도, 라인.중속, 조그중속)
            ddiv(조그중속, 1000, 조그중속)
            dmul(최대속도, 라인.고속, 조그고속)
            ddiv(조그고속, 1000, 조그고속)
            dmul(최대속도, 라인.운전속도, 운전속도)
            ddiv(운전속도, 1000, 운전속도)

        if 조그속도 != 이동속도:
            dmov(이동속도, 조그속도)
            if 조그속도 > 최대조그속도:
                dmov(최대조그속도, 조그속도)
            # 속도는 최고속도에 대한 %로 설정되므로,
            # 실제속도를 계산한다.
            dmul(최대속도, 조그속도, 계산속도)
            # 천분률이므로 1000으로 나누는 것이 맞지만
            # 인터락 조그속도가 다시 이것의 절반이기 때문에
            # 다시 2로 나누는 것보다, 더하는 것이 계산에 유리하다.
            ddiv(계산속도, 2000, 계산속도)
            dadd(계산속도, 계산속도, 조그실속)
            dmov(조그실속, Cd17_조그속도)
            # 인터락조그속도는 조그로 움직인 이동량을 유추하기 위한 것인데
            # 막 움직이기 시작했을 때는 대부분 조그속도에 미치지 않기 때문에
            # 조그속도의 절반만 반영한다.
            dmov(조그실속, 인터락조그속도)

        if 조그속도 <= 10: # 1%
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
                if not 감소조그출력:
                    out(감소조그금지)

        # ========================================
        # 동작위치
        #     실질적으로 이 축에 의해 운영되는 위치에 대한 정보로
        #     실제 상황에 따라 다르다.
        #     따라서 여기서는 그냥 이 위치에 등록이 된다는 것만을 규정한다.
        # ========================================
        if 명령번호 == 0 and p() or 정지요청:
            out(위치명령종료) # 명령취소

        위치등록()

        # ========================================
        # 위치결정
        # ========================================

        if 지령번호 == 0 and not 위치결정지령 and not 동작중:
            out(위치결정가능)
        if 위치결정가능 and 명령번호 != 0:
            mov(명령번호, 지령번호)
        # 동작중에 명령번호가 바뀌면 멈추게 한다.
        if ((위치결정지령 and not 위치결정완료) or 동작중) and 명령번호 != 지령번호:
            set(정지요청)
        if 지령번호 != 0 and not 동작중 and not 이상 and not 정지요청:
            out(위치결정요청)
        if 지령번호 == 9001:
            out(원점수행중)
        if 위치결정요청:
            mov(지령번호, 실행번호)
        if 위치결정요청 and not 위치결정지령:
            out(위치결정준비)

        # 미리 설정된 위치로 이동하는 경우
        if 위치결정준비 and 실행번호 < 100:
            sub(실행번호, 1, Z0)
            add(Z0, Z0)
            dmov(위치시작[Z0], 목표위치)
            
            # 속도값을 별도로 가지고 갈 경우 하기 코드가 추가.
            dmov(속도시작[Z0], 목표속도)
            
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
        if 위치결정준비:
            dmov(목표위치, 비교위치)

        # 운전 데이터를 서보에 설정한다.
        if 위치결정준비 and 실행번호 <= 100:
            # 천분률속도를 실제속도로 바꾼다.
            if 목표속도 <= 0:
                dmov(라인.운전속도, 목표속도)
            dmul(최대속도, 목표속도, 계산속도)
            ddiv(계산속도, 1000, 계산속도)
            dmov(계산속도, 실행속도)
            
            # 위치별 개별속도 설정 - 서보 개별속도 설정 시
            dmov(목표속도, 실행속도)
            
            # 설비좌표를 서보좌표로 바꾼다.
            dsub(목표위치, 설비원점, 실행위치)
            dadd(실행위치, 서보원점, 실행위치)
            sub(실행번호, 1, Z0)
            mul(Z0, 10, Z0)
            fmov(0, Da1_운전패턴[Z0], 10) # 데이터를 지운다.
            mov(H100, Da1_운전패턴[Z0]) # 위치모드
            dmov(실행속도, Da6_지령속도[Z0])
            dmov(실행위치, Da8_위치결정No[Z0])

        # ========================================
        # 인터락
        # ========================================

        if true:
            dsub(비교위치, 현재위치, 이동량)
        if 이동량 < 0:
            dneg(이동량)
        if 이동량 < 100:
            out(미세이동)
        if 비교위치 > 현재위치:
            out(증가이동)
        if 비교위치 < 현재위치:
            out(감소이동)
        if 위치결정지령 and not 원점수행중:
            if (not 미세이동 and ((증가이동 and 증가이동금지) or (감소이동 and 감소이동금지)) or 최대부하이상) \
            or ((증가한계 != 감소한계) and (비교위치 > 증가한계 or 비교위치 < 감소한계)):
                out(명령금지)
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
        if 위치결정지령 and not 위치결정기동완료:
            out(위치결정_T, 15)
            if 위치결정_T:
                rst(위치결정지령)
        if 위치결정준비 and not 위치결정기동완료:
            mov(실행번호, Cd3_위치결정기동No)
            set(위치결정지령)
        if 위치결정지령 and 위치결정확정:
            out(위치결정기동신호)
            if (위치결정중 or 이상) and not 동작중:
                out(위치결정완료)
                if 이상:
                    out(위치결정이상)
            # QD77에서 위치결정기동완료인데 동작중이 아닌 경우가 있다.
            # 동작중 신호가 늦는 것으로 보인다.
            # 그래서 둘 모두가 ON일 때를 위치결정중이라고 하고 이 때를 진짜 위치결정기동완료로 본다.          
            if 위치결정기동완료 and 동작중:
                out(위치결정중)
        # 프로그램의 다른 부분에서 설정하는 금지가 반영될 수 있도록
        # 위치결정요청을 위치결정지령으로 바꾸는 것을 한 스캔 지연시킨다.
        if 위치결정지령:
            out(위치결정확정)
        if 위치결정완료:
            rst(위치결정지령)
            if 명령번호 == 지령번호:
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
        if 전원버튼 and not 구간수동금지 :
            ff(전원명령)
        if p(구역.운전준비요청):
            set(전원명령)
        if p(제어전원확인):
            set(전원명령)
        if 전원명령 and (전원확인 or true):
            out(전원출력)
        if 전원출력 or (전원명령 and 보통깜빡이):
            out(전원램프)

        # 브레이크
        if 강제해제버튼 and not 구간수동금지:
            ff(강제해제)
        if 전원출력:
            rst(강제해제)
        if 강제해제:
            out(강제해제램프)
        if (전원출력 and ServoOn) or (not 전원출력 and 강제해제):
            out(브레이크출력)
            
        # 서보ON off 지령 - 1 이면 오프
        if not 전원출력 and 브레이크출력:
            mov(1, Cd100_서보오프지령)
        else:
            mov(0, Cd100_서보오프지령)

        # ========================================
        # 정지
        # ========================================

        if 정지요청:
            rst(위치결정지령)
            mov(0, 명령번호)
            mov(0, 지령번호)
            if not 동작중:
                out(정지확인_T, 5)
                if 정지확인_T:
                    rst(정지요청)

        # ========================================
        # 램프
        # ========================================

        if 준비됨:
            out(준비됨램프)
        if 동작중:
            out(동작중램프)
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
            
        # ========================================
        # 티칭
        # ========================================
        
        위치티칭()
        
    @logic
    def emit_alarm(self, code):
        if 제어전원확인:
            if not 준비됨:
                raise 서보오프알람 from ('이상', '서보오프')
            if 준비됨:
                if not 원점:
                    raise 원점이상알람 from ('이상', '원점이상')
                if 이상 or 최대부하이상 or (경고 and false):
                    raise 서보이상알람 from ('이상', '서보이상')
        if 부하경고발생:
            raise 부하경고알람 from ('경고', '부하경고')
        if 동작금지발생:
            raise 동작금지알람 from ('경고', '동작금지')
        # 
        if 위치이상발생:
            raise 서보위치알람 from ('이상', '위치이상')
            
        if 증가한계 == 0 and 감소한계 == 0:
            rst(서보위치값이상)
        if 서보위치값이상:
            raise 서보위치값알람 from ('이상', 'DATA이상')
            
class FaServoAxis1(FaServoUnit):
    현재위치 = Variable('DINT', 'id[R0]')
    서보위치 = Variable('DINT', 'id[R2]')

    버튼 = Variable('BOOL', 'id[R4]')
    전원버튼 = Variable('BOOL', 'id[R4.0]')
    원점버튼 = Variable('BOOL', 'id[R4.1]')
    이동버튼 = Variable('BOOL', 'id[R4.2]')
    정지버튼 = Variable('BOOL', 'id[R4.3]')
    증가조그버튼 = Variable('BOOL', 'id[R4.4]')
    감소조그버튼 = Variable('BOOL', 'id[R4.5]')
    상대버튼 = Variable('BOOL', 'id[R4.6]')
    고속버튼 = Variable('BOOL', 'id[R4.7]')
    중속버튼 = Variable('BOOL', 'id[R4.8]')
    저속버튼 = Variable('BOOL', 'id[R4.9]')
    원점지정버튼 = Variable('BOOL', 'id[R4.A]')
    강제해제버튼 = Variable('BOOL', 'id[R4.B]')
    
    # 이전위치 저장을 위한 버튼 추가.
    이전위치버튼 = Variable('BOOL', 'id[R4.C]')

    동작램프 = Variable('BOOL', 'id[R5]')
    전원램프 = Variable('BOOL', 'id[R5.0]')
    원점버튼램프 = Variable('BOOL', 'id[R5.1]')
    이동램프 = Variable('BOOL', 'id[R5.2]')
    정지램프 = Variable('BOOL', 'id[R5.3]')
    증가조그램프 = Variable('BOOL', 'id[R5.4]')
    감소조그램프 = Variable('BOOL', 'id[R5.5]')
    상대램프 = Variable('BOOL', 'id[R5.6]')
    고속램프 = Variable('BOOL', 'id[R5.7]')
    중속램프 = Variable('BOOL', 'id[R5.8]')
    저속램프 = Variable('BOOL', 'id[R5.9]')
    원점지정램프 = Variable('BOOL', 'id[R5.A]')
    강제해제램프 = Variable('BOOL', 'id[R5.B]')
    
    # 이전위치 저장을 위한 추가.
    이전위치램프 = Variable('BOOL', 'id[R5.C]')
    # 이전위치 저장을 위한 추가.
    Dummy = Variable('BOOL', 'id[R6]')

    상태램프 = Variable('BOOL', 'id[R7]')
    준비됨램프 = Variable('BOOL', 'id[R7.0]')
    동작중램프 = Variable('BOOL', 'id[R7.1]')
    이상램프 = Variable('BOOL', 'id[R7.2]')
    원점램프 = Variable('BOOL', 'id[R7.3]')
    RLS램프 = Variable('BOOL', 'id[R7.4]')
    DOG램프 = Variable('BOOL', 'id[R7.5]')
    FLS램프 = Variable('BOOL', 'id[R7.6]')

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

    위치버튼 = Variable('DINT', 'id[R26]')
    위치램프 = Variable('DINT', 'id[R28]')

    회생부하 = Variable('INT', 'id[R30]')
    부하율 = Variable('INT', 'id[R31]')
    최대부하 = Variable('INT', 'id[R32]')
    제한부하 = Variable('INT', 'id[R34]')
    부하경고 = Variable('INT', 'id[R35]')
    현재속도 = Variable('DINT', 'id[R36]')
    
    # 내부위치값을 담기 위한 것이다.
    # 이후 60워드는 다른 용도로 사용하면 안된다.
    위치시작 = Variable('DINT', 'id[R40]')
    
    속도시작 = Variable('DINT', 'id[R60]')

    # -------------------------------------------

    최대속도비율 = Variable('DINT', 'K1000')
    기본속도비율 = Variable('DINT', 'K1')
    최대조그속도 = Variable('DINT', 'K250')

    PowerOn_T = Variable('TIMER')
    ServoOn_T = Variable('TIMER')
    BrakeOff_T = Variable('TIMER')
    동작금지해제_T = Variable('TIMER')
    정지확인_T = Variable('TIMER')
    원점버튼_T = Variable('TIMER')
    원점지정버튼_T = Variable('TIMER')
    위치결정_T = Variable('TIMER')
    # 이전위치 저장을 위한 추가.
    이전위치_T = Variable('TIMER')

    서보오프알람 = Variable('ALARM')
    원점이상알람 = Variable('ALARM')
    서보이상알람 = Variable('ALARM')
    동작금지알람 = Variable('ALARM')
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
    
    # 내부적으로 30개의 위치명령이 가능하므로
    # 이 이후로 30개를 비워야 한다.
    # 같은 이후로 L은 상태와 램프를 위해 60개를
    # D는 상대번호를 위해 30개를
    # R은 내부위치값을 위해 30개(60워드)를 비워야 한다.
    명령시작 = Variable('BOOL', 'id[M40]')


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

    준비됨 = Variable('BOOL', 'id[L0]')
    동작중 = Variable('BOOL', 'id[L1]')
    이상 = Variable('BOOL', 'id[L2]')
    원점 = Variable('BOOL', 'id[L3]')
    원점요구 = Variable('BOOL', 'id[L4]')
    경고 = Variable('BOOL', 'id[L9]')
    전원명령 = Variable('BOOL', 'id[L10]')
    증가조그출력 = Variable('BOOL', 'id[L12]')
    감소조그출력 = Variable('BOOL', 'id[L13]')
    증가조그금지 = Variable('BOOL', 'id[L16]')
    감소조그금지 = Variable('BOOL', 'id[L17]')
    상대이동선택 = Variable('BOOL', 'id[L33]')

    현재속도 = Variable('DINT', 'id[D4]')
    최대속도 = Variable('DINT', 'id[D6]')
    외부신호 = Variable('INT', 'id[D12]')
    상태 = Variable('INT', 'id[D13]')
    축상태 = Variable('INT', 'id[D14]')
    서보상태 = Variable('INT', 'id[D15]')
    
    계산속도 = Variable('DINT', 'id[D20]')  # 주의: DINT 곱하기를 하므로 4워드에 영향을 준다.
    조그속도 = Variable('DINT', 'id[D24]')
    조그실속 = Variable('DINT', 'id[D26]')

    명령번호 = Variable('INT', 'id[D30]')
    지령번호 = Variable('INT', 'id[D31]')
    명령속도 = Variable('DINT', 'id[D32]')
    명령위치 = Variable('DINT', 'id[D34]')

    위치근접 = Variable('DINT', 'id[D38]')  # 티칭위치로부터 미세이동량 범위 안에 있는 경우
    
    # 배열위치가 지정되는 경우 상대번호를 지정한다.
    # 이후 30개를 비워야 한다.
    #상대시작 = Variable('DINT', 'id[D40]') # 이전위치 값으로 사용

    조그저속 = Variable('DINT', 'id[R90]')
    조그중속 = Variable('DINT', 'id[R92]')
    조그고속 = Variable('DINT', 'id[R94]')
    운전속도 = Variable('DINT', 'id[R96]')
    최고속도 = Variable('DINT', 'id[R98]')

    실행번호 = Variable('INT', 'id[D80]')
    목표위치 = Variable('DINT', 'id[D82]')
    목표속도 = Variable('DINT', 'id[D84]')
    실행위치 = Variable('DINT', 'id[D86]')
    실행속도 = Variable('DINT', 'id[D88]')

    비교위치 = Variable('DINT', 'id[D90]')
    인터락조그속도 = Variable('DINT', 'id[D92]')
    이동량 = Variable('DINT', 'id[D94]')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
        # 정의된 순서대로 내부 위치번호를 부여한다.
        self.plist = []
        lpno = 0
        for var in self.vars:
            p = getattr(self, var)
            if isinstance(p, FaPositionItem):
                self.plist.append(p)
                p.setup(lpno)
                lpno += 1
                
    def emit_서보입력(self, code):
        pass
        
    def emit_서보출력(self, code):
        pass
        
    def emit_이전위치(self, code):
        pass
        
    def emit_위치등록(self, code):
        for p in self.plist:
            p.emit_위치등록(code)
            
    def emit_위치티칭(self, code):
        for p in self.plist:
            p.emit_위치티칭(code)
            
    @logic()
    def emit_control(self, code):
        # ========================================
        # 서보정보
        # ========================================
        if true:
            dmov(Md20_이송현재값, 서보위치)
            dsub(서보위치, 서보원점, 현재위치)
            dadd(설비원점, 현재위치)
            dmov(Md22_전송속도, 현재속도)
            dmov(Pr8_속도제한값, 최대속도)
            mov(Md23_축에러번호, 이상코드)
            mov(Md24_축경고번호, 경고코드)
            mov(Md30_외부입력신호, 외부신호)
            mov(Md31_스테이터스, 상태)
            mov(Md26_축동작상태, 축상태)
            mov(Md108_서보Status , 서보상태)
            mov(Md109_회생부하율, 회생부하)
            mov(Md110_실효부하율, 부하율)
            mov(Md111_피크부하율, 최대부하)

        서보입력()

        if 전원출력:
            out(PowerOn_T, 2)
            if PowerOn_T:
                out(PowerOn)
        if PowerOn and ServoOn:
            # 서보ON에 맞춰서 브레이크가 풀리므로
            # 반드시 지연을 줘야 한다.
            out(ServoOn_T, 5)
            if ServoOn_T:
                out(ServoOn)
        if 브레이크출력:
            out(BrakeOff_T, 5)
            if BrakeOff_T:
                out(BrakeOff)
        if PowerOn and ReadyOn and ServoOn and BrakeOff:
            out(준비됨)

        # ========================================
        # 알람
        # ========================================

        # 동작금지는 자동으로 풀리기 때문에 아주 짧은 경우 놓칠 수 있다.
        # 서보에 대해서는 일단 발생한 금지는 3초간 유지시켜 상황을 판단할 수 있도록 한다.
        # 알람 자체만 유지되는 것이지 동작에 영향을 주지는 않는다.
        if 증가조그금지 or 감소조그금지 or 명령금지 or 최대부하이상:
            set(동작금지발생)
        else:
            out(동작금지해제_T, 30)
            if 동작금지해제_T:
                rst(동작금지발생)
        if 구역.리셋:
            mov(1, Cd5_축에러리셋)

        # 서보최대부하 제한.
        if true:
            limit(1, 300, 제한부하, 제한부하 )
        if 에러리셋:
                rst(최대부하이상)
        if 준비됨 and 최대부하 > 제한부하:
                set(최대부하이상)
                
        # 서보부하경고
        if true:
            div(제한부하, 10, 부하경고)
            mul(부하경고, 8, 부하경고)
        if 에러리셋:
                rst(부하경고발생)
        if 준비됨 and 최대부하 > 부하경고:
                set(부하경고발생)    
                
        if false:
            out(서보위치값이상)
            
        # ========================================
        # 가/감속
        # ========================================

        if 가속시간 <= 0:
            dmov(1000, 가속시간)
        if 감속시간 <= 0:
            dmov(1000, 감속시간)
        if true:
            dmov(가속시간, Pr9_가속시간0)
            dmov(감속시간, Pr10_감속시간0)

        # ========================================
        # 버튼
        # ========================================
        #if true:
        #    limit(1, 150, 라인.저속, 라인.저속)
        #    limit(1, 150, 라인.중속, 라인.중속)
        #    limit(1, 150, 라인.고속, 라인.고속)
        #    limit(1, 150, 이동속도, 이동속도)

        # 속도버튼
        if not 구간수동금지:
            if 저속버튼:
                dmov(라인.저속, 이동속도)
            if 중속버튼:
                dmov(라인.중속, 이동속도)
            if 고속버튼:
                dmov(라인.고속, 이동속도)
        #if 이동속도 < 0:
        #    dmov(기본속도비율, 이동속도)
        #if 이동속도 > 최대속도비율:
        #    dmov(최대속도비율, 이동속도)
        if 이동속도 < 라인.중속:
            out(저속램프)
        if 이동속도 > 라인.저속 and 이동속도 < 라인.고속:
            out(중속램프)
        if 이동속도 > 라인.중속:
            out(고속램프)


        # 정지버튼
        if (not 구간수동금지 and 정지버튼) \
                or 구역.비상정지 \
                or 구역.일시정지:
            set(정지요청)

        # 이동버튼
        if not 구역.비상정지 and not 구간수동금지 and not 위치결정지령:
            out(수동조작가능)

        if 수동조작가능:
            if 원점버튼:
                out(원점버튼_T, 10)
                if 원점버튼_T:
                    mov(9001, 명령번호)
            if 원점지정버튼:
                out(원점지정버튼_T, 15)
                if 원점지정버튼_T:
                    dmov(서보위치, 서보원점)
                    out(원점지정램프)
            if 이동버튼:
                mov(100, 명령번호)
            if 상대버튼:
                ff(상대이동선택)

        # ========================================
        # 조그
        # ========================================
		
        if true:
            dmul(최대속도, 라인.저속, 조그저속)
            ddiv(조그저속, 1000, 조그저속)
            dmul(최대속도, 라인.중속, 조그중속)
            ddiv(조그중속, 1000, 조그중속)
            dmul(최대속도, 라인.고속, 조그고속)
            ddiv(조그고속, 1000, 조그고속)
            dmul(최대속도, 라인.운전속도, 운전속도)
            ddiv(운전속도, 1000, 운전속도)

        if 조그속도 != 이동속도:
            dmov(이동속도, 조그속도)
            if 조그속도 > 최대조그속도:
                dmov(최대조그속도, 조그속도)
            # 속도는 최고속도에 대한 %로 설정되므로,
            # 실제속도를 계산한다.
            dmul(최대속도, 조그속도, 계산속도)
            # 천분률이므로 1000으로 나누는 것이 맞지만
            # 인터락 조그속도가 다시 이것의 절반이기 때문에
            # 다시 2로 나누는 것보다, 더하는 것이 계산에 유리하다.
            ddiv(계산속도, 2000, 계산속도)
            dadd(계산속도, 계산속도, 조그실속)
            dmov(조그실속, Cd17_조그속도)
            # 인터락조그속도는 조그로 움직인 이동량을 유추하기 위한 것인데
            # 막 움직이기 시작했을 때는 대부분 조그속도에 미치지 않기 때문에
            # 조그속도의 절반만 반영한다.
            dmov(조그실속, 인터락조그속도)

        if 조그속도 <= 10: # 1%
            out(저속조그허용)
        if 준비됨 and not 구역.비상정지 and not 구간수동금지:
            if 증가조그버튼:
                dadd(현재위치, 인터락조그속도, 비교위치)
                if not 증가이동금지 or 저속조그허용:
                    out(증가조그출력)
                if not 증가조그출력:
                    out(증가조그금지)
            if 감소조그버튼:
                dsub(현재위치, 인터락조그속도, 비교위치)
                if not 감소이동금지 or 저속조그허용:
                    out(감소조그출력)
                if not 감소조그출력:
                    out(감소조그금지)

        # ========================================
        # 동작위치
        #     실질적으로 이 축에 의해 운영되는 위치에 대한 정보로
        #     실제 상황에 따라 다르다.
        #     따라서 여기서는 그냥 이 위치에 등록이 된다는 것만을 규정한다.
        # ========================================
        if 명령번호 == 0 and p() or 정지요청:
            out(위치명령종료) # 명령취소

        위치등록()

        # ========================================
        # 위치결정
        # ========================================

        if 지령번호 == 0 and not 위치결정지령 and not 동작중:
            out(위치결정가능)
        if 위치결정가능 and 명령번호 != 0:
            mov(명령번호, 지령번호)
        # 동작중에 명령번호가 바뀌면 멈추게 한다.
        if ((위치결정지령 and not 위치결정완료) or 동작중) and 명령번호 != 지령번호:
            set(정지요청)
        if 지령번호 != 0 and not 동작중 and not 이상 and not 정지요청:
            out(위치결정요청)
        if 지령번호 == 9001:
            out(원점수행중)
        if 위치결정요청:
            mov(지령번호, 실행번호)
        if 위치결정요청 and not 위치결정지령:
            out(위치결정준비)

        # 미리 설정된 위치로 이동하는 경우
        if 위치결정준비 and 실행번호 < 100:
            sub(실행번호, 1, Z0)
            add(Z0, Z0)
            dmov(위치시작[Z0], 목표위치)
            
            # 속도값을 별도로 가지고 갈 경우 하기 코드가 추가.
            dmov(속도시작[Z0], 목표속도)
            
            #dmov(운전속도, 목표속도)
            #속도값을 [운전속도] % 로만 설정할 경우
            #dmov(명령속도, 목표속도)
            
            
            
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
        if 위치결정준비:
            dmov(목표위치, 비교위치)

        # 운전 데이터를 서보에 설정한다.
        if 위치결정준비 and 실행번호 <= 100:
            # 천분률속도를 실제속도로 바꾼다.
            if 목표속도 <= 0:
                dmov(라인.운전속도, 목표속도)
            dmul(최대속도, 목표속도, 계산속도)
            ddiv(계산속도, 1000, 계산속도)
            dmov(계산속도, 실행속도)
            
            # 위치별 개별속도 설정 - 서보 개별속도 설정 시
            dmov(목표속도, 실행속도)
            
            # 설비좌표를 서보좌표로 바꾼다.
            dsub(목표위치, 설비원점, 실행위치)
            dadd(실행위치, 서보원점, 실행위치)
            sub(실행번호, 1, Z0)
            mul(Z0, 10, Z0)
            fmov(0, Da1_운전패턴[Z0], 10) # 데이터를 지운다.
            mov(H100, Da1_운전패턴[Z0]) # 위치모드
            dmov(실행속도, Da6_지령속도[Z0])
            dmov(실행위치, Da8_위치결정No[Z0])

        # ========================================
        # 인터락
        # ========================================

        if true:
            dsub(비교위치, 현재위치, 이동량)
        if 이동량 < 0:
            dneg(이동량)
        if 이동량 < 100:
            out(미세이동)
        if 비교위치 > 현재위치:
            out(증가이동)
        if 비교위치 < 현재위치:
            out(감소이동)
        if 위치결정지령 and not 원점수행중:
            if (not 미세이동 and ((증가이동 and 증가이동금지) or (감소이동 and 감소이동금지)) or 최대부하이상) \
                    or 비교위치 > 증가한계 or 비교위치 < 감소한계:
                out(명령금지)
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
        if 위치결정지령 and not 위치결정기동완료:
            out(위치결정_T, 15)
            if 위치결정_T:
                rst(위치결정지령)
        if 위치결정준비 and not 위치결정기동완료:
            mov(실행번호, Cd3_위치결정기동No)
            set(위치결정지령)
        if 위치결정지령 and 위치결정확정:
            out(위치결정기동신호)
            if (위치결정중 or 이상) and not 동작중:
                out(위치결정완료)
                if 이상:
                    out(위치결정이상)
            # QD77에서 위치결정기동완료인데 동작중이 아닌 경우가 있다.
            # 동작중 신호가 늦는 것으로 보인다.
            # 그래서 둘 모두가 ON일 때를 위치결정중이라고 하고 이 때를 진짜 위치결정기동완료로 본다.          
            if 위치결정기동완료 and 동작중:
                out(위치결정중)
        # 프로그램의 다른 부분에서 설정하는 금지가 반영될 수 있도록
        # 위치결정요청을 위치결정지령으로 바꾸는 것을 한 스캔 지연시킨다.
        if 위치결정지령:
            out(위치결정확정)
        if 위치결정완료:
            rst(위치결정지령)
            if 명령번호 == 지령번호:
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
        if 전원버튼 and not 구간수동금지 :
            ff(전원명령)
        if p(구역.운전준비요청):
            set(전원명령)
        if p(제어전원확인):
            set(전원명령)
        if 전원명령 and (전원확인 or true):
            out(전원출력)
        if 전원출력 or (전원명령 and 보통깜빡이):
            out(전원램프)

        # 브레이크
        if 강제해제버튼 and not 구간수동금지:
            ff(강제해제)
        if 전원출력:
            rst(강제해제)
        if 강제해제:
            out(강제해제램프)
        if (전원출력 and ServoOn) or (not 전원출력 and 강제해제):
            out(브레이크출력)
        if not 전원출력 and 브레이크출력:
            mov(1, Cd100_서보오프지령)
        else:
            mov(0, Cd100_서보오프지령)

        # ========================================
        # 정지
        # ========================================

        if 정지요청:
            rst(위치결정지령)
            mov(0, 명령번호)
            mov(0, 지령번호)
            if not 동작중:
                out(정지확인_T, 5)
                if 정지확인_T:
                    rst(정지요청)

        # ========================================
        # 램프
        # ========================================

        if 준비됨:
            out(준비됨램프)
        if 동작중:
            out(동작중램프)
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
            
        # ========================================
        # 티칭
        # ========================================
        
        위치티칭()
        
    @logic
    def emit_alarm(self, code):
        if 제어전원확인:
            if not 준비됨:
                raise 서보오프알람 from ('이상', '서보오프')
            if 준비됨:
                if not 원점:
                    raise 원점이상알람 from ('이상', '원점이상')
                if 이상 or 최대부하이상 or (경고 and false):
                    raise 서보이상알람 from ('이상', '서보이상')
        if 부하경고발생:
            raise 부하경고알람 from ('경고', '부하경고')
        if 동작금지발생:
            raise 동작금지알람 from ('경고', '동작금지')
        # 
        if 위치이상발생:
            raise 서보위치알람 from ('이상', '위치이상')
            
        if 증가한계 == 0 and 감소한계 == 0:
            rst(서보위치값이상)
        if 서보위치값이상:
            raise 서보위치값알람 from ('이상', 'DATA이상')
        
#=================================================================
# 위치값 30 (위치값 최대 30)
#=================================================================

class FaServoAxis30(FaServoUnit):
    현재위치 = Variable('DINT', 'id[R0]')
    서보위치 = Variable('DINT', 'id[R2]')

    버튼 = Variable('BOOL', 'id[R4]')
    전원버튼 = Variable('BOOL', 'id[R4.0]')
    원점버튼 = Variable('BOOL', 'id[R4.1]')
    이동버튼 = Variable('BOOL', 'id[R4.2]')
    정지버튼 = Variable('BOOL', 'id[R4.3]')
    증가조그버튼 = Variable('BOOL', 'id[R4.4]')
    감소조그버튼 = Variable('BOOL', 'id[R4.5]')
    상대버튼 = Variable('BOOL', 'id[R4.6]')
    고속버튼 = Variable('BOOL', 'id[R4.7]')
    중속버튼 = Variable('BOOL', 'id[R4.8]')
    저속버튼 = Variable('BOOL', 'id[R4.9]')
    원점지정버튼 = Variable('BOOL', 'id[R4.A]')
    강제해제버튼 = Variable('BOOL', 'id[R4.B]')
    
    # 이전위치 저장을 위한 버튼 추가.
    이전위치버튼 = Variable('BOOL', 'id[R4.C]')

    동작램프 = Variable('BOOL', 'id[R5]')
    전원램프 = Variable('BOOL', 'id[R5.0]')
    원점버튼램프 = Variable('BOOL', 'id[R5.1]')
    이동램프 = Variable('BOOL', 'id[R5.2]')
    정지램프 = Variable('BOOL', 'id[R5.3]')
    증가조그램프 = Variable('BOOL', 'id[R5.4]')
    감소조그램프 = Variable('BOOL', 'id[R5.5]')
    상대램프 = Variable('BOOL', 'id[R5.6]')
    고속램프 = Variable('BOOL', 'id[R5.7]')
    중속램프 = Variable('BOOL', 'id[R5.8]')
    저속램프 = Variable('BOOL', 'id[R5.9]')
    원점지정램프 = Variable('BOOL', 'id[R5.A]')
    강제해제램프 = Variable('BOOL', 'id[R5.B]')
    
    # 이전위치 저장을 위한 추가.
    이전위치램프 = Variable('BOOL', 'id[R5.C]')
    # 이전위치 저장을 위한 추가.
    Dummy = Variable('BOOL', 'id[R6]')

    상태램프 = Variable('BOOL', 'id[R7]')
    준비됨램프 = Variable('BOOL', 'id[R7.0]')
    동작중램프 = Variable('BOOL', 'id[R7.1]')
    이상램프 = Variable('BOOL', 'id[R7.2]')
    원점램프 = Variable('BOOL', 'id[R7.3]')
    RLS램프 = Variable('BOOL', 'id[R7.4]')
    DOG램프 = Variable('BOOL', 'id[R7.5]')
    FLS램프 = Variable('BOOL', 'id[R7.6]')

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

    위치버튼 = Variable('DINT', 'id[R26]')
    위치램프 = Variable('DINT', 'id[R28]')

    회생부하 = Variable('INT', 'id[R30]')
    부하율 = Variable('INT', 'id[R31]')
    최대부하 = Variable('INT', 'id[R32]')
    제한부하 = Variable('INT', 'id[R34]')
    부하경고 = Variable('INT', 'id[R35]')
    #현재속도 = Variable('DINT', 'id[R36]')
    
    #============================================
    # 서보동시동작 FaServoAxis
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
    개별동작 = Variable('BOOL', 'id[R36.F]')
    # 수동조작확면 위치이동 스위치
    동시위치버튼 = Variable('INT', 'id[R38]')
    # 서보티칭화면 위치선택 스위치
    동시표버튼 = Variable('INT', 'id[R39]')
    
    # 내부위치값을 담기 위한 것이다.
    # 이후 60워드는 다른 용도로 사용하면 안된다.
    위치시작 = Variable('DINT', 'id[R40]')
    
    속도시작 = Variable('DINT', 'id[R160]')
    #속도시작 = Variable('DINT', '위치표.속도')

    #============================================
    # 서보동시동작 FaServoAxis
    #============================================

    최대속도비율 = Variable('DINT', 'K1000')
    기본속도비율 = Variable('DINT', 'K1')
    최대조그속도 = Variable('DINT', 'K250')

    PowerOn_T = Variable('TIMER')
    ServoOn_T = Variable('TIMER')
    BrakeOff_T = Variable('TIMER')
    동작금지해제_T = Variable('TIMER')
    정지확인_T = Variable('TIMER')
    원점버튼_T = Variable('TIMER')
    원점지정버튼_T = Variable('TIMER')
    위치결정_T = Variable('TIMER')
    # 이전위치 저장을 위한 추가.
    이전위치_T = Variable('TIMER')
    
    # 동기기동을 위한 추가
    동기기동_T = Variable('TIMER')

    서보오프알람 = Variable('ALARM')
    원점이상알람 = Variable('ALARM')
    서보이상알람 = Variable('ALARM')
    동작금지알람 = Variable('ALARM')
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
    
    # 내부적으로 30개의 위치명령이 가능하므로
    # 이 이후로 30개를 비워야 한다.
    # 같은 이후로 L은 상태와 램프를 위해 60개를
    # D는 상대번호를 위해 30개를
    # R은 내부위치값을 위해 30개(60워드)를 비워야 한다.
    명령시작 = Variable('BOOL', 'id[M40]')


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

    #============================================
    # 서보동시동작 FaServoAxis
    #============================================
    
    준비됨 = Variable('BOOL', 'id[L0]')
    동작중 = Variable('BOOL', 'id[L1]')
    이상 = Variable('BOOL', 'id[L2]')
    원점 = Variable('BOOL', 'id[L3]')
    원점요구 = Variable('BOOL', 'id[L4]')
    
    #동기기동 중 확인
    동기기동중 = Variable('BOOL', 'id[L5]')
    
    경고 = Variable('BOOL', 'id[L9]')
    전원명령 = Variable('BOOL', 'id[L10]')
    증가조그출력 = Variable('BOOL', 'id[L12]')
    감소조그출력 = Variable('BOOL', 'id[L13]')
    증가조그금지 = Variable('BOOL', 'id[L16]')
    감소조그금지 = Variable('BOOL', 'id[L17]')
    상대이동선택 = Variable('BOOL', 'id[L33]')

    현재속도 = Variable('DINT', 'id[D4]')
    최대속도 = Variable('DINT', 'id[D6]')
    외부신호 = Variable('INT', 'id[D12]')
    상태 = Variable('INT', 'id[D13]')
    축상태 = Variable('INT', 'id[D14]')
    서보상태 = Variable('INT', 'id[D15]')
    
    계산속도 = Variable('DINT', 'id[D20]')  # 주의: DINT 곱하기를 하므로 4워드에 영향을 준다.
    조그속도 = Variable('DINT', 'id[D24]')
    조그실속 = Variable('DINT', 'id[D26]')

    명령번호 = Variable('INT', 'id[D30]')
    지령번호 = Variable('INT', 'id[D31]')
    명령속도 = Variable('DINT', 'id[D32]')
    명령위치 = Variable('DINT', 'id[D34]')

    위치근접 = Variable('DINT', 'id[D38]')  # 티칭위치로부터 미세이동량 범위 안에 있는 경우
    
    # 배열위치가 지정되는 경우 상대번호를 지정한다.
    # 이후 30개를 비워야 한다.
    #상대시작 = Variable('DINT', 'id[D40]') # 이전위치 값으로 사용

    조그저속 = Variable('DINT', 'id[R90]')
    조그중속 = Variable('DINT', 'id[R92]')
    조그고속 = Variable('DINT', 'id[R94]')
    운전속도 = Variable('DINT', 'id[R96]')
    최고속도 = Variable('DINT', 'id[R98]')

    실행번호 = Variable('INT', 'id[D80]')
    목표위치 = Variable('DINT', 'id[D82]')
    목표속도 = Variable('DINT', 'id[D84]')
    실행위치 = Variable('DINT', 'id[D86]')
    실행속도 = Variable('DINT', 'id[D88]')

    비교위치 = Variable('DINT', 'id[D90]')
    인터락조그속도 = Variable('DINT', 'id[D92]')
    이동량 = Variable('DINT', 'id[D94]')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
        # 정의된 순서대로 내부 위치번호를 부여한다.
        self.plist = []
        lpno = 0
        for var in self.vars:
            p = getattr(self, var)
            if isinstance(p, FaPositionItem):
                self.plist.append(p)
                p.setup(lpno)
                lpno += 1
                
    def emit_서보입력(self, code):
        pass
        
    def emit_서보출력(self, code):
        pass
        
    def emit_이전위치(self, code):
        pass
        
    def emit_위치등록(self, code):
        for p in self.plist:
            p.emit_위치등록(code)
            
    def emit_위치티칭(self, code):
        for p in self.plist:
            p.emit_위치티칭(code)
            
    @logic()
    def emit_control(self, code):
        # ========================================
        # 서보정보
        # ========================================
        if true:
            dmov(Md20_이송현재값, 서보위치)
            dsub(서보위치, 서보원점, 현재위치)
            dadd(설비원점, 현재위치)
            dmov(Md22_전송속도, 현재속도)
            dmov(Pr8_속도제한값, 최대속도)
            mov(Md23_축에러번호, 이상코드)
            mov(Md24_축경고번호, 경고코드)
            mov(Md30_외부입력신호, 외부신호)
            mov(Md31_스테이터스, 상태)
            mov(Md26_축동작상태, 축상태)
            mov(Md108_서보Status , 서보상태)
            mov(Md109_회생부하율, 회생부하)
            mov(Md110_실효부하율, 부하율)
            mov(Md111_피크부하율, 최대부하)

        서보입력()

        if 전원출력:
            out(PowerOn_T, 2)
            if PowerOn_T:
                out(PowerOn)
        if PowerOn and ServoOn:
            # 서보ON에 맞춰서 브레이크가 풀리므로
            # 반드시 지연을 줘야 한다.
            out(ServoOn_T, 5)
            if ServoOn_T:
                out(ServoOn)
        if 브레이크출력:
            out(BrakeOff_T, 5)
            if BrakeOff_T:
                out(BrakeOff)
        if PowerOn and ReadyOn and ServoOn and BrakeOff:
            out(준비됨)


        # ========================================
        # 알람
        # ========================================

        # 동작금지는 자동으로 풀리기 때문에 아주 짧은 경우 놓칠 수 있다.
        # 서보에 대해서는 일단 발생한 금지는 3초간 유지시켜 상황을 판단할 수 있도록 한다.
        # 알람 자체만 유지되는 것이지 동작에 영향을 주지는 않는다.
        if 증가조그금지 or 감소조그금지 or 명령금지 or 최대부하이상:
            set(동작금지발생)
        else:
            out(동작금지해제_T, 30)
            if 동작금지해제_T:
                rst(동작금지발생)
        if 구역.리셋:
            mov(1, Cd5_축에러리셋)

        # 서보최대부하 제한.
        if true:
            limit(1, 300, 제한부하, 제한부하 )
        if 에러리셋:
                rst(최대부하이상)
        if 준비됨 and 최대부하 > 제한부하:
                set(최대부하이상)
                
        # 서보부하경고
        if true:
            div(제한부하, 10, 부하경고)
            mul(부하경고, 8, 부하경고)
        if 에러리셋:
                rst(부하경고발생)
        if 준비됨 and 최대부하 > 부하경고:
                set(부하경고발생)    
                
        if false:
            out(서보위치값이상)
        # ========================================
        # 가/감속
        # ========================================

        if 가속시간 <= 0:
            dmov(1000, 가속시간)
        if 감속시간 <= 0:
            dmov(1000, 감속시간)
        if true:
            dmov(가속시간, Pr9_가속시간0)
            dmov(감속시간, Pr10_감속시간0)

        # ========================================
        # 버튼
        # ========================================
        if true:
            limit(1, 150, 라인.저속, 라인.저속)
            limit(1, 150, 라인.중속, 라인.중속)
            limit(1, 150, 라인.고속, 라인.고속)
            limit(1, 150, 이동속도, 이동속도)

        # 속도버튼
        if not 구간수동금지:
            if 저속버튼 or 동시저속버튼:
                dmov(라인.저속, 이동속도)
            if 중속버튼 or 동시중속버튼:
                dmov(라인.중속, 이동속도)
            if 고속버튼 or 동시고속버튼:
                dmov(라인.고속, 이동속도)
        #if 이동속도 < 0:
        #    dmov(기본속도비율, 이동속도)
        #if 이동속도 > 최대속도비율:
        #    dmov(최대속도비율, 이동속도)
        if 이동속도 < 라인.중속:
            out(저속램프)
        if 이동속도 > 라인.저속 and 이동속도 < 라인.고속:
            out(중속램프)
        if 이동속도 > 라인.중속:
            out(고속램프)


        # 정지버튼
        if (not 구간수동금지 and 정지버튼) \
                or 구역.비상정지 \
                or 구역.일시정지:
            set(정지요청)

        # 이동버튼
        if not 구역.비상정지 and not 구간수동금지 and not 위치결정지령:
            out(수동조작가능)

        if 수동조작가능:
            if 원점버튼:
                out(원점버튼_T, 10)
                if 원점버튼_T:
                    mov(9001, 명령번호)
            if 원점지정버튼:
                out(원점지정버튼_T, 15)
                if 원점지정버튼_T:
                    dmov(서보위치, 서보원점)
                    out(원점지정램프)
            if 이동버튼:
                mov(100, 명령번호)
            if 상대버튼:
                ff(상대이동선택)

        # ========================================
        # 조그
        # ========================================
		
        if true:
            dmul(최대속도, 라인.저속, 조그저속)
            ddiv(조그저속, 1000, 조그저속)
            dmul(최대속도, 라인.중속, 조그중속)
            ddiv(조그중속, 1000, 조그중속)
            dmul(최대속도, 라인.고속, 조그고속)
            ddiv(조그고속, 1000, 조그고속)
            dmul(최대속도, 라인.운전속도, 운전속도)
            ddiv(운전속도, 1000, 운전속도)

        if 조그속도 != 이동속도:
            dmov(이동속도, 조그속도)
            if 조그속도 > 최대조그속도:
                dmov(최대조그속도, 조그속도)
            # 속도는 최고속도에 대한 %로 설정되므로,
            # 실제속도를 계산한다.
            dmul(최대속도, 조그속도, 계산속도)
            # 천분률이므로 1000으로 나누는 것이 맞지만
            # 인터락 조그속도가 다시 이것의 절반이기 때문에
            # 다시 2로 나누는 것보다, 더하는 것이 계산에 유리하다.
            ddiv(계산속도, 2000, 계산속도)
            dadd(계산속도, 계산속도, 조그실속)
            dmov(조그실속, Cd17_조그속도)
            # 인터락조그속도는 조그로 움직인 이동량을 유추하기 위한 것인데
            # 막 움직이기 시작했을 때는 대부분 조그속도에 미치지 않기 때문에
            # 조그속도의 절반만 반영한다.
            dmov(조그실속, 인터락조그속도)

        if 조그속도 <= 10: # 1%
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
                if not 감소조그출력:
                    out(감소조그금지)

        # ========================================
        # 동작위치
        #     실질적으로 이 축에 의해 운영되는 위치에 대한 정보로
        #     실제 상황에 따라 다르다.
        #     따라서 여기서는 그냥 이 위치에 등록이 된다는 것만을 규정한다.
        # ========================================
        if 명령번호 == 0 and p() or 정지요청:
            out(위치명령종료) # 명령취소

        위치등록()

        # ========================================
        # 위치결정
        # ========================================

        if 지령번호 == 0 and not 위치결정지령 and not 동작중:
            out(위치결정가능)
        if 위치결정가능 and 명령번호 != 0:
            mov(명령번호, 지령번호)
        # 동작중에 명령번호가 바뀌면 멈추게 한다.
        if ((위치결정지령 and not 위치결정완료) or 동작중) and 명령번호 != 지령번호:
            set(정지요청)
        if 지령번호 != 0 and not 동작중 and not 이상 and not 정지요청:
            out(위치결정요청)
        if 지령번호 == 9001:
            out(원점수행중)
        if 위치결정요청:
            mov(지령번호, 실행번호)
        if 위치결정요청 and not 위치결정지령:
            out(위치결정준비)

        # 미리 설정된 위치로 이동하는 경우
        if 위치결정준비 and 실행번호 < 100:
            sub(실행번호, 1, Z0)
            add(Z0, Z0)
            dmov(위치시작[Z0], 목표위치)
            
            # 속도값을 별도로 가지고 갈 경우 하기 코드가 추가.
            dmov(속도시작[Z0], 목표속도)
            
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
        if 위치결정준비:
            dmov(목표위치, 비교위치)

        # 운전 데이터를 서보에 설정한다.
        if 위치결정준비 and 실행번호 <= 100:
            # 천분률속도를 실제속도로 바꾼다.
            if 목표속도 <= 0:
                dmov(라인.운전속도, 목표속도)
            dmul(최대속도, 목표속도, 계산속도)
            ddiv(계산속도, 1000, 계산속도)
            dmov(계산속도, 실행속도)
            
            # 위치별 개별속도 설정 - 서보 개별속도 설정 시
            dmov(목표속도, 실행속도)
            
            # 설비좌표를 서보좌표로 바꾼다.
            dsub(목표위치, 설비원점, 실행위치)
            dadd(실행위치, 서보원점, 실행위치)
            sub(실행번호, 1, Z0)
            mul(Z0, 10, Z0)
            fmov(0, Da1_운전패턴[Z0], 10) # 데이터를 지운다.
            mov(H100, Da1_운전패턴[Z0]) # 위치모드
            dmov(실행속도, Da6_지령속도[Z0])
            dmov(실행위치, Da8_위치결정No[Z0])

        # ========================================
        # 인터락
        # ========================================

        if true:
            dsub(비교위치, 현재위치, 이동량)
        if 이동량 < 0:
            dneg(이동량)
        if 이동량 < 100:
            out(미세이동)
        if 비교위치 > 현재위치:
            out(증가이동)
        if 비교위치 < 현재위치:
            out(감소이동)
        if 위치결정지령 and not 원점수행중:
            if (not 미세이동 and ((증가이동 and 증가이동금지) or (감소이동 and 감소이동금지)) or 최대부하이상) \
            or ((증가한계 != 감소한계) and (비교위치 > 증가한계 or 비교위치 < 감소한계)):
                out(명령금지)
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
        if 위치결정지령 and not 위치결정기동완료:
            out(위치결정_T, 15)
            if 위치결정_T:
                rst(위치결정지령)
        if 위치결정준비 and not 위치결정기동완료:
            mov(실행번호, Cd3_위치결정기동No)
            set(위치결정지령)
        if 위치결정지령 and 위치결정확정:
            out(위치결정기동신호)
            if (위치결정중 or 이상) and not 동작중:
                out(위치결정완료)
                if 이상:
                    out(위치결정이상)
            # QD77에서 위치결정기동완료인데 동작중이 아닌 경우가 있다.
            # 동작중 신호가 늦는 것으로 보인다.
            # 그래서 둘 모두가 ON일 때를 위치결정중이라고 하고 이 때를 진짜 위치결정기동완료로 본다.          
            if 위치결정기동완료 and 동작중:
                out(위치결정중)
        # 프로그램의 다른 부분에서 설정하는 금지가 반영될 수 있도록
        # 위치결정요청을 위치결정지령으로 바꾸는 것을 한 스캔 지연시킨다.
        if 위치결정지령:
            out(위치결정확정)
        if 위치결정완료:
            rst(위치결정지령)
            if 명령번호 == 지령번호:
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
        if 전원버튼 and not 구간수동금지 :
            ff(전원명령)
        if p(구역.운전준비요청):
            set(전원명령)
        if p(제어전원확인):
            set(전원명령)
        if 전원명령 and (전원확인 or true):
            out(전원출력)
        if 전원출력 or (전원명령 and 보통깜빡이):
            out(전원램프)

        # 브레이크
        if 강제해제버튼 and not 구간수동금지:
            ff(강제해제)
        if 전원출력:
            rst(강제해제)
        if 강제해제:
            out(강제해제램프)
        if (전원출력 and ServoOn) or (not 전원출력 and 강제해제):
            out(브레이크출력)
            
        # 서보ON off 지령 - 1 이면 오프
        if not 전원출력 and 브레이크출력:
            mov(1, Cd100_서보오프지령)
        else:
            mov(0, Cd100_서보오프지령)

        # ========================================
        # 정지
        # ========================================

        if 정지요청:
            rst(위치결정지령)
            mov(0, 명령번호)
            mov(0, 지령번호)
            if not 동작중:
                out(정지확인_T, 5)
                if 정지확인_T:
                    rst(정지요청)

        # ========================================
        # 램프
        # ========================================

        if 준비됨:
            out(준비됨램프)
        if 동작중:
            out(동작중램프)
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
            
        # ========================================
        # 티칭
        # ========================================
        
        위치티칭()
        
    @logic
    def emit_alarm(self, code):
        if 제어전원확인:
            if not 준비됨:
                raise 서보오프알람 from ('이상', '서보오프')
            if 준비됨:
                if not 원점:
                    raise 원점이상알람 from ('이상', '원점이상')
                if 이상 or 최대부하이상 or (경고 and false):
                    raise 서보이상알람 from ('이상', '서보이상')
        if 부하경고발생:
            raise 부하경고알람 from ('경고', '부하경고')
        if 동작금지발생:
            raise 동작금지알람 from ('경고', '동작금지')
        # 
        if 위치이상발생:
            raise 서보위치알람 from ('이상', '위치이상')
            
        if 증가한계 == 0 and 감소한계 == 0:
            rst(서보위치값이상)
        if 서보위치값이상:
            raise 서보위치값알람 from ('이상', 'DATA이상')
            
#======================================================================
# QD75D
#======================================================================

class QD75D_Axis(QD75D_FaServoAxis):
    
    # PLC 레디신호 확인
    # Ready = Variable('BOOL', 'io[X0]')


    Pr = Variable('INT')
    Md = Variable('INT')
    Cd = Variable('INT')
    Da = Variable('INT')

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
    
    # QD75D 타입의 경우 하기 내역을 확인 하지 않는다.
    #Md108_서보Status  = Variable('INT', 'Md[G877]')
    
    #Md109_회생부하율 = Variable('INT', 'Md[G878]')
    #Md110_실효부하율 = Variable('INT', 'Md[G879]')
    #Md111_피크부하율 = Variable('INT', 'Md[G880]')

    Cd3_위치결정기동No = Variable('INT', 'Cd[G1500]')
    Cd5_축에러리셋 = Variable('INT', 'Cd[G1502]')
    Cd17_조그속도 = Variable('DINT', 'Cd[G1518]')
    #Cd100_서보오프지령 = Variable('DINT', 'Cd[G1551]')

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

    def __init__(self, *args, module=0, axis=1, **kwargs):
        super().__init__(*args, **kwargs)

        self.axis = axis - 1
        self.io = module * 0x10
        self.io1 = self.io + self.axis
        self.io2 = self.io + self.axis * 2
        self.Pr = self.Pr.copy('U0{:X},G{}'.format(module, self.axis * 150))
        self.Md = self.Md.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cd = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Da = self.Da.copy('U0{:X},G{}'.format(module, self.axis * 6000))

    @logic()
    def emit_서보입력(self, code):
        if 동작중신호:    out(동작중)
        if 에러검출신호:  out(이상)
        if 상태[[3]]:     out(원점요구)  # 원점복귀 요구 플래그
        if 상태[[9]]:     out(경고)  # 축 경고 검출
        if 외부신호[[0]]: out(RLS램프)
        if 외부신호[[1]]: out(FLS램프)
        if 외부신호[[6]]: out(DOG램프)
        
        # Md108_서보Status [G877]
        #if 서보상태[[0]]: out(ReadyOn)
        #if 서보상태[[1]]: out(ServoOn)
        #if ServoOn:out(ReadyOn)
        if 축카드2.Ready:out(ReadyOn)
        if ReadyOn and not 이상:out(ServoOn)
        
        if not 원점요구:  out(원점)
        if 기동완료신호:  out(위치결정기동완료)

    @logic()
    def emit_서보출력(self, code):
        if 증가조그출력:
            out(정전조그신호)
        if 감소조그출력:
            out(역전조그신호)
            
        if 정지요청:
            out(축정지신호)
    @logic()
    def emit_이전위치(self, code):
        if 이전위치버튼:
            out(이전위치_T, 20)
            if 이전위치_T:
                out(이전위치램프)
                
# ========================================
# QD77동기기동 - NG구간(동시기동)
# ========================================
class QD77동기_Axis(FaServoAxis):
    Pr = Variable('INT')
    Md = Variable('INT')
    Cd = Variable('INT')
    Cx = Variable('INT')
    Da = Variable('INT')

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
    Cd5_축에러리셋 = Variable('INT', 'Cd[G4302]')
    Cd17_조그속도 = Variable('DINT', 'Cd[G4318]')
    Cd100_서보오프지령 = Variable('DINT', 'Cd[G4351]')
    
    #Cd.380(36320) - 서보 동기제어 시동/종료 각 비트가 축 1~16번 축 On 이면 동기기동 시작
    Cd380_동기제어 = Variable('INT', 'Cd[G36320]')
    
    Cd180_축정지 = Variable('DINT', 'Cx[G30100]')
    Cd181_정전조그 = Variable('DINT', 'Cx[G30101]')
    Cd182_역전조그 = Variable('DINT', 'Cx[G30102]')

    Da1_운전패턴 = Variable('INT', 'Da[G6000]')
    Da6_지령속도 = Variable('INT', 'Da[G6004]')
    Da8_위치결정No = Variable('INT', 'Da[G6006]')
    Da10_M코드 = Variable('INT', 'Da[G6001]')

    동작중신호 = Variable('BOOL', 'io1[X10]')
    위치결정기동신호 = Variable('BOOL', 'io1[Y10]')

    def __init__(self, *args, module=0, axis=1, **kwargs):
        super().__init__(*args, **kwargs)

        self.axis = axis - 1
        self.io = module * 0x10
        self.io1 = self.io + self.axis
        #self.io2 = self.io + self.axis * 2
        self.Pr = self.Pr.copy('U0{:X},G{}'.format(module, self.axis * 150))
        self.Md = self.Md.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cd = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cx = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 10))
        self.Da = self.Da.copy('U0{:X},G{}'.format(module, self.axis * 1000))

    @logic()
    def emit_서보입력(self, code):
        if 동작중신호:    out(동작중)
        if 상태[[13]]:    out(이상)  # 에러 검출
        if 상태[[3]]:     out(원점요구)  # 원점복귀 요구 플래그
        if 상태[[9]]:     out(경고)  # 축 경고 검출
        if 상태[[14]]:    out(위치결정기동완료)  # 기동완료신호
        #if 상태[[15]]: out()  # 위치결정완료신호
        if 외부신호[[0]]: out(RLS램프)
        if 외부신호[[1]]: out(FLS램프)
        if 외부신호[[6]]: out(DOG램프)
        if 서보상태[[0]]: out(ReadyOn)
        if 서보상태[[1]]: out(ServoOn)
        if not 원점요구:  out(원점)

    @logic()
    def emit_서보출력(self, code):
        if     증가조그출력: mov(1, Cd181_정전조그)
        if not 증가조그출력: mov(0, Cd181_정전조그)
        if     감소조그출력: mov(1, Cd182_역전조그)
        if not 감소조그출력: mov(0, Cd182_역전조그)

        if     정지요청: mov(1, Cd180_축정지)
        if not 정지요청: mov(0, Cd180_축정지)
    @logic()
    def emit_이전위치(self, code):
        if 이전위치버튼:
            out(이전위치_T, 20)
            if 이전위치_T:
                out(이전위치램프)
        
    @logic()
    def emit_control(self, code):
        # ========================================
        # 서보정보 QD77동기
        # ========================================
        if true:
            dmov(Md20_이송현재값, 서보위치)
            dsub(서보위치, 서보원점, 현재위치)
            dadd(설비원점, 현재위치)
            dmov(Md22_전송속도, 현재속도)
            dmov(Pr8_속도제한값, 최대속도)
            mov(Md23_축에러번호, 이상코드)
            mov(Md24_축경고번호, 경고코드)
            mov(Md30_외부입력신호, 외부신호)
            mov(Md31_스테이터스, 상태)
            mov(Md26_축동작상태, 축상태)
            mov(Md108_서보Status , 서보상태)
            mov(Md109_회생부하율, 회생부하)
            mov(Md110_실효부하율, 부하율)
            mov(Md111_피크부하율, 최대부하)
        if 개별동작:fmov(0, 동시동작, 4)
            

        서보입력()

        if 전원출력:
            out(PowerOn_T, 2)
            if PowerOn_T:
                out(PowerOn)
        if PowerOn and ServoOn:
            # 서보ON에 맞춰서 브레이크가 풀리므로
            # 반드시 지연을 줘야 한다.
            out(ServoOn_T, 5)
            if ServoOn_T:
                out(ServoOn)
        if 브레이크출력:
            out(BrakeOff_T, 5)
            if BrakeOff_T:
                out(BrakeOff)
        if PowerOn and ReadyOn and ServoOn and BrakeOff:
            out(준비됨)

        # ========================================
        # 알람
        # ========================================

        # 동작금지는 자동으로 풀리기 때문에 아주 짧은 경우 놓칠 수 있다.
        # 서보에 대해서는 일단 발생한 금지는 3초간 유지시켜 상황을 판단할 수 있도록 한다.
        # 알람 자체만 유지되는 것이지 동작에 영향을 주지는 않는다.
        if 증가조그금지 or 감소조그금지 or 명령금지 or 최대부하이상:
            set(동작금지발생)
        else:
            out(동작금지해제_T, 30)
            if 동작금지해제_T:
                rst(동작금지발생)
        if 구역.리셋:
            mov(1, Cd5_축에러리셋)
            
        #if not 개별운전 and 동작금지발생:
        #    out(동시동작금지발생)
        
        # 서보최대부하 제한.
        if true:
            limit(1, 300, 제한부하, 제한부하 )
        if 에러리셋:
                rst(최대부하이상)
        if 준비됨 and 최대부하 > 제한부하:
                set(최대부하이상)
                
        # 서보부하경고
        if true:
            div(제한부하, 10, 부하경고)
            mul(부하경고, 8, 부하경고)
        if 에러리셋:
                rst(부하경고발생)
        if 준비됨 and 최대부하 > 부하경고:
                set(부하경고발생)    
                
        if false:
            out(서보위치값이상)

        # ========================================
        # 가/감속
        # ========================================

        if 가속시간 <= 0:
            dmov(1000, 가속시간)
        if 감속시간 <= 0:
            dmov(1000, 감속시간)
        if true:
            dmov(가속시간, Pr9_가속시간0)
            dmov(감속시간, Pr10_감속시간0)

        # ========================================
        # 버튼
        # ========================================
        if true:
            limit(1, 150, 라인.저속, 라인.저속)
            limit(1, 150, 라인.중속, 라인.중속)
            limit(1, 150, 라인.고속, 라인.고속)
            limit(1, 150, 이동속도, 이동속도)

        # 속도버튼
        if not 구간수동금지:
            if 저속버튼 or 동시저속버튼:
                dmov(라인.저속, 이동속도)
            if 중속버튼 or 동시중속버튼:
                dmov(라인.중속, 이동속도)
            if 고속버튼 or 동시고속버튼:
                dmov(라인.고속, 이동속도)
        #if 이동속도 < 0:
        #    dmov(기본속도비율, 이동속도)
        #if 이동속도 > 최대속도비율:
        #    dmov(최대속도비율, 이동속도)
        if 이동속도 < 라인.중속:
            out(저속램프)
        if 이동속도 > 라인.저속 and 이동속도 < 라인.고속:
            out(중속램프)
        if 이동속도 > 라인.중속:
            out(고속램프)

        # 정지버튼
        if (not 구간수동금지 and (정지버튼 or 동시정지버튼)) \
                or 구역.비상정지 \
                or 구역.일시정지:
            set(정지요청)

        # 이동버튼
        if not 구역.비상정지 and not 구간수동금지 and not 위치결정지령:
            out(수동조작가능)

        if 수동조작가능:
            if 원점버튼 or 동시원점버튼:
                out(원점버튼_T, 10)
                if 원점버튼_T:
                    mov(9001, 명령번호)
            if 원점지정버튼 or 동시원점지정버튼:
                out(원점지정버튼_T, 15)
                if 원점지정버튼_T:
                    dmov(서보위치, 서보원점)
                    out(원점지정램프)
            if 이동버튼 or 동시이동버튼:
                mov(100, 명령번호)
            if 상대버튼 or 동시상대버튼:
                ff(상대이동선택)

        # ========================================
        # 조그
        # ========================================
		
        if true:
            dmul(최대속도, 라인.저속, 조그저속)
            ddiv(조그저속, 1000, 조그저속)
            dmul(최대속도, 라인.중속, 조그중속)
            ddiv(조그중속, 1000, 조그중속)
            dmul(최대속도, 라인.고속, 조그고속)
            ddiv(조그고속, 1000, 조그고속)
            dmul(최대속도, 라인.운전속도, 운전속도)
            ddiv(운전속도, 1000, 운전속도)

        if 조그속도 != 이동속도:
            dmov(이동속도, 조그속도)
            if 조그속도 > 최대조그속도:
                dmov(최대조그속도, 조그속도)
            # 속도는 최고속도에 대한 %로 설정되므로,
            # 실제속도를 계산한다.
            dmul(최대속도, 조그속도, 계산속도)
            # 천분률이므로 1000으로 나누는 것이 맞지만
            # 인터락 조그속도가 다시 이것의 절반이기 때문에
            # 다시 2로 나누는 것보다, 더하는 것이 계산에 유리하다.
            ddiv(계산속도, 2000, 계산속도)
            dadd(계산속도, 계산속도, 조그실속)
            dmov(조그실속, Cd17_조그속도)
            # 인터락조그속도는 조그로 움직인 이동량을 유추하기 위한 것인데
            # 막 움직이기 시작했을 때는 대부분 조그속도에 미치지 않기 때문에
            # 조그속도의 절반만 반영한다.
            dmov(조그실속, 인터락조그속도)

        if 조그속도 <= 10: # 1%
            out(저속조그허용)
        if 준비됨 and not 구역.비상정지 and not 구간수동금지:
            if ((not 불량적재.NG적재.제품감지 or 티칭모드) and 증가조그버튼) or 동시증가조그버튼:
                dadd(현재위치, 인터락조그속도, 비교위치)
                if not 증가이동금지:# or 저속조그허용:
                    out(증가조그출력)
                if not 증가조그출력:
                    out(증가조그금지)
            if ((not 불량적재.NG적재.제품감지 or 티칭모드) and 감소조그버튼) or 동시감소조그버튼:
                dsub(현재위치, 인터락조그속도, 비교위치)
                if not 감소이동금지:# or 저속조그허용:
                    out(감소조그출력)
                if not 감소조그출력:
                    out(감소조그금지)

        # ========================================
        # 동작위치
        #     실질적으로 이 축에 의해 운영되는 위치에 대한 정보로
        #     실제 상황에 따라 다르다.
        #     따라서 여기서는 그냥 이 위치에 등록이 된다는 것만을 규정한다.
        # ========================================
        if 명령번호 == 0 and p() or 정지요청:
            out(위치명령종료) # 명령취소

        위치등록()

        # ========================================
        # 위치결정
        # ========================================

        if 지령번호 == 0 and not 위치결정지령 and not 동작중:
            out(위치결정가능)
        if 위치결정가능 and 명령번호 != 0:
            mov(명령번호, 지령번호)
        # 동작중에 명령번호가 바뀌면 멈추게 한다.
        if ((위치결정지령 and not 위치결정완료) or 동작중) and 명령번호 != 지령번호:
            set(정지요청)
        if 지령번호 != 0 and not 동작중 and not 이상 and not 정지요청:
            out(위치결정요청)
        if 지령번호 == 9001:
            out(원점수행중)
        if 위치결정요청:
            mov(지령번호, 실행번호)
        if 위치결정요청 and not 위치결정지령:
            out(위치결정준비)

        # 미리 설정된 위치로 이동하는 경우
        if 위치결정준비 and 실행번호 < 100:
            sub(실행번호, 1, Z0)
            add(Z0, Z0)
            dmov(위치시작[Z0], 목표위치)
            
            # 속도값을 별도로 가지고 갈 경우 하기 코드가 추가.
            dmov(속도시작[Z0], 목표속도)
            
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
        if 위치결정준비:
            dmov(목표위치, 비교위치)

        # 운전 데이터를 서보에 설정한다.
        if 위치결정준비 and 실행번호 <= 100:
            # 천분률속도를 실제속도로 바꾼다.
            if 목표속도 <= 0:
                dmov(라인.운전속도, 목표속도)
            dmul(최대속도, 목표속도, 계산속도)
            ddiv(계산속도, 1000, 계산속도)
            dmov(계산속도, 실행속도)
            
            # 위치별 개별속도 설정 - 서보 개별속도 설정 시
            dmov(목표속도, 실행속도)
            
            # 설비좌표를 서보좌표로 바꾼다.
            dsub(목표위치, 설비원점, 실행위치)
            dadd(실행위치, 서보원점, 실행위치)
            sub(실행번호, 1, Z0)
            mul(Z0, 10, Z0)
            fmov(0, Da1_운전패턴[Z0], 10) # 데이터를 지운다.
            mov(H100, Da1_운전패턴[Z0]) # 위치모드
            dmov(실행속도, Da6_지령속도[Z0])
            dmov(실행위치, Da8_위치결정No[Z0])

        # ========================================
        # 인터락
        # ========================================

        if true:
            dsub(비교위치, 현재위치, 이동량)
        if 이동량 < 0:
            dneg(이동량)
        if 이동량 < 100:
            out(미세이동)
        if 비교위치 > 현재위치:
            out(증가이동)
        if 비교위치 < 현재위치:
            out(감소이동)
        if 위치결정지령 and not 원점수행중:
            if (not 미세이동 and ((증가이동 and 증가이동금지) or (감소이동 and 감소이동금지)) or 최대부하이상) \
            or ((증가한계 != 감소한계) and (비교위치 > 증가한계 or 비교위치 < 감소한계)):
                out(명령금지)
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
        if 위치결정지령 and not 위치결정기동완료:
            out(위치결정_T, 15)
            if 위치결정_T:
                rst(위치결정지령)
        if 위치결정준비 and not 위치결정기동완료:
            mov(실행번호, Cd3_위치결정기동No)
            set(위치결정지령)
        if 위치결정지령 and 위치결정확정:
            out(위치결정기동신호)
            if (위치결정중 or 이상) and not 동작중:
                out(위치결정완료)
                if 이상:
                    out(위치결정이상)
            # QD77에서 위치결정기동완료인데 동작중이 아닌 경우가 있다.
            # 동작중 신호가 늦는 것으로 보인다.
            # 그래서 둘 모두가 ON일 때를 위치결정중이라고 하고 이 때를 진짜 위치결정기동완료로 본다.          
            if 위치결정기동완료 and 동작중:
                out(위치결정중)
        # 프로그램의 다른 부분에서 설정하는 금지가 반영될 수 있도록
        # 위치결정요청을 위치결정지령으로 바꾸는 것을 한 스캔 지연시킨다.
        if 위치결정지령:
            out(위치결정확정)
        if 위치결정완료:
            rst(위치결정지령)
            if 명령번호 == 지령번호:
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
        if 전원버튼 and not 구간수동금지 :
            ff(전원명령)
        if p(구역.운전준비요청):
            set(전원명령)
        if p(제어전원확인):
            set(전원명령)
        if 전원명령 and (전원확인 or true):
            out(전원출력)
        if 전원출력 or (전원명령 and 보통깜빡이):
            out(전원램프)

        # 브레이크
        if 강제해제버튼 and not 구간수동금지:
            ff(강제해제)
        if 전원출력:
            rst(강제해제)
        if 강제해제:
            out(강제해제램프)
        if (전원출력 and ServoOn) or (not 전원출력 and 강제해제):
            out(브레이크출력)
            
        # 서보ON off 지령 - 1 이면 오프
        if not 전원출력 and 브레이크출력:
            mov(1, Cd100_서보오프지령)
        else:
            mov(0, Cd100_서보오프지령)

        # ========================================
        # 정지
        # ========================================

        if 정지요청:
            rst(위치결정지령)
            mov(0, 명령번호)
            mov(0, 지령번호)
            if not 동작중:
                out(정지확인_T, 5)
                if 정지확인_T:
                    rst(정지요청)

        # ========================================
        # 램프
        # ========================================

        if 준비됨:
            out(준비됨램프)
        if 동작중:
            out(동작중램프)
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
            
        # ========================================
        # 티칭
        # ========================================
        
        위치티칭()

# =====================================
# QD75MS4 - 동기제어 (파라메터 동기제어)
# =====================================
                
class QD75MS4_Axis(FaServoAxis):
    Pr = Variable('INT')
    Md = Variable('INT')
    Cd = Variable('INT')
    Da = Variable('INT')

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
    Cd5_축에러리셋 = Variable('INT', 'Cd[G1502]')
    Cd17_조그속도 = Variable('DINT', 'Cd[G1518]')
    Cd100_서보오프지령 = Variable('DINT', 'Cd[G1551]')

    #Cd.380(36320) - 서보 동기제어 시동/종료 각 비트가 축 1~16번 축 On 이면 동기기동 시작
    Cd380_동기제어 = Variable('INT', 'Cd[G36320]')
    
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

    def __init__(self, *args, module=0, axis=1, **kwargs):
        super().__init__(*args, **kwargs)

        self.axis = axis - 1
        self.io = module * 0x10
        self.io1 = self.io + self.axis
        self.io2 = self.io + self.axis * 2
        self.Pr = self.Pr.copy('U0{:X},G{}'.format(module, self.axis * 150))
        self.Md = self.Md.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cd = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Da = self.Da.copy('U0{:X},G{}'.format(module, self.axis * 6000))

    @logic()
    def emit_서보입력(self, code):
        if 동작중신호:    out(동작중)
        if 에러검출신호:  out(이상)
        if 상태[[3]]:     out(원점요구)  # 원점복귀 요구 플래그
        if 상태[[9]]:     out(경고)  # 축 경고 검출
        if 외부신호[[0]]: out(RLS램프)
        if 외부신호[[1]]: out(FLS램프)
        if 외부신호[[6]]: out(DOG램프)
        if 서보상태[[0]]: out(ReadyOn)
        if 서보상태[[1]]: out(ServoOn)
        if not 원점요구:  out(원점)
        if 기동완료신호:  out(위치결정기동완료)

    @logic()
    def emit_서보출력(self, code):
        if 증가조그출력:
            out(정전조그신호)
        if 감소조그출력:
            out(역전조그신호)
            
        if 정지요청:
            out(축정지신호)
    @logic()
    def emit_이전위치(self, code):
        if 이전위치버튼:
            out(이전위치_T, 20)
            if 이전위치_T:
                out(이전위치램프)
                
# =====================================
# QD77MS 2/4  - 프로그램 동시기동
# =====================================
class QD77MS4_Axis(FaServoAxis):
    Pr = Variable('INT')
    Md = Variable('INT')
    Cd = Variable('INT')
    Cx = Variable('INT')
    Da = Variable('INT')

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
    Cd5_축에러리셋 = Variable('INT', 'Cd[G4302]')
    Cd17_조그속도 = Variable('DINT', 'Cd[G4318]')
    Cd100_서보오프지령 = Variable('DINT', 'Cd[G4351]')
    
    #Cd.380(36320) - 서보 동기제어 시동/종료 각 비트가 축 1~16번 축 On 이면 동기기동 시작
    Cd380_동기제어 = Variable('INT', 'Cd[G36320]')
    
    Cd180_축정지 = Variable('DINT', 'Cx[G30100]')
    Cd181_정전조그 = Variable('DINT', 'Cx[G30101]')
    Cd182_역전조그 = Variable('DINT', 'Cx[G30102]')

    Da1_운전패턴 = Variable('INT', 'Da[G6000]')
    Da6_지령속도 = Variable('INT', 'Da[G6004]')
    Da8_위치결정No = Variable('INT', 'Da[G6006]')
    Da10_M코드 = Variable('INT', 'Da[G6001]')

    동작중신호 = Variable('BOOL', 'io1[X10]')
    위치결정기동신호 = Variable('BOOL', 'io1[Y10]')

    def __init__(self, *args, module=0, axis=1, **kwargs):
        super().__init__(*args, **kwargs)

        self.axis = axis - 1
        self.io = module * 0x10
        self.io1 = self.io + self.axis
        #self.io2 = self.io + self.axis * 2
        self.Pr = self.Pr.copy('U0{:X},G{}'.format(module, self.axis * 150))
        self.Md = self.Md.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cd = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cx = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 10))
        self.Da = self.Da.copy('U0{:X},G{}'.format(module, self.axis * 1000))

    @logic()
    def emit_서보입력(self, code):
        if 동작중신호:    out(동작중)
        if 상태[[13]]:    out(이상)  # 에러 검출
        if 상태[[3]]:     out(원점요구)  # 원점복귀 요구 플래그
        if 상태[[9]]:     out(경고)  # 축 경고 검출
        if 상태[[14]]:    out(위치결정기동완료)  # 기동완료신호
        #if 상태[[15]]: out()  # 위치결정완료신호
        if 외부신호[[0]]: out(RLS램프)
        if 외부신호[[1]]: out(FLS램프)
        if 외부신호[[6]]: out(DOG램프)
        if 서보상태[[0]]: out(ReadyOn)
        if 서보상태[[1]]: out(ServoOn)
        if not 원점요구:  out(원점)

    @logic()
    def emit_서보출력(self, code):
        if     증가조그출력: mov(1, Cd181_정전조그)
        if not 증가조그출력: mov(0, Cd181_정전조그)
        if     감소조그출력: mov(1, Cd182_역전조그)
        if not 감소조그출력: mov(0, Cd182_역전조그)

        if     정지요청: mov(1, Cd180_축정지)
        if not 정지요청: mov(0, Cd180_축정지)
    @logic()
    def emit_이전위치(self, code):
        if 이전위치버튼:
            out(이전위치_T, 20)
            if 이전위치_T:
                out(이전위치램프)
                
# =====================================
# QD77MS44 - 동기제어
# =====================================
class QD77_X_Axis(FaServoAxis):
    Pr = Variable('INT')
    Md = Variable('INT')
    Cd = Variable('INT')
    Cx = Variable('INT')
    Da = Variable('INT')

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
    Cd5_축에러리셋 = Variable('INT', 'Cd[G4302]')
    Cd17_조그속도 = Variable('DINT', 'Cd[G4318]')
    Cd100_서보오프지령 = Variable('DINT', 'Cd[G4351]')
    
    #Cd.380(36320) - 서보 동기제어 시동/종료 각 비트가 축 1~16번 축 On 이면 동기기동 시작
    Cd380_동기제어 = Variable('INT', 'Cd[G36320]')
    
    Cd180_축정지 = Variable('DINT', 'Cx[G30100]')
    Cd181_정전조그 = Variable('DINT', 'Cx[G30101]')
    Cd182_역전조그 = Variable('DINT', 'Cx[G30102]')

    Da1_운전패턴 = Variable('INT', 'Da[G6000]')
    Da6_지령속도 = Variable('INT', 'Da[G6004]')
    Da8_위치결정No = Variable('INT', 'Da[G6006]')
    Da10_M코드 = Variable('INT', 'Da[G6001]')

    동작중신호 = Variable('BOOL', 'io1[X10]')
    위치결정기동신호 = Variable('BOOL', 'io1[Y10]')

    def __init__(self, *args, module=0, axis=1, **kwargs):
        super().__init__(*args, **kwargs)

        self.axis = axis - 1
        self.io = module * 0x10
        self.io1 = self.io + self.axis
        #self.io2 = self.io + self.axis * 2
        self.Pr = self.Pr.copy('U0{:X},G{}'.format(module, self.axis * 150))
        self.Md = self.Md.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cd = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cx = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 10))
        self.Da = self.Da.copy('U0{:X},G{}'.format(module, self.axis * 1000))

    @logic()
    def emit_서보입력(self, code):
        if 동작중신호:    out(동작중)
        if 상태[[13]]:    out(이상)  # 에러 검출
        if 상태[[3]]:     out(원점요구)  # 원점복귀 요구 플래그
        if 상태[[9]]:     out(경고)  # 축 경고 검출
        if 상태[[14]]:    out(위치결정기동완료)  # 기동완료신호
        #if 상태[[15]]: out()  # 위치결정완료신호
        if 외부신호[[0]]: out(RLS램프)
        if 외부신호[[1]]: out(FLS램프)
        if 외부신호[[6]]: out(DOG램프)
        if 서보상태[[0]]: out(ReadyOn)
        if 서보상태[[1]]: out(ServoOn)
        if not 원점요구:  out(원점)

    @logic()
    def emit_서보출력(self, code):
        if     증가조그출력: mov(1, Cd181_정전조그)
        if not 증가조그출력: mov(0, Cd181_정전조그)
        if     감소조그출력: mov(1, Cd182_역전조그)
        if not 감소조그출력: mov(0, Cd182_역전조그)

        if     정지요청: mov(1, Cd180_축정지)
        if not 정지요청: mov(0, Cd180_축정지)
    @logic()
    def emit_이전위치(self, code):
        if 이전위치버튼:
            out(이전위치_T, 20)
            if 이전위치_T:
                out(이전위치램프)
        
    @logic()
    def emit_control(self, code):
        # ========================================
        # 서보정보 QD75MS
        # ========================================
        if true:
            dmov(Md20_이송현재값, 서보위치)
            dsub(서보위치, 서보원점, 현재위치)
            dadd(설비원점, 현재위치)
            dmov(Md22_전송속도, 현재속도)
            dmov(Pr8_속도제한값, 최대속도)
            mov(Md23_축에러번호, 이상코드)
            mov(Md24_축경고번호, 경고코드)
            mov(Md30_외부입력신호, 외부신호)
            mov(Md31_스테이터스, 상태)
            mov(Md26_축동작상태, 축상태)
            mov(Md108_서보Status , 서보상태)
            mov(Md109_회생부하율, 회생부하)
            mov(Md110_실효부하율, 부하율)
            mov(Md111_피크부하율, 최대부하)
        if 개별동작:fmov(0, 동시동작, 4)
            

        서보입력()

        if 전원출력:
            out(PowerOn_T, 2)
            if PowerOn_T:
                out(PowerOn)
        if PowerOn and ServoOn:
            # 서보ON에 맞춰서 브레이크가 풀리므로
            # 반드시 지연을 줘야 한다.
            out(ServoOn_T, 5)
            if ServoOn_T:
                out(ServoOn)
        if 브레이크출력:
            out(BrakeOff_T, 5)
            if BrakeOff_T:
                out(BrakeOff)
        if PowerOn and ReadyOn and ServoOn and BrakeOff:
            out(준비됨)

        # ========================================
        # 알람
        # ========================================

        # 동작금지는 자동으로 풀리기 때문에 아주 짧은 경우 놓칠 수 있다.
        # 서보에 대해서는 일단 발생한 금지는 3초간 유지시켜 상황을 판단할 수 있도록 한다.
        # 알람 자체만 유지되는 것이지 동작에 영향을 주지는 않는다.
        if 증가조그금지 or 감소조그금지 or 명령금지 or 최대부하이상:
            set(동작금지발생)
        else:
            out(동작금지해제_T, 30)
            if 동작금지해제_T:
                rst(동작금지발생)
        if 구역.리셋:
            mov(1, Cd5_축에러리셋)
            
        #if not 개별운전 and 동작금지발생:
        #    out(동시동작금지발생)

        # 서보최대부하 제한.
        if true:
            limit(1, 300, 제한부하, 제한부하 )
        if 에러리셋:
                rst(최대부하이상)
        if 준비됨 and 최대부하 > 제한부하:
                set(최대부하이상)
                
        # 서보부하경고
        if true:
            div(제한부하, 10, 부하경고)
            mul(부하경고, 8, 부하경고)
        if 에러리셋:
                rst(부하경고발생)
        if 준비됨 and 최대부하 > 부하경고:
                set(부하경고발생)    
                
        if false:
            out(서보위치값이상)
        
        # ========================================
        # 가/감속
        # ========================================

        if 가속시간 <= 0:
            dmov(1000, 가속시간)
        if 감속시간 <= 0:
            dmov(1000, 감속시간)
        if true:
            dmov(가속시간, Pr9_가속시간0)
            dmov(감속시간, Pr10_감속시간0)

        # ========================================
        # 버튼
        # ========================================
        if true:
            limit(1, 150, 라인.저속, 라인.저속)
            limit(1, 150, 라인.중속, 라인.중속)
            limit(1, 150, 라인.고속, 라인.고속)
            limit(1, 150, 이동속도, 이동속도)

        # 속도버튼
        if not 구간수동금지:
            if 저속버튼 or 동시저속버튼:
                dmov(라인.저속, 이동속도)
            if 중속버튼 or 동시중속버튼:
                dmov(라인.중속, 이동속도)
            if 고속버튼 or 동시고속버튼:
                dmov(라인.고속, 이동속도)
        #if 이동속도 < 0:
        #    dmov(기본속도비율, 이동속도)
        #if 이동속도 > 최대속도비율:
        #    dmov(최대속도비율, 이동속도)
        if 이동속도 < 라인.중속:
            out(저속램프)
        if 이동속도 > 라인.저속 and 이동속도 < 라인.고속:
            out(중속램프)
        if 이동속도 > 라인.중속:
            out(고속램프)

        # 정지버튼
        if (not 구간수동금지 and (정지버튼 or 동시정지버튼)) \
                or 구역.비상정지 \
                or 구역.일시정지:
            set(정지요청)

        # 이동버튼
        if not 구역.비상정지 and not 구간수동금지 and not 위치결정지령:
            out(수동조작가능)

        if 수동조작가능:
            if 원점버튼 or 동시원점버튼:
                out(원점버튼_T, 10)
                if 원점버튼_T:
                    mov(9001, 명령번호)
            if 원점지정버튼 or 동시원점지정버튼:
                out(원점지정버튼_T, 15)
                if 원점지정버튼_T:
                    dmov(서보위치, 서보원점)
                    out(원점지정램프)
            if 이동버튼 or 동시이동버튼:
                mov(100, 명령번호)
            if 상대버튼 or 동시상대버튼:
                ff(상대이동선택)

        # ========================================
        # 조그
        # ========================================
		
        if true:
            dmul(최대속도, 라인.저속, 조그저속)
            ddiv(조그저속, 1000, 조그저속)
            dmul(최대속도, 라인.중속, 조그중속)
            ddiv(조그중속, 1000, 조그중속)
            dmul(최대속도, 라인.고속, 조그고속)
            ddiv(조그고속, 1000, 조그고속)
            dmul(최대속도, 라인.운전속도, 운전속도)
            ddiv(운전속도, 1000, 운전속도)

        if 조그속도 != 이동속도:
            dmov(이동속도, 조그속도)
            if 조그속도 > 최대조그속도:
                dmov(최대조그속도, 조그속도)
            # 속도는 최고속도에 대한 %로 설정되므로,
            # 실제속도를 계산한다.
            dmul(최대속도, 조그속도, 계산속도)
            # 천분률이므로 1000으로 나누는 것이 맞지만
            # 인터락 조그속도가 다시 이것의 절반이기 때문에
            # 다시 2로 나누는 것보다, 더하는 것이 계산에 유리하다.
            ddiv(계산속도, 2000, 계산속도)
            dadd(계산속도, 계산속도, 조그실속)
            dmov(조그실속, Cd17_조그속도)
            # 인터락조그속도는 조그로 움직인 이동량을 유추하기 위한 것인데
            # 막 움직이기 시작했을 때는 대부분 조그속도에 미치지 않기 때문에
            # 조그속도의 절반만 반영한다.
            dmov(조그실속, 인터락조그속도)

        if 조그속도 <= 10: # 1%
            out(저속조그허용)
        if 준비됨 and not 구역.비상정지 and not 구간수동금지:
            if 증가조그버튼 or 동시증가조그버튼:
                dadd(현재위치, 인터락조그속도, 비교위치)
                if not 증가이동금지:# or 저속조그허용:
                    out(증가조그출력)
                if not 증가조그출력:
                    out(증가조그금지)
            if 감소조그버튼 or 동시감소조그버튼:
                dsub(현재위치, 인터락조그속도, 비교위치)
                if not 감소이동금지:# or 저속조그허용:
                    out(감소조그출력)
                if not 감소조그출력:
                    out(감소조그금지)

        # ========================================
        # 동작위치
        #     실질적으로 이 축에 의해 운영되는 위치에 대한 정보로
        #     실제 상황에 따라 다르다.
        #     따라서 여기서는 그냥 이 위치에 등록이 된다는 것만을 규정한다.
        # ========================================
        if 명령번호 == 0 and p() or 정지요청:
            out(위치명령종료) # 명령취소

        위치등록()

        # ========================================
        # 위치결정
        # ========================================

        if 지령번호 == 0 and not 위치결정지령 and not 동작중:
            out(위치결정가능)
        if 위치결정가능 and 명령번호 != 0:
            mov(명령번호, 지령번호)
        # 동작중에 명령번호가 바뀌면 멈추게 한다.
        if ((위치결정지령 and not 위치결정완료) or 동작중) and 명령번호 != 지령번호:
            set(정지요청)
        if 지령번호 != 0 and not 동작중 and not 이상 and not 정지요청:
            out(위치결정요청)
        if 지령번호 == 9001:
            out(원점수행중)
        if 위치결정요청:
            mov(지령번호, 실행번호)
        if 위치결정요청 and not 위치결정지령:
            out(위치결정준비)

        # 미리 설정된 위치로 이동하는 경우
        if 위치결정준비 and 실행번호 < 100:
            sub(실행번호, 1, Z0)
            add(Z0, Z0)
            dmov(위치시작[Z0], 목표위치)
            
            # 속도값을 별도로 가지고 갈 경우 하기 코드가 추가.
            dmov(속도시작[Z0], 목표속도)
            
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
        if 위치결정준비:
            dmov(목표위치, 비교위치)

        # 운전 데이터를 서보에 설정한다.
        if 위치결정준비 and 실행번호 <= 100:
            # 천분률속도를 실제속도로 바꾼다.
            if 목표속도 <= 0:
                dmov(라인.운전속도, 목표속도)
            dmul(최대속도, 목표속도, 계산속도)
            ddiv(계산속도, 1000, 계산속도)
            dmov(계산속도, 실행속도)
            
            # 위치별 개별속도 설정 - 서보 개별속도 설정 시
            dmov(목표속도, 실행속도)
            
            # 설비좌표를 서보좌표로 바꾼다.
            dsub(목표위치, 설비원점, 실행위치)
            dadd(실행위치, 서보원점, 실행위치)
            sub(실행번호, 1, Z0)
            mul(Z0, 10, Z0)
            fmov(0, Da1_운전패턴[Z0], 10) # 데이터를 지운다.
            mov(H100, Da1_운전패턴[Z0]) # 위치모드
            dmov(실행속도, Da6_지령속도[Z0])
            dmov(실행위치, Da8_위치결정No[Z0])

        # ========================================
        # 인터락
        # ========================================

        if true:
            dsub(비교위치, 현재위치, 이동량)
        if 이동량 < 0:
            dneg(이동량)
        if 이동량 < 100:
            out(미세이동)
        if 비교위치 > 현재위치:
            out(증가이동)
        if 비교위치 < 현재위치:
            out(감소이동)
        if 위치결정지령 and not 원점수행중:
            if (not 미세이동 and ((증가이동 and 증가이동금지) or (감소이동 and 감소이동금지)) or 최대부하이상) \
            or ((증가한계 != 감소한계) and (비교위치 > 증가한계 or 비교위치 < 감소한계)):
                out(명령금지)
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
        if 위치결정지령 and not 위치결정기동완료:
            out(위치결정_T, 15)
            if 위치결정_T:
                rst(위치결정지령)
        if 위치결정준비 and not 위치결정기동완료:
            mov(실행번호, Cd3_위치결정기동No)
            set(위치결정지령)
        if 위치결정지령 and 위치결정확정:
            out(위치결정기동신호)
            if (위치결정중 or 이상) and not 동작중:
                out(위치결정완료)
                if 이상:
                    out(위치결정이상)
            # QD77에서 위치결정기동완료인데 동작중이 아닌 경우가 있다.
            # 동작중 신호가 늦는 것으로 보인다.
            # 그래서 둘 모두가 ON일 때를 위치결정중이라고 하고 이 때를 진짜 위치결정기동완료로 본다.          
            if 위치결정기동완료 and 동작중:
                out(위치결정중)
        # 프로그램의 다른 부분에서 설정하는 금지가 반영될 수 있도록
        # 위치결정요청을 위치결정지령으로 바꾸는 것을 한 스캔 지연시킨다.
        if 위치결정지령:
            out(위치결정확정)
        if 위치결정완료:
            rst(위치결정지령)
            if 명령번호 == 지령번호:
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
        if 전원버튼 and not 구간수동금지 :
            ff(전원명령)
        if p(구역.운전준비요청):
            set(전원명령)
        if p(제어전원확인):
            set(전원명령)
        if 전원명령 and (전원확인 or true):
            out(전원출력)
        if 전원출력 or (전원명령 and 보통깜빡이):
            out(전원램프)

        # 브레이크
        if 강제해제버튼 and not 구간수동금지:
            ff(강제해제)
        if 전원출력:
            rst(강제해제)
        if 강제해제:
            out(강제해제램프)
        if (전원출력 and ServoOn) or (not 전원출력 and 강제해제):
            out(브레이크출력)
            
        # 서보ON off 지령 - 1 이면 오프
        if not 전원출력 and 브레이크출력:
            mov(1, Cd100_서보오프지령)
        else:
            mov(0, Cd100_서보오프지령)

        # ========================================
        # 정지
        # ========================================

        if 정지요청:
            rst(위치결정지령)
            mov(0, 명령번호)
            mov(0, 지령번호)
            if not 동작중:
                out(정지확인_T, 5)
                if 정지확인_T:
                    rst(정지요청)

        # ========================================
        # 램프
        # ========================================

        if 준비됨:
            out(준비됨램프)
        if 동작중:
            out(동작중램프)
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
            
        # ========================================
        # 티칭
        # ========================================
        
        위치티칭()
        
# ========================================
# QD77MD 2/4 - NG구간(동시기동)
# ========================================
class QD77_NGAxis(FaServoAxis):
    Pr = Variable('INT')
    Md = Variable('INT')
    Cd = Variable('INT')
    Cx = Variable('INT')
    Da = Variable('INT')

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
    Cd5_축에러리셋 = Variable('INT', 'Cd[G4302]')
    Cd17_조그속도 = Variable('DINT', 'Cd[G4318]')
    Cd100_서보오프지령 = Variable('DINT', 'Cd[G4351]')
    
    #Cd.380(36320) - 서보 동기제어 시동/종료 각 비트가 축 1~16번 축 On 이면 동기기동 시작
    Cd380_동기제어 = Variable('INT', 'Cd[G36320]')
    
    Cd180_축정지 = Variable('DINT', 'Cx[G30100]')
    Cd181_정전조그 = Variable('DINT', 'Cx[G30101]')
    Cd182_역전조그 = Variable('DINT', 'Cx[G30102]')

    Da1_운전패턴 = Variable('INT', 'Da[G6000]')
    Da6_지령속도 = Variable('INT', 'Da[G6004]')
    Da8_위치결정No = Variable('INT', 'Da[G6006]')
    Da10_M코드 = Variable('INT', 'Da[G6001]')

    동작중신호 = Variable('BOOL', 'io1[X10]')
    위치결정기동신호 = Variable('BOOL', 'io1[Y10]')

    def __init__(self, *args, module=0, axis=1, **kwargs):
        super().__init__(*args, **kwargs)

        self.axis = axis - 1
        self.io = module * 0x10
        self.io1 = self.io + self.axis
        #self.io2 = self.io + self.axis * 2
        self.Pr = self.Pr.copy('U0{:X},G{}'.format(module, self.axis * 150))
        self.Md = self.Md.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cd = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cx = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 10))
        self.Da = self.Da.copy('U0{:X},G{}'.format(module, self.axis * 1000))

    @logic()
    def emit_서보입력(self, code):
        if 동작중신호:    out(동작중)
        if 상태[[13]]:    out(이상)  # 에러 검출
        if 상태[[3]]:     out(원점요구)  # 원점복귀 요구 플래그
        if 상태[[9]]:     out(경고)  # 축 경고 검출
        if 상태[[14]]:    out(위치결정기동완료)  # 기동완료신호
        #if 상태[[15]]: out()  # 위치결정완료신호
        if 외부신호[[0]]: out(RLS램프)
        if 외부신호[[1]]: out(FLS램프)
        if 외부신호[[6]]: out(DOG램프)
        if 서보상태[[0]]: out(ReadyOn)
        if 서보상태[[1]]: out(ServoOn)
        if not 원점요구:  out(원점)

    @logic()
    def emit_서보출력(self, code):
        if     증가조그출력: mov(1, Cd181_정전조그)
        if not 증가조그출력: mov(0, Cd181_정전조그)
        if     감소조그출력: mov(1, Cd182_역전조그)
        if not 감소조그출력: mov(0, Cd182_역전조그)

        if     정지요청: mov(1, Cd180_축정지)
        if not 정지요청: mov(0, Cd180_축정지)
    @logic()
    def emit_이전위치(self, code):
        if 이전위치버튼:
            out(이전위치_T, 20)
            if 이전위치_T:
                out(이전위치램프)
        
    @logic()
    def emit_control(self, code):
        # ========================================
        # 서보정보 QD75MS
        # ========================================
        if true:
            dmov(Md20_이송현재값, 서보위치)
            dsub(서보위치, 서보원점, 현재위치)
            dadd(설비원점, 현재위치)
            dmov(Md22_전송속도, 현재속도)
            dmov(Pr8_속도제한값, 최대속도)
            mov(Md23_축에러번호, 이상코드)
            mov(Md24_축경고번호, 경고코드)
            mov(Md30_외부입력신호, 외부신호)
            mov(Md31_스테이터스, 상태)
            mov(Md26_축동작상태, 축상태)
            mov(Md108_서보Status , 서보상태)
            mov(Md109_회생부하율, 회생부하)
            mov(Md110_실효부하율, 부하율)
            mov(Md111_피크부하율, 최대부하)
        if 개별동작:fmov(0, 동시동작, 4)
            

        서보입력()

        if 전원출력:
            out(PowerOn_T, 2)
            if PowerOn_T:
                out(PowerOn)
        if PowerOn and ServoOn:
            # 서보ON에 맞춰서 브레이크가 풀리므로
            # 반드시 지연을 줘야 한다.
            out(ServoOn_T, 5)
            if ServoOn_T:
                out(ServoOn)
        if 브레이크출력:
            out(BrakeOff_T, 5)
            if BrakeOff_T:
                out(BrakeOff)
        if PowerOn and ReadyOn and ServoOn and BrakeOff:
            out(준비됨)

        # ========================================
        # 알람
        # ========================================

        # 동작금지는 자동으로 풀리기 때문에 아주 짧은 경우 놓칠 수 있다.
        # 서보에 대해서는 일단 발생한 금지는 3초간 유지시켜 상황을 판단할 수 있도록 한다.
        # 알람 자체만 유지되는 것이지 동작에 영향을 주지는 않는다.
        if 증가조그금지 or 감소조그금지 or 명령금지 or 최대부하이상:
            set(동작금지발생)
        else:
            out(동작금지해제_T, 30)
            if 동작금지해제_T:
                rst(동작금지발생)
        if 구역.리셋:
            mov(1, Cd5_축에러리셋)
            
        #if not 개별운전 and 동작금지발생:
        #    out(동시동작금지발생)
        
        # 서보최대부하 제한.
        if true:
            limit(1, 300, 제한부하, 제한부하 )
        if 에러리셋:
                rst(최대부하이상)
        if 준비됨 and 최대부하 > 제한부하:
                set(최대부하이상)
                
        # 서보부하경고
        if true:
            div(제한부하, 10, 부하경고)
            mul(부하경고, 8, 부하경고)
        if 에러리셋:
                rst(부하경고발생)
        if 준비됨 and 최대부하 > 부하경고:
                set(부하경고발생)    
                
        if false:
            out(서보위치값이상)

        # ========================================
        # 가/감속
        # ========================================

        if 가속시간 <= 0:
            dmov(1000, 가속시간)
        if 감속시간 <= 0:
            dmov(1000, 감속시간)
        if true:
            dmov(가속시간, Pr9_가속시간0)
            dmov(감속시간, Pr10_감속시간0)

        # ========================================
        # 버튼
        # ========================================
        if true:
            limit(1, 150, 라인.저속, 라인.저속)
            limit(1, 150, 라인.중속, 라인.중속)
            limit(1, 150, 라인.고속, 라인.고속)
            limit(1, 150, 이동속도, 이동속도)

        # 속도버튼
        if not 구간수동금지:
            if 저속버튼 or 동시저속버튼:
                dmov(라인.저속, 이동속도)
            if 중속버튼 or 동시중속버튼:
                dmov(라인.중속, 이동속도)
            if 고속버튼 or 동시고속버튼:
                dmov(라인.고속, 이동속도)
        #if 이동속도 < 0:
        #    dmov(기본속도비율, 이동속도)
        #if 이동속도 > 최대속도비율:
        #    dmov(최대속도비율, 이동속도)
        if 이동속도 < 라인.중속:
            out(저속램프)
        if 이동속도 > 라인.저속 and 이동속도 < 라인.고속:
            out(중속램프)
        if 이동속도 > 라인.중속:
            out(고속램프)

        # 정지버튼
        if (not 구간수동금지 and (정지버튼 or 동시정지버튼)) \
                or 구역.비상정지 \
                or 구역.일시정지:
            set(정지요청)

        # 이동버튼
        if not 구역.비상정지 and not 구간수동금지 and not 위치결정지령:
            out(수동조작가능)

        if 수동조작가능:
            if 원점버튼 or 동시원점버튼:
                out(원점버튼_T, 10)
                if 원점버튼_T:
                    mov(9001, 명령번호)
            if 원점지정버튼 or 동시원점지정버튼:
                out(원점지정버튼_T, 15)
                if 원점지정버튼_T:
                    dmov(서보위치, 서보원점)
                    out(원점지정램프)
            if 이동버튼 or 동시이동버튼:
                mov(100, 명령번호)
            if 상대버튼 or 동시상대버튼:
                ff(상대이동선택)

        # ========================================
        # 조그
        # ========================================
		
        if true:
            dmul(최대속도, 라인.저속, 조그저속)
            ddiv(조그저속, 1000, 조그저속)
            dmul(최대속도, 라인.중속, 조그중속)
            ddiv(조그중속, 1000, 조그중속)
            dmul(최대속도, 라인.고속, 조그고속)
            ddiv(조그고속, 1000, 조그고속)
            dmul(최대속도, 라인.운전속도, 운전속도)
            ddiv(운전속도, 1000, 운전속도)

        if 조그속도 != 이동속도:
            dmov(이동속도, 조그속도)
            if 조그속도 > 최대조그속도:
                dmov(최대조그속도, 조그속도)
            # 속도는 최고속도에 대한 %로 설정되므로,
            # 실제속도를 계산한다.
            dmul(최대속도, 조그속도, 계산속도)
            # 천분률이므로 1000으로 나누는 것이 맞지만
            # 인터락 조그속도가 다시 이것의 절반이기 때문에
            # 다시 2로 나누는 것보다, 더하는 것이 계산에 유리하다.
            ddiv(계산속도, 2000, 계산속도)
            dadd(계산속도, 계산속도, 조그실속)
            dmov(조그실속, Cd17_조그속도)
            # 인터락조그속도는 조그로 움직인 이동량을 유추하기 위한 것인데
            # 막 움직이기 시작했을 때는 대부분 조그속도에 미치지 않기 때문에
            # 조그속도의 절반만 반영한다.
            dmov(조그실속, 인터락조그속도)

        if 조그속도 <= 10: # 1%
            out(저속조그허용)
        if 준비됨 and not 구역.비상정지 and not 구간수동금지:
            if ((not 불량적재.NG적재.제품감지 or 티칭모드) and 증가조그버튼) or 동시증가조그버튼:
                dadd(현재위치, 인터락조그속도, 비교위치)
                if not 증가이동금지:# or 저속조그허용:
                    out(증가조그출력)
                if not 증가조그출력:
                    out(증가조그금지)
            if ((not 불량적재.NG적재.제품감지 or 티칭모드) and 감소조그버튼) or 동시감소조그버튼:
                dsub(현재위치, 인터락조그속도, 비교위치)
                if not 감소이동금지:# or 저속조그허용:
                    out(감소조그출력)
                if not 감소조그출력:
                    out(감소조그금지)

        # ========================================
        # 동작위치
        #     실질적으로 이 축에 의해 운영되는 위치에 대한 정보로
        #     실제 상황에 따라 다르다.
        #     따라서 여기서는 그냥 이 위치에 등록이 된다는 것만을 규정한다.
        # ========================================
        if 명령번호 == 0 and p() or 정지요청:
            out(위치명령종료) # 명령취소

        위치등록()

        # ========================================
        # 위치결정
        # ========================================

        if 지령번호 == 0 and not 위치결정지령 and not 동작중:
            out(위치결정가능)
        if 위치결정가능 and 명령번호 != 0:
            mov(명령번호, 지령번호)
        # 동작중에 명령번호가 바뀌면 멈추게 한다.
        if ((위치결정지령 and not 위치결정완료) or 동작중) and 명령번호 != 지령번호:
            set(정지요청)
        if 지령번호 != 0 and not 동작중 and not 이상 and not 정지요청:
            out(위치결정요청)
        if 지령번호 == 9001:
            out(원점수행중)
        if 위치결정요청:
            mov(지령번호, 실행번호)
        if 위치결정요청 and not 위치결정지령:
            out(위치결정준비)

        # 미리 설정된 위치로 이동하는 경우
        if 위치결정준비 and 실행번호 < 100:
            sub(실행번호, 1, Z0)
            add(Z0, Z0)
            dmov(위치시작[Z0], 목표위치)
            
            # 속도값을 별도로 가지고 갈 경우 하기 코드가 추가.
            dmov(속도시작[Z0], 목표속도)
            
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
        if 위치결정준비:
            dmov(목표위치, 비교위치)

        # 운전 데이터를 서보에 설정한다.
        if 위치결정준비 and 실행번호 <= 100:
            # 천분률속도를 실제속도로 바꾼다.
            if 목표속도 <= 0:
                dmov(라인.운전속도, 목표속도)
            dmul(최대속도, 목표속도, 계산속도)
            ddiv(계산속도, 1000, 계산속도)
            dmov(계산속도, 실행속도)
            
            # 위치별 개별속도 설정 - 서보 개별속도 설정 시
            dmov(목표속도, 실행속도)
            
            # 설비좌표를 서보좌표로 바꾼다.
            dsub(목표위치, 설비원점, 실행위치)
            dadd(실행위치, 서보원점, 실행위치)
            sub(실행번호, 1, Z0)
            mul(Z0, 10, Z0)
            fmov(0, Da1_운전패턴[Z0], 10) # 데이터를 지운다.
            mov(H100, Da1_운전패턴[Z0]) # 위치모드
            dmov(실행속도, Da6_지령속도[Z0])
            dmov(실행위치, Da8_위치결정No[Z0])

        # ========================================
        # 인터락
        # ========================================

        if true:
            dsub(비교위치, 현재위치, 이동량)
        if 이동량 < 0:
            dneg(이동량)
        if 이동량 < 100:
            out(미세이동)
        if 비교위치 > 현재위치:
            out(증가이동)
        if 비교위치 < 현재위치:
            out(감소이동)
        if 위치결정지령 and not 원점수행중:
            if (not 미세이동 and ((증가이동 and 증가이동금지) or (감소이동 and 감소이동금지)) or 최대부하이상) \
            or ((증가한계 != 감소한계) and (비교위치 > 증가한계 or 비교위치 < 감소한계)):
                out(명령금지)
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
        if 위치결정지령 and not 위치결정기동완료:
            out(위치결정_T, 15)
            if 위치결정_T:
                rst(위치결정지령)
        if 위치결정준비 and not 위치결정기동완료:
            mov(실행번호, Cd3_위치결정기동No)
            set(위치결정지령)
        if 위치결정지령 and 위치결정확정:
            out(위치결정기동신호)
            if (위치결정중 or 이상) and not 동작중:
                out(위치결정완료)
                if 이상:
                    out(위치결정이상)
            # QD77에서 위치결정기동완료인데 동작중이 아닌 경우가 있다.
            # 동작중 신호가 늦는 것으로 보인다.
            # 그래서 둘 모두가 ON일 때를 위치결정중이라고 하고 이 때를 진짜 위치결정기동완료로 본다.          
            if 위치결정기동완료 and 동작중:
                out(위치결정중)
        # 프로그램의 다른 부분에서 설정하는 금지가 반영될 수 있도록
        # 위치결정요청을 위치결정지령으로 바꾸는 것을 한 스캔 지연시킨다.
        if 위치결정지령:
            out(위치결정확정)
        if 위치결정완료:
            rst(위치결정지령)
            if 명령번호 == 지령번호:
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
        if 전원버튼 and not 구간수동금지 :
            ff(전원명령)
        if p(구역.운전준비요청):
            set(전원명령)
        if p(제어전원확인):
            set(전원명령)
        if 전원명령 and (전원확인 or true):
            out(전원출력)
        if 전원출력 or (전원명령 and 보통깜빡이):
            out(전원램프)

        # 브레이크
        if 강제해제버튼 and not 구간수동금지:
            ff(강제해제)
        if 전원출력:
            rst(강제해제)
        if 강제해제:
            out(강제해제램프)
        if (전원출력 and ServoOn) or (not 전원출력 and 강제해제):
            out(브레이크출력)
            
        # 서보ON off 지령 - 1 이면 오프
        if not 전원출력 and 브레이크출력:
            mov(1, Cd100_서보오프지령)
        else:
            mov(0, Cd100_서보오프지령)

        # ========================================
        # 정지
        # ========================================

        if 정지요청:
            rst(위치결정지령)
            mov(0, 명령번호)
            mov(0, 지령번호)
            if not 동작중:
                out(정지확인_T, 5)
                if 정지확인_T:
                    rst(정지요청)

        # ========================================
        # 램프
        # ========================================

        if 준비됨:
            out(준비됨램프)
        if 동작중:
            out(동작중램프)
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
            
        # ========================================
        # 티칭
        # ========================================
        
        위치티칭()
        
                
                
#======================================================================
# QD75 - 위치 30
#======================================================================

class QD75_30Axis(FaServoAxis30):
    Pr = Variable('INT')
    Md = Variable('INT')
    Cd = Variable('INT')
    Da = Variable('INT')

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
    Cd5_축에러리셋 = Variable('INT', 'Cd[G1502]')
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

    def __init__(self, *args, module=0, axis=1, **kwargs):
        super().__init__(*args, **kwargs)

        self.axis = axis - 1
        self.io = module * 0x10
        self.io1 = self.io + self.axis
        self.io2 = self.io + self.axis * 2
        self.Pr = self.Pr.copy('U0{:X},G{}'.format(module, self.axis * 150))
        self.Md = self.Md.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cd = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Da = self.Da.copy('U0{:X},G{}'.format(module, self.axis * 6000))

    @logic()
    def emit_서보입력(self, code):
        if 동작중신호:    out(동작중)
        if 에러검출신호:  out(이상)
        if 상태[[3]]:     out(원점요구)  # 원점복귀 요구 플래그
        if 상태[[9]]:     out(경고)  # 축 경고 검출
        if 외부신호[[0]]: out(RLS램프)
        if 외부신호[[1]]: out(FLS램프)
        if 외부신호[[6]]: out(DOG램프)
        if 서보상태[[0]]: out(ReadyOn)
        if 서보상태[[1]]: out(ServoOn)
        if not 원점요구:  out(원점)
        if 기동완료신호:  out(위치결정기동완료)

    @logic()
    def emit_서보출력(self, code):
        if 증가조그출력:
            out(정전조그신호)
        if 감소조그출력:
            out(역전조그신호)
            
        if 정지요청:
            out(축정지신호)
    @logic()
    def emit_이전위치(self, code):
        if 이전위치버튼:
            out(이전위치_T, 20)
            if 이전위치_T:
                out(이전위치램프)
    
class QD75_Axis(FaServoAxis1):
    Pr = Variable('INT')
    Md = Variable('INT')
    Cd = Variable('INT')
    Da = Variable('INT')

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
    Cd5_축에러리셋 = Variable('INT', 'Cd[G1502]')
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

    def __init__(self, *args, module=0, axis=1, **kwargs):
        super().__init__(*args, **kwargs)

        self.axis = axis - 1
        self.io = module * 0x10
        self.io1 = self.io + self.axis
        self.io2 = self.io + self.axis * 2
        self.Pr = self.Pr.copy('U0{:X},G{}'.format(module, self.axis * 150))
        self.Md = self.Md.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cd = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Da = self.Da.copy('U0{:X},G{}'.format(module, self.axis * 6000))

    @logic()
    def emit_서보입력(self, code):
        if 동작중신호:    out(동작중)
        if 에러검출신호:  out(이상)
        if 상태[[3]]:     out(원점요구)  # 원점복귀 요구 플래그
        if 상태[[9]]:     out(경고)  # 축 경고 검출
        if 외부신호[[0]]: out(RLS램프)
        if 외부신호[[1]]: out(FLS램프)
        if 외부신호[[6]]: out(DOG램프)
        if 서보상태[[0]]: out(ReadyOn)
        if 서보상태[[1]]: out(ServoOn)
        if not 원점요구:  out(원점)
        if 기동완료신호:  out(위치결정기동완료)

    @logic()
    def emit_서보출력(self, code):
        if 증가조그출력:
            out(정전조그신호)
        if 감소조그출력:
            out(역전조그신호)
            
        if 정지요청:
            out(축정지신호)
    @logic()
    def emit_이전위치(self, code):
        if 이전위치버튼:
            out(이전위치_T, 20)
            if 이전위치_T:
                out(이전위치램프)
    
class QD77_30Axis(FaServoAxis30):
    Pr = Variable('INT')
    Md = Variable('INT')
    Cd = Variable('INT')
    Cx = Variable('INT')
    Da = Variable('INT')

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
    Cd5_축에러리셋 = Variable('INT', 'Cd[G4302]')
    Cd17_조그속도 = Variable('DINT', 'Cd[G4318]')
    Cd100_서보오프지령 = Variable('DINT', 'Cd[G4351]')
    
    Cd180_축정지 = Variable('DINT', 'Cx[G30100]')
    Cd181_정전조그 = Variable('DINT', 'Cx[G30101]')
    Cd182_역전조그 = Variable('DINT', 'Cx[G30102]')

    Da1_운전패턴 = Variable('INT', 'Da[G6000]')
    Da6_지령속도 = Variable('INT', 'Da[G6004]')
    Da8_위치결정No = Variable('INT', 'Da[G6006]')
    Da10_M코드 = Variable('INT', 'Da[G6001]')

    동작중신호 = Variable('BOOL', 'io1[X10]')
    위치결정기동신호 = Variable('BOOL', 'io1[Y10]')

    def __init__(self, *args, module=0, axis=1, **kwargs):
        super().__init__(*args, **kwargs)

        self.axis = axis - 1
        self.io = module * 0x10
        self.io1 = self.io + self.axis
        #self.io2 = self.io + self.axis * 2
        self.Pr = self.Pr.copy('U0{:X},G{}'.format(module, self.axis * 150))
        self.Md = self.Md.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cd = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 100))
        self.Cx = self.Cd.copy('U0{:X},G{}'.format(module, self.axis * 10))
        self.Da = self.Da.copy('U0{:X},G{}'.format(module, self.axis * 1000))

    @logic()
    def emit_서보입력(self, code):
        if 동작중신호:    out(동작중)
        if 상태[[13]]:    out(이상)  # 에러 검출
        if 상태[[3]]:     out(원점요구)  # 원점복귀 요구 플래그
        if 상태[[9]]:     out(경고)  # 축 경고 검출
        if 상태[[14]]:    out(위치결정기동완료)  # 기동완료신호
        #if 상태[[15]]: out()  # 위치결정완료신호
        if 외부신호[[0]]: out(RLS램프)
        if 외부신호[[1]]: out(FLS램프)
        if 외부신호[[6]]: out(DOG램프)
        if 서보상태[[0]]: out(ReadyOn)
        if 서보상태[[1]]: out(ServoOn)
        if not 원점요구:  out(원점)

    @logic()
    def emit_서보출력(self, code):
        if     증가조그출력: mov(1, Cd181_정전조그)
        if not 증가조그출력: mov(0, Cd181_정전조그)
        if     감소조그출력: mov(1, Cd182_역전조그)
        if not 감소조그출력: mov(0, Cd182_역전조그)

        if     정지요청: mov(1, Cd180_축정지)
        if not 정지요청: mov(0, Cd180_축정지)
    @logic()
    def emit_이전위치(self, code):
        if 이전위치버튼:
            out(이전위치_T, 20)
            if 이전위치_T:
                out(이전위치램프)
                
                
                
class FaPositionItem(FaServoUnit):
    명령비트 = Variable('DINT', 'H1')
    위치번호 = Variable('INT', 'K1')
    위치값 = Variable('DINT', '위치표.좌표')
    표버튼 = Variable('DINT', '위치표.버튼')
    표램프 = Variable('DINT', '위치표.램프')
    #표램프1 = Variable('DINT', '터치표.램프')
    내부위치 = Variable('DINT', 'pid[R40]')
    위치명령 = Variable('BOOL', 'pid[M40]')
    위치확인 = Variable('BOOL', 'pid[L40]')
    위치버튼 = Variable('BOOL', 'pid[R26.0]')
    위치램프 = Variable('BOOL', 'pid[R28.0]')
    근접확인 = Variable('BOOL', 'pid[D38.0]')  # 티칭위치로부터 미세이동량 범위 안에 있는 경우
    동시위치버튼 = Variable('BOOL', 'pid[R38.0]')
    동시표버튼 = Variable('BOOL', 'pid[R39.0]')
    #속도값 = 
    
    # 티칭 값 변경 시 이전위치 값을 저장한다. 
    # 기존 상대시작 = Variable('DINT', 'id[D40]') 을 사용.
    이전위치 = Variable('DINT', 'pid[D40]')

    def __init__(self, *args, pno=0, 상대값=None, 기준위치=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.pno = pno
        self.args = args
        self.위치값 = self.위치번호.copy('{}[{}]'.format(self.위치값.get(), pno * 2))
        self.표버튼 = self.위치번호.copy('{}[{}]'.format(self.표버튼.get(), pno))
        self.표램프 = self.위치번호.copy('{}[{}]'.format(self.표램프.get(), pno))
        
        #2015.11.02 추가
        #self.표램프1 = self.위치번호.copy('{}[{}]'.format(self.표램프1.get(), pno))

        if 상대값:
            if isinstance(상대값, Variable):
                self.상대값 = 상대값
            elif isinstance(상대값, str):
                self.상대값 = Variable('DINT', 상대값)
            elif isinstance(상대값, int):
                self.상대값 = Variable('DINT', 'K{}'.format(상대값))
        if 기준위치:
            self.기준위치 = 기준위치
    
    def setup(self, lpno):
        self.lpno = lpno
        self.명령비트 = self.명령비트.copy('H0{:X}'.format(1 << lpno))
        self.위치번호 = self.위치번호.copy('K{}'.format(lpno + 1))
        self.내부위치 = self.내부위치.copy('{}[{}]'.format(self.내부위치.get(), lpno * 2))
        
        # 티칭 값 변경 시 이전위치 값을 저장한다. 
        self.이전위치 = self.이전위치.copy('{}[{}]'.format(self.이전위치.get(), lpno * 2))
        self.동시위치버튼 = self.동시위치버튼.copy('{}[{}]'.format(self.동시위치버튼.get(), lpno))
        
        self.위치명령 = self.위치명령.copy('{}[{}]'.format(self.위치명령.get(), lpno))
        self.위치버튼 = self.위치버튼.copy('{}[{}]'.format(self.위치버튼.get(), lpno))
        self.위치확인 = self.위치확인.copy('{}[{}]'.format(self.위치확인.get(), lpno))
        self.위치램프 = self.위치램프.copy('{}[{}]'.format(self.위치램프.get(), lpno))
        self.근접확인 = self.근접확인.copy('{}[{}]'.format(self.근접확인.get(), lpno))
        if hasattr(self, '상대번호'):
            self.상대번호 = self.상대번호.copy('{}[{}]'.format(self.상대번호.get(), lpno))
        
    @logic()
    def emit_위치등록(self, code):
        위치값설정()

        # 위치값 비교 (위치확인)
        if 원점 and 현재위치 == 내부위치:
            out(위치확인)
        if 위치확인 or (위치명령 and 보통깜빡이):
            out(위치램프)
        if true:
            dsub(내부위치, 현재위치, 이동량)
        if 이동량 < 0:
            dneg(이동량)
        if 이동량 < 100:
            out(근접확인)
        if not 구간수동금지 and (위치버튼 or 동시위치버튼):
            ff(위치명령)
        if p(위치명령):
            dmov(명령비트, 명령시작[K7M0])
        if 위치명령:
            rst(상대이동선택)
            mov(위치번호, 명령번호)
        if f(위치명령) and 명령번호 == 위치번호:
            mov(0, 명령번호)
        if 위치확인 or 위치명령종료:
            rst(위치명령)

    @logic()
    def emit_위치티칭(self, code):
        # 티칭 값이 변경이 돼면 이전 값을 저장
        #if 이전위치버튼:
        #    out(이전위치_T, 30)
        if 이전위치_T:# 위치값 != 이전위치:
            #out(이전위치램프)
            dmov(위치값, 이전위치)
        if 표버튼 or 동시표버튼:
            set(위치표.선택버튼)
            rst(상대이동선택)
            dmov(위치값, 이동위치)
            if 위치표.설정요청:
                dmov(현재위치, 위치값)
        if 위치값 == 현재위치 \
                or (위치값 == 이동위치 and not 상대이동선택 and 보통깜빡이):
            out(표램프)

        if 위치값 > 증가한계 or 위치값 < 감소한계:
            set(서보위치값이상)

class 로컬위치(FaPositionItem):
    def emit_위치값설정(self, code):
        pass
        
    @logic()
    def emit_위치티칭(self, code):
        if 위치버튼:
            set(위치표.선택버튼)
            rst(상대이동선택)
            dmov(내부위치, 이동위치)
            if 위치표.설정요청:
                dmov(현재위치, 내부위치)
        # 원래의 램프 기능이 무시된다.
        if 내부위치 == 현재위치 \
                or (내부위치 == 이동위치 and not 상대이동선택 and 보통깜빡이):
            out(위치램프)

        
class 절대위치(FaPositionItem):
    @logic()
    def emit_위치값설정(self, code):
        if true:
            dmov(위치값, 내부위치)
        
        
class 상대위치(FaPositionItem):
    상대값 = Variable('DINT', 'K0')

    @logic()
    def emit_위치값설정(self, code):
        if true:
            dadd(위치값, 상대값, 내부위치)
        

class 배열위치(FaPositionItem):
    기준위치 = None
    상대번호 = Variable('BOOL', 'pid[D40]')
    
    @logic()
    def emit_위치값설정(self, code):
        if 상대번호 <= 0:
            dmov(기준위치.내부위치, 내부위치)
        else:
            add(상대번호, 상대번호, Z0)
            dadd(기준위치.내부위치, 위치값[Z0], 내부위치)
            

