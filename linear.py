from .core import *


dummyLM = None


class BaseLinearMotor(FaUnit):
    _방향센서형태_ = '방향대로'
    _거꾸로_ = Variable('*BOOL', 'false')
    _양방향_ = Variable('*BOOL', 'false')
    _원점반대_ = Variable('*BOOL', 'false')
    
    명령 = Variable('INT', 'id[D0]')
    상태 = Variable('INT', 'id[D1]')
    상태1 = Variable('INT', 'id[D2]')
    상태2 = Variable('INT', 'id[D3]')

    이동명령 = Variable('BOOL', 'id[D0.0]')
    위치명령 = Variable('BOOL', 'id[D0.1]')
    원점명령 = Variable('BOOL', 'id[D0.2]')
    서보명령 = Variable('BOOL', 'id[D0.3]')
    후진명령 = Variable('BOOL', 'id[D0.4]')
    저속명령 = Variable('BOOL', 'id[D0.5]')
    위치명령2 = Variable('BOOL', 'id[D0.6]') 
    #전방도움 = Variable('BOOL', 'id[D0.6]')
    #후방도움 = Variable('BOOL', 'id[D0.7]')
    후진선택 = Variable('BOOL', 'id[D0.8]')
    저속선택 = Variable('BOOL', 'id[D0.9]')
    에러리셋 = Variable('BOOL', 'id[D0.a]')
    동작가능 = Variable('BOOL', 'id[D0.b]')
    # 단독요구를 D1로 옮기면서 그 자리에 있던 것을 옮겨 놓은 것이다.
    # 만약 디바이스를 직접 사용했다면 고쳐야 한다.
    긴급정지 = Variable('BOOL', 'id[D0.c]')
    전진금지 = Variable('BOOL', 'id[D0.e]')
    후진금지 = Variable('BOOL', 'id[D0.f]')
    #==========================================
    # Liner 상태
    #==========================================
    준비됨   = Variable('BOOL', 'id[D1.0]')
    진입감지 = Variable('BOOL', 'id[D1.1]')
    도착감지 = Variable('BOOL', 'id[D1.2]')
    알람     = Variable('BOOL', 'id[D1.3]')
    동작중   = Variable('BOOL', 'id[D1.4]')
    정위치   = Variable('BOOL', 'id[D1.5]')
    도착확인 = Variable('BOOL', 'id[D1.6]')
    배출확인 = Variable('BOOL', 'id[D1.7]')
    #전출확인 = Variable('BOOL', 'id[D1.8]')
    #후출확인 = Variable('BOOL', 'id[D1.9]')
    진입중   = Variable('BOOL', 'id[D1.a]')
    진입확인 = Variable('BOOL', 'id[D1.b]')
    배출중   = Variable('BOOL', 'id[D1.c]')
    독립확인 = Variable('BOOL', 'id[D1.d]')
    단독요구 = Variable('BOOL', 'id[D1.e]')  # 위치이동시 주변의 간섭이 없어야 할 때
    이동위치 = Variable('BOOL', 'id[D1.f]')  # 리니어 상부 파레트 이동가능 위치

    기동위치 = Variable('BOOL', 'id[D2.0]')
    역기동위치 = Variable('BOOL', 'id[D2.1]')
    이동가능 = Variable('BOOL', 'id[D2.2]')
    진입기동 = Variable('BOOL', 'id[D2.3]')

    #동작가능 = Variable('BOOL', 'id[D3.0]')
    진입감지2 = Variable('BOOL', 'id[D3.1]')
    도착감지2 = Variable('BOOL', 'id[D3.2]')
    알람2     = Variable('BOOL', 'id[D3.3]')
    #두개감지 = Variable('BOOL', 'id[D2.4]')   
    정위치2   = Variable('BOOL', 'id[D3.5]')
    도착확인2 = Variable('BOOL', 'id[D3.6]')
    배출확인2 = Variable('BOOL', 'id[D3.7]')
    도착80 = Variable('BOOL', 'id[D3.8]')
    #배출가능 = Variable('BOOL', 'id[D2.a]')
    단독요구2 = Variable('BOOL', 'id[D3.e]')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.앞 = self.뒤 = dummyLM
    
    def emit_main(self, code):
        with code.target('linear'):
            return super().emit_main(code)

        
class DummyLinearMotor(BaseLinearMotor):
    @logic
    def emit_control(self, code):
        if true:
            out(배출확인)
            out(배출확인2)
        if false:
            out(정위치)
            out(진입감지)
            out(도착감지)
            
dummyLM = DummyLinearMotor(id='500')
   

class VirtualLinearMotor(BaseLinearMotor):
    @logic
    def emit_control(self, code):
        # 두 리니어 사이에 실제는 없지만,
        # 프로그램의 편의를 위해 가상으로 넣는 리니어로
        # 센서는 앞/뒤의 상태를 그대로 반영하고,
        if true:
            # 앞 리니어의 센서상태를 비춘다.
            # 뒤쪽의 리니어가 앞 리니어의 상태를 확인하고 싶다면
            # 뒤에 2가 붙지 않은 센서를 봐야 한다.
            mov(앞.상태, 상태)
            # 뒤 리니어의 센서상태를 비춘다.
            # 앞 리니어가 뒤 리니어의 상태를 확인하고 싶은 경우 
            mov(뒤.상태, 상태2)

        # 도움명령을 앞/뒤로 중계한다.
        #if 전방도움:
        #    out(뒤.전방도움)
        #if 후방도움:
        #    out(앞.후방도움)

            
class LinearMotor(BaseLinearMotor):
    # input

    Alarm = Variable('BOOL', 'x[0]')
    Ready = Variable('BOOL', 'x[1]')
    SensorA = Variable('BOOL', 'x[2]')
    SensorB = Variable('BOOL', 'x[3]')
    InPos = Variable('BOOL', 'x[4]')
    Near = Variable('BOOL', 'x[5]')
    Sen_20= Variable('BOOL', 'x[6]')
    Sen_30= Variable('BOOL', 'x[7]')
    Sen_50= Variable('BOOL', 'x[8]')
    Sen_70= Variable('BOOL', 'x[9]')
    Sen_80= Variable('BOOL', 'x[10]')
    Plt_Two= Variable('BOOL', 'x[11]')
    Busy= Variable('BOOL', 'x[12]')
    MO= Variable('BOOL', 'x[13]') # 가동자 이동가능 위치
    Link= Variable('BOOL', 'x[15]')

    # output
    ServoOn = Variable('BOOL', 'y[0]')
    CtrlMode = Variable('BOOL', 'y[1]')
    GoStop = Variable('BOOL', 'y[2]')
    BackDire = Variable('BOOL', 'y[3]')
    Reset = Variable('BOOL', 'y[4]')
    Speed = Variable('BOOL', 'y[5]')
    Home = Variable('BOOL', 'y[6]')
    #SP = Variable('BOOL', 'y[7]')
	

    정위치_T = Variable('TIMER')
    이동_T = Variable('TIMER')
    서보_T = Variable('TIMER')
    설정_T = Variable('TIMER')

    #직전명령 = Variable('INT', 'id[D3]')
    출력 = Variable('INT', 'id[D4]')

    이동     = Variable('BOOL', 'id[D4.0]')
    이동금지 = Variable('BOOL', 'id[D4.1]')
    서보출력 = Variable('BOOL', 'id[D4.2]')
    이동출력 = Variable('BOOL', 'id[D4.3]')
    #도움아님 = Variable('BOOL', 'id[D4.4]')
    #동작가능 = Variable('BOOL', 'id[D4.5]')
    #도움요청 = Variable('BOOL', 'id[D4.6]')
    #도움요청 = Variable('BOOL', 'id[D4.6]')
    두개감지 = Variable('BOOL', 'id[D4.6]') # 가동자 위 파레트 2개 감지시
    #도움금지 = Variable('BOOL', 'id[D4.7]')
    참견금지 = Variable('BOOL', 'id[D4.7]')
    간섭의심 = Variable('BOOL', 'id[D4.8]')
    #금지예외 = Variable('BOOL', 'id[D4.9]')
    #도움이동 = Variable('BOOL', 'id[D4.A]')
	
    양방향   = Variable('BOOL', 'id[D4.4]') # 위치 % 센서 반대
    원점반대   = Variable('BOOL', 'id[D4.5]') # 도착센서 감지 시 원점방향을 반대로...
    원후미사용 = Variable('BOOL', 'id[D4.A]')
    원후선택 = Variable('BOOL', 'id[D4.B]')
    거꾸로   = Variable('BOOL', 'id[D4.C]')
    전원오프 = Variable('BOOL', 'id[D4.D]')
    #재설정   = Variable('BOOL', 'id[D4.E]')
    위치실행  = Variable('BOOL', 'id[D4.E]') # 홀센서 진입감지 상태에서 도착감지 아닐 시 원점잡지 않고 위치를 실행
    위치가능 = Variable('BOOL', 'id[D4.F]')
    
    버튼 = Variable('INT', 'id[ZR0]')
    램프 = Variable('INT', 'id[ZR1]')
    
    이동버튼 = Variable('BOOL', 'id[ZR0.0]')
    위치버튼 = Variable('BOOL', 'id[ZR0.1]')
    원점버튼 = Variable('BOOL', 'id[ZR0.2]')
    서보버튼 = Variable('BOOL', 'id[ZR0.3]')
    방향버튼 = Variable('BOOL', 'id[ZR0.4]')
    속도버튼 = Variable('BOOL', 'id[ZR0.5]')

    이동램프 = Variable('BOOL', 'id[ZR1.0]')
    위치램프 = Variable('BOOL', 'id[ZR1.1]')
    원점램프 = Variable('BOOL', 'id[ZR1.2]')
    서보램프 = Variable('BOOL', 'id[ZR1.3]')
    방향램프 = Variable('BOOL', 'id[ZR1.4]')
    속도램프 = Variable('BOOL', 'id[ZR1.5]')

    준비램프 = Variable('BOOL', 'id[ZR1.8]')
    진입램프 = Variable('BOOL', 'id[ZR1.9]')
    도착램프 = Variable('BOOL', 'id[ZR1.A]')
    알람램프 = Variable('BOOL', 'id[ZR1.B]')
    동작램프 = Variable('BOOL', 'id[ZR1.C]')
    정위치램프 = Variable('BOOL', 'id[ZR1.D]')
    #연결램프 = Variable('BOOL', 'id[ZR1.F]')
    
    퍼센트램프 = Variable('INT', 'id[ZR2]')
    Sen_20램프 = Variable('BOOL', 'id[ZR2.0]')
    Sen_30램프 = Variable('BOOL', 'id[ZR2.1]')
    Sen_50램프 = Variable('BOOL', 'id[ZR2.2]')
    Sen_70램프 = Variable('BOOL', 'id[ZR2.3]')
    Sen_80램프 = Variable('BOOL', 'id[ZR2.4]')
    Spare1램프 = Variable('BOOL', 'id[ZR2.5]')
    Spare2램프 = Variable('BOOL', 'id[ZR2.6]')
    Spare3램프 = Variable('BOOL', 'id[ZR2.7]')
    #시간초과 = Variable('ALARM')
    리니어알람 = Variable('ALARM')
    #리니어겹칩 = Variable('ALARM')
    동작금지알람 = Variable('WARNING')
    

    ''' 팔레트와 가동자 사이의 몇가지 특성들
        1. 팔레트의 자석 배치와 가동자의 길이 때문에
            두 팔레트가 한 가동자의 센서를 각각 감지시킬 수는 없다.
        2. 정상적 배치의 경우 팔레트는 최대 3개의 센서를 감지시킨다.
        
        이 특성 때문에 전체 리니어의 센서 상태를 다 검사하지 않고,
        앞/뒤의 리니어 센서만으로 팔레트의 상태를 파악할 수 있다.
        
        그러나 최소한의 움직임으로 원점기능이 가능하도록 가동자의 위치를 조정한 경우,
        간격이 좁아져서 한 팔레트가 연속되는 두 가동자의 센서 4개를 다 감지시킬 수 있게 되면,
        이것이 2개의 팔레트가 그렇게 한 것인지, 아니면 하나의 팔레트가 그렇게 한 것인지 파악하기 어렵다.
        이럴 위해서는 최악의 경우 연속되는 전체 리니어의 센서 상태를 검사해야 할 수도 있다.
        지금은 이런 경우까지 판단할 수 있는 기능이 제공되지 않는다.
        따라서 스탭 수준에서 이런 예외 상황에 대한 처리를 따로 해야 한다.
    '''
    
    
    
    @logic
    def emit_control(self, code):
        if _거꾸로_:
            out(거꾸로)
        if _양방향_:
            out(양방향)
    
        # ----------------------------------------------------------
        # 입력
        # ----------------------------------------------------------
        if Ready:
            out(준비됨)
        if not Alarm or not Link:
            #if false:
                out(알람)
        if (not 거꾸로 and SensorA) or (거꾸로 and SensorB):
            out(진입감지)
        if (not 거꾸로 and SensorB) or (거꾸로 and SensorA):
            out(도착감지)
        if MO:
            out(이동위치)
        if 진입감지 and 도착감지:
            out(도착확인)
        if not 진입감지 and not 도착감지:
            out(배출확인)
        # 앞 구역.과 팔레트가 걸쳐있을 수 있으므로
        # 설사 앞구역.에 팔레트가 감지되더라도 무시해야할 경우도 있다.
        # 뒤를 볼 때는 가상 리니어일 수 있으므로 ...2를 봐야 한다.
        if 진입감지 and (not 도착감지 or (not 뒤.진입감지2 and 뒤.도착감지2)):
            out(진입중)
        # 앞/뒤 리니어에 걸치지 않는 경우
        if 도착확인 and not 뒤.도착감지2 and not 앞.진입감지:
            out(진입확인)
        if 도착감지 and (not 진입감지 or (앞.진입감지 and not 앞.도착감지)):
            out(배출중)
            
        # 감지되는 팔레트가 한 장이라는 것을 확인한다.
        # 충돌없이 안전하게 움직이기 위해서는 여기에 추가로
        # 진행 방향에 팔레트가 없거나 정위치라는 것을 확인 받아야 한다.
        if 진입확인 or 진입중 or 배출중:
            out(독립확인)
        #if 배출중 or 앞.배출확인:
        #    out(전출확인)
        #if 뒤.배출확인2 or 진입중:
        #    out(후출확인)
        
        if InPos:
            set(위치가능)
            out(정위치_T, 3)
            if 정위치_T:
                out(정위치)
        if 도착확인 or InPos or Near:
            set(단독요구)
        if not 위치명령:
            rst(단독요구)
        if true:
            mov(상태, 상태2)
			
        # ===================================
        # 2015.04.04 추가
        # ===================================
        #if Link:
        #    out(연결)
        #if Plt_Two and 서보명령 and false:#(이동명령 or 위치명령):
        #    set(두개감지)
        if Busy and 동작가능:
            out(동작중)
        #(not 반대 and Sen_20 and Sen_50) or (반대 and Sen_50 and Sen_70)
        if (Sen_30 and Sen_50) or (Sen_80 and Sen_70):# and not 두개감지: #and 진입감지 
            out(기동위치)
        if 진입감지 and Sen_20 and Sen_30:
            out(진입기동)
        if Sen_80 and Sen_70: #and Sen_50:
            out(역기동위치)
        if 이동위치 or 기동위치 or 역기동위치:
            out(이동가능)
        if Sen_20 or Sen_30: out(Sen_20램프)
        if Sen_30: out(Sen_30램프)
        if Sen_50: out(Sen_50램프)
        if Sen_70: out(Sen_70램프)
        if Sen_80 or Sen_70: out(Sen_80램프)
        # ----------------------------------------------------------
        # 버튼
        # ----------------------------------------------------------
        if not 구간수동금지:
            if 이동버튼:
                ff(이동명령)
            if 위치버튼:
                ff(위치명령)
            #if 원점버튼:
            #    ff(위치명령)
            if 서보버튼:
                ff(서보명령)
            if 방향버튼:
                ff(후진선택)
            if 속도버튼:
                ff(저속선택)

        # ----------------------------------------------------------
        # 명령 인터락
        # ----------------------------------------------------------
        if (도착감지 and (앞.진입감지 and not 앞.도착감지) and 앞.단독요구) \
                or (진입감지 and (뒤.도착감지2 and not 뒤.진입감지2) and 뒤.단독요구2):
            out(간섭의심)
        if p(이동명령) or 정위치:  #p(정위치):
            rst(위치명령)
        if p(위치명령) or (간섭의심 and not 참견금지):
            rst(서보명령)
            rst(이동명령)
        if 구역.비상정지 or (이동명령 and 위치명령) or p(배출확인) or (p(구간자동) and 실행스텝없음) or p(두개감지):
            rst(이동명령)
            rst(위치명령)
        if not 위치명령:
            rst(원점명령)
        
        # ----------------------------------------------------------
        # 제어
        # ----------------------------------------------------------
        if ((not 후진선택 and 전진금지) or (후진선택 and 후진금지)) and 이동명령:
            out(이동금지)
        if 준비됨 and not 알람 and not 두개감지 and not 구역.비상정지:
            out(동작가능)


        # 배출확인인 동안에는 무조건 위치명령이 가능하고,
        # 배출이 아닌 경우에는 동작가능이고, 서보가 켜져 있는 동안만 가능하다.
        if not 준비됨 or 알람 or not 서보명령:
            rst(위치가능)
                
        # 팔레트 감지 상태에 따라 위치명령을 원점으로 변경한다.
        if p(위치명령) and not 위치명령2:
            if not 배출확인 and not 위치가능:
                set(원점명령)
                if 도착확인 and 원점반대:
                    set(후진선택)
                # 원점시 방향은 팔레트의 진행과 무관하다.
                # 그냥 원점 동작의 기준이 되는 센서를 지정하는 것이다.
                # 센서가 하나만 들어오는 경우에는 초기 팔레트 진행방향과 방향설정이 일치하지만
                # 두 센서가 다 들어오는 경우에는 반대가 된다.
                # 예를들어 두 센서가 다 들어오는 경우 후진을 선택하면
                # A를 후진 방향의 센서로 보고, A 센서를 일단 OFF시킬 수 있는 형태로 동작을 한다.
                # 지랄 맞게도 이렇게 되면 설정 방향의 반대인 전진을 하게 된다.
                # 따라서 리니어의 구현과는 별도로
                # 팔레트가 초기에 어느 방향으로 움직이는지를 설정하는 형태로 프로그램을 구성한다.

                # 일단 전진을 기본으로 설정하고,
                # 센서가 하나만 들어오는 경우 도착만 감지되면 후진하도록 한다.
                # 둘 모두 들어오는 경우에는 선택 방향의 반대로 설정한다.
                # 구간별 리니어의 위치를 확인하여 BinearMotor 로 설정... 도착감지 시 방향을 설정한다.
                rst(원후선택)
                if (도착확인 and not 후진선택) or (not 진입감지 and 도착감지):
                    set(원후선택)
                if 원후미사용: rst(원후선택)
        # 이동
        if 이동명령 or 위치명령:
            out(이동)
        if 이동 and 동작가능 and not 이동금지:
            out(이동출력)
            set(서보명령)
            
        # 서보
        if not 동작가능 or (not 이동출력 and 배출확인):
            rst(서보명령)
        if 서보명령:
            out(서보출력)

        if (not 원점명령 and 후진선택) or (원점명령 and 원후선택):
            out(후진명령)
            
        #if 이동출력 and not 구역.리셋:
        #    out(이동_T, 이동제한시간)

        # ----------------------------------------------------------
        # 램프
        # ----------------------------------------------------------
        if 이동출력 or (not 이동출력 and 보통깜빡이):
            if 이동명령: out(이동램프)
            if 위치명령: out(위치램프)
        if 원점명령:
            out(원점램프)
        if 후진선택:  #후진명령:
            out(방향램프)
        if 저속선택:  #저속명령:
            out(속도램프)
        if 서보출력 or (서보명령 and 보통깜빡이) or (전원오프 and 느린깜빡이):
            out(서보램프)

        if 준비됨:
            out(준비램프)
        방향센서_램프()    
        if (알람
                #or (이동_T and 보통깜빡이)
                or (이동 and 이동금지 and 동작금지깜빡이)):
            out(알람램프)
        if 동작중:
            out(동작램프)
        if 정위치:
            out(정위치램프)
        #==================================
        # 2015.04.04 추가
        #==================================
 
        #if 동작가능 and 앞.동작가능:# and 전출확인:
        #    out(배출가능)

        # ----------------------------------------------------------
        # 출력
        # ----------------------------------------------------------
        if (not 거꾸로 and 후진명령) or (거꾸로 and not 후진명령):
            out(BackDire)
        if 저속선택:  #저속명령:
            out(Speed)
        if 위치명령 and not 원점명령 and not 긴급정지:
            out(CtrlMode)
        if 원점명령:  # and not 재설정:
            out(Home)
        if 서보출력:
            out(ServoOn)
        if 이동출력 and not 긴급정지:
            outh(설정_T, 5)  # 이동출력과 GoStep 신호 사이의 지연시간 - 0.1s 
            if 설정_T:
                out(GoStop)
                #out(동작중)
            
        if 구역.리셋 or 에러리셋:
            rst(두개감지)
            if 알람 :
                rst(이동명령)
                rst(위치명령)
                rst(원점명령)
                out(Reset)
        
    def emit_방향센서_램프(self, code):
        if self._방향센서형태_ == '원래대로':
            @inline
            def logic():
                if SensorA:
                    out(진입램프)
                if SensorB:
                    out(도착램프)
            logic()
        else:
            @inline
            def logic():
                if 진입감지:
                    out(진입램프)
                if 도착감지:
                    out(도착램프)
            logic()
            
    @logic
    def emit_alarm(self, code):
        #if 이동_T:
        #    raise 시간초과 from 'timeover'
        #if 제어전원확인 and 알람:
        if 제어전원확인 and not EMO and (알람 or 두개감지):
            raise 리니어알람 from ('이상', '리니어이상')
        if 이동금지 and 이동:
            raise 동작금지알람 from('경고', '동작금지')
        #if 제어전원확인 and 두개감지 :
        #    raise 리니어겹칩 from ('이상', '리니어겹칩')

class RinearMotor(LinearMotor):
    _거꾸로_ = Variable('*BOOL', 'true') # 리니어 진입/도착을 거꾸로
class BinearMotor(LinearMotor):
    _앙방향_ = Variable('*BOOL', 'true') # 리니어 기동위치를 양방향으로 확인
class OinearMotor(LinearMotor):
    _원점반대_ = Variable('*BOOL', 'true') # 리니어 원점 시 도착감지 되면 전진 원점으로 잡는 것을 후진 원점으로 처리..
            