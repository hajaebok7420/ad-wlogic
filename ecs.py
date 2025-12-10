from wlogic import *

class ECSItemUnit(FaUnit):
    def emit_main(self, code):
        target = self.parent.qualname()
        # code = self.codes.new(target + '_ecs_item')
        with code.target(target + '_ecs_item'):
            super().emit_main(code)

#==========================================================
# 라인ECS
#==========================================================
class 라인ECS(ShortnessMixin):
    Sbrt = Variable('POINTER')

    모드보고 = Variable('BOOL', 'id[D0.0]')
    ECS_Online = Variable('BOOL', 'id[D0.1]')
    
    LightAlarm_Req = Variable('BOOL', 'id[D1.2]')
    HeavyAlarm_Req = Variable('BOOL', 'id[D1.3]')
    
    # 핸드 BCR (ECS -> PLC)
    Handy_Ok = Variable('BOOL', 'id[D0.4]') # 핸드 BCR Data 받기완료
    Handy_Result = Variable('INT', 'id[R0]') # 결과는 BCR1 과 동일
    
    # BCR Read Report (PLC -> ECS)
    BCR1_Report = Variable('BOOL', 'id[D0.5]')
    BCR1_ACK = Variable('BOOL', 'id[D0.6]')
    BCR1_Confirm = Variable('BOOL', 'id[D0.7]')
    BCR1_Retry = Variable('BOOL', 'id[D0.8]')
    BCR1_Result = Variable('INT', 'id[R0]') # 결과는 Hand BCR 과 동일
    BCR1_OpNo = Variable('INT', 'id[R1]') # 경로정보
    BCR1_Type = Variable('INT', 'id[R2]') # OBM/OCM 정보
    
    # BCR Pass Report (PLC -> ECS)
    BCR1_Pass = Variable('BOOL', 'id[D0.9]')
    BCR1_Pass_ACK = Variable('BOOL', 'id[D0.A]')
    
    # Work Out Request (ECS -> PLC)
    WorkOut_ACK = Variable('BOOL', 'id[D0.B]')
    WorkOut_Result = Variable('INT', 'id[R3]')
    
    # Pass Request (ECS -> PLC)
    WorkPass_ACK = Variable('BOOL', 'id[D0.C]')
    
    # Pallet Work Out Report (PLC -> ECS)
    PLTWorkOut_Rpt = Variable('BOOL', 'id[D0.D]')
    PLTWorkOut_ACK = Variable('BOOL', 'id[D0.E]')
    PLTWorkOut_Confirm = Variable('BOOL', 'id[D0.F]')
    #PLTWorkOut_Con_ACK = Variable('BOOL', 'id[D1.0]')
    PLTWorkOut_Result = Variable('INT', 'id[R3]')
    
    # Bonding Report (ECS -> PLC) 서브파레트 체결 보고
    Bonding_A_Report = Variable('BOOL', 'id[D1.8]')
    Bonding_D_Report = Variable('BOOL', 'id[D1.8]')
    
    
    ECS_T3 = Variable('BOOL', 'id[D1.8]')
    #RF_D_T3 = Variable('BOOL', 'id[D1.9]')
    #RF_W_T3 = Variable('BOOL', 'id[D1.A]')
    Workout_T3 = Variable('BOOL', 'id[D1.B]')
    ModeChange_T3 = Variable('BOOL', 'id[D1.C]')
    BCRPass_T3 = Variable('BOOL', 'id[D1.D]')
    Control_T3 = Variable('BOOL', 'id[D1.E]')
    
    T3_Timeover = Variable('BOOL', 'id[D1.F]')
    T3_Timming = Variable('INT', 'id[D2]')
    #T3_T = Variable('BOOL', 'T1106') -> 개별구간으로 이동
    
    
    ## RFID 읽기 (BCR Read Report)
    #RF_R_Report = Variable('BOOL', 'id[D0.5]') 
    #RF_R_ACK = Variable('BOOL', 'id[D0.6]') 
    #RF_R_Confirm = Variable('BOOL', 'id[D0.7]')
    #RF_R_Retry = Variable('BOOL', 'id[D0.8]')
    #RF_R_Pass = Variable('BOOL', 'id[D0.9]')
    #RF_R_Pass_ACK = Variable('BOOL', 'id[D0.A]')
    #RF_R_Result = Variable('INT', 'id[R1]')
    #
    ## RFID 쓰기 (BCR Read Report)
    #RF_W_Report = Variable('BOOL', 'id[D0.2]') 
    #RF_W_ACK = Variable('BOOL', 'id[D0.3]') 
    #RF_W_Confirm = Variable('BOOL', 'id[D0.4]')
    #RF_W_Retry = Variable('BOOL', 'id[D0.5]')
    #RF_W_Pass = Variable('BOOL', 'id[D0.6]')
    #RF_W_Pass_ACK = Variable('BOOL', 'id[D0.7]')
    #RF_W_Result = Variable('INT', 'id[R1]')
    #
    ## RFID 삭제 (BCR Read Report)
    #RF_D_Report = Variable('BOOL', 'id[D0.2]') 
    #RF_D_ACK = Variable('BOOL', 'id[D0.3]') 
    #RF_D_Confirm = Variable('BOOL', 'id[D0.4]')
    #RF_D_Retry = Variable('BOOL', 'id[D0.5]')
    #RF_D_Pass = Variable('BOOL', 'id[D0.6]')
    #RF_D_Pass_ACK = Variable('BOOL', 'id[D0.7]')
    #RF_D_Result = Variable('INT', 'id[R1]')
    
    
    #BCR2_Report = Variable('BOOL', 'id[D3.0]')
    #BCR2_ACK = Variable('BOOL', 'id[D3.1]')
    #BCR2_Confirm = Variable('BOOL', 'id[D3.2]')
    #BCR2_Retry = Variable('BOOL', 'id[D3.3]')
    #BCR2_Result = Variable('INT', 'id[R4]')
    #BCR2_OpNo = Variable('INT', 'id[D4]')
    #
    #BCR2_Pass = Variable('BOOL', 'id[D3.4]')
    #BCR2_Pass_ACK = Variable('BOOL', 'id[D3.5]')
    #
    #BCR3_Report = Variable('BOOL', 'id[D3.6]')
    #BCR3_ACK = Variable('BOOL', 'id[D3.7]')
    #BCR3_Confirm = Variable('BOOL', 'id[D3.8]')
    #BCR3_Retry = Variable('BOOL', 'id[D3.9]')
    #BCR3_Result = Variable('INT', 'id[R5]')
    #BCR3_OpNo = Variable('INT', 'id[D5]')
    #
    #BCR3_Pass = Variable('BOOL', 'id[D3.A]')
    #BCR3_Pass_ACK = Variable('BOOL', 'id[D3.B]')
    
    #BCR4_Report = Variable('BOOL', 'id[D3.C]')
    #BCR4_ACK = Variable('BOOL', 'id[D3.D]')
    #BCR4_Confirm = Variable('BOOL', 'id[D3.E]')
    #BCR4_Retry = Variable('BOOL', 'id[D3.F]')
    #BCR4_Result = Variable('INT', 'id[R6]')
    #BCR4_OpNo = Variable('INT', 'id[D6]')
    #
    #BCR4_Pass = Variable('BOOL', 'id[D4.0]')
    #BCR4_Pass_ACK = Variable('BOOL', 'id[D4.1]')
    #
    
    # Link Test
    class LinkTest(ECSItemUnit):
        Request = Variable('BOOL', 'ecsB[B02]')
        Req_ACK = Variable('BOOL', 'eqpB[B02]')
        @logic
        def emit_control(self, code):
            if Request:
                out(Req_ACK)
                
    # Time Set Tequest (ECS -> PLC)
    # ECS - PLC - Touch 시간동기화..
    class TimeSet(ECSItemUnit):
        Request = Variable('BOOL', 'ecsB[B01]')
        Req_ACK = Variable('BOOL', 'eqpB[B01]')
        TimeData = Variable('BOOL', 'ecsW[W00]')
        Year = Variable('BOOL', 'TimeData[0]')
        Month = Variable('BOOL', 'TimeData[1]')
        Day = Variable('BOOL', 'TimeData[2]')
        Hour = Variable('BOOL', 'TimeData[3]')
        Minute = Variable('BOOL', 'TimeData[4]')
        Second = Variable('BOOL', 'TimeData[5]')
        
        # 터치 시간설정
        Touch_Year = Variable('INT', 'D110') # 터치 시간설정
        Touch_Month = Variable('INT', 'D111') # 터치 시간설정
        Touch_Day = Variable('INT', 'D112') # 터치 시간설정
        Touch_Hour = Variable('INT', 'D114') # 터치 시간설정
        Touch_Minute = Variable('INT', 'D113') # 터치 시간설정
        Touch_Convert = Variable('BOOL', 'M100') # 터치 시간설정 변경
        
        @logic
        def emit_control(self, code):
            if Request:
                datewrp(TimeData)
                out(Req_ACK)
                
            ';*터치에 시간설정을 위해 데이터 변환'    
            if Request:
                bcd(Year, 'k4M100')
                mov('k2M100', Touch_Year)
                bcd(Month, Touch_Month)
                bcd(Day, Touch_Day)
                bcd(Hour, Touch_Hour)
                bcd(Minute, Touch_Minute)
                btow(Touch_Minute, Touch_Minute, 2)
                rst(Touch_Hour)
            ';*변환된 시간 데이터 터치에 쓰기'    
            if Request:
                bmov(Touch_Year, Main1_T_Time, 4)
                bmov(Touch_Year, Main2_T_Time, 4)
                bmov(Touch_Year, Hand1_T_Time, 4)
                bmov(Touch_Year, Hand2_T_Time, 4)
                set(Main1_T_TimeSet)
                set(Main2_T_TimeSet)
                set(Hand1_T_TimeSet)
                set(Hand2_T_TimeSet)
            ';*터치 시간설정이 완료되면 시간설정 리셋'
            if not(not Main1_T_TimeSet and not Main2_T_TimeSet and not Hand1_T_TimeSet and not Hand2_T_TimeSet) and not Request:
                out(Touch시간동기, 5)
            if Touch시간동기:
                rst(Main1_T_TimeSet)
                rst(Main2_T_TimeSet)
                rst(Hand1_T_TimeSet)
                rst(Hand2_T_TimeSet)
                
    class TimeSet1(ECSItemUnit):
        Request = Variable('BOOL', 'ecsB[B01]')
        Req_ACK = Variable('BOOL', 'eqpB[B01]')
        @logic
        def emit_control(self, code):
            if Request:
                #datewrp(TimeData)
                out(Req_ACK)
                
    # No WorkOut - 무작업 보고 (PLC -> ECS)
    class NoWork(ECSItemUnit):
        Set = Variable('BOOL', 'ecsB[B05]')
        Set_ACK = Variable('BOOL', 'eqpB[B05]')
        Reset = Variable('BOOL', 'ecsB[B06]')
        Reset_ACK = Variable('BOOL', 'eqpB[B06]')
        @logic
        def emit_control(self, code):
            if Set:
                out(Set_ACK)
            if Reset:
                out(Reset_ACK)
                
    # Light Alarm (PLC -> ECS)
    class LightAlarm(ECSItemUnit):
        Set = Variable('BOOL', 'eqpB[B50]')
        Reset = Variable('BOOL', 'eqpB[B60]')
        SetCode = Variable('INT', 'eqpW[W100]')
        ResetCode = Variable('INT', 'eqpW[W110]')
        Set_ACK = Variable('BOOL', 'ecsB[B50]')
        Reset_ACK = Variable('BOOL', 'ecsB[B60]')
        
        @logic
        def emit_control(self, code):
            #if p(구간알람분류[0]) and false:
            #if Alarm.Append.Queue != 0 and not LightAlarm_Req:
            if Alarm.Append.Queue == 1 and not LightAlarm_Req:
                set(Set)
                set(LightAlarm_Req)
                #mov(Alarm.Append.Queue[1], SetCode)
                #mov(Alarm.Append.Queue[1], ResetCode)
                mov(Alarm.Append.AlarmCode, SetCode)
                mov(Alarm.Append.AlarmCode, ResetCode)
            if Set_ACK:
                rst(Set)
            if Alarm.Append.Queue == 0 and ResetCode != 0 and LightAlarm_Req:
                set(Reset)
            if Reset_ACK:
                rst(Reset)
                rst(LightAlarm_Req)
                
    # Light Alarm (PLC -> ECS)
    class LightAlarm1(LightAlarm):
        @logic
        def emit_control(self, code):
            if false:
                set(Set)
                set(Reset)
                mov,0,SetCode
                mov,0,ResetCode
            if Set_ACK:
                rst(Set)
            if Reset_ACK:
                rst(Reset)
                
    # Heavy Alarm (PLC -> ECS)
    class HeavyAlarm(ECSItemUnit):
        Set = Variable('BOOL', 'eqpB[B70]')
        Reset = Variable('BOOL', 'eqpB[B80]')
        SetCode = Variable('INT', 'eqpW[W120]')
        ResetCode = Variable('INT', 'eqpW[W130]')
        Set_ACK = Variable('BOOL', 'ecsB[B70]')
        Reset_ACK = Variable('BOOL', 'ecsB[B80]')
        @logic
        def emit_control(self, code):
            if Alarm.Append.HeavyQueue == 1 and not HeavyAlarm_Req:
                set(Set)
                set(HeavyAlarm_Req)
                mov(Alarm.Append.HeavyAlarmCode, SetCode)
                mov(Alarm.Append.HeavyAlarmCode, ResetCode)
            if Set_ACK:
                rst(Set)
            if Alarm.Append.HeavyQueue == 0 and ResetCode != 0 and HeavyAlarm_Req:
                set(Reset)
            if Reset_ACK:
                rst(Reset)
                rst(HeavyAlarm_Req)
                
    # Heavy Alarm (PLC -> ECS)
    class HeavyAlarm1(HeavyAlarm):
        @logic
        def emit_control(self, code):
            if false:
                set(Set)
                set(Reset)
                mov,0,SetCode
                mov,0,ResetCode
            if Set_ACK:
                rst(Set)
            if Reset_ACK:
                rst(Reset)
        
    # BCR1 or RFID Read Report & Read Confirm (PLC -> ECS)
    class BcrReport1(ECSItemUnit):
        Report = Variable('BOOL', 'eqpB[B10]') 
        Rep_ACK = Variable('BOOL', 'ecsB[B10]')
        Confirm = Variable('BOOL', 'ecsB[B11]')
        Cfm_ACK = Variable('BOOL', 'eqpB[B11]')
        
        RetryReq = Variable('BOOL', 'ecsB[B30]')
        RetryACK = Variable('BOOL', 'eqpB[B30]')
        
        PID = Variable('BOOL', 'eqpW[W10]')
        PLT = Variable('BOOL', 'eqpW[W1B]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W18]')
        Model_Type = Variable('BOOL', 'ecsW[W19]')
        Oper_No = Variable('BOOL', 'ecsW[W1A]')
        Model = Variable('BOOL', 'ecsW[W1C0]')
        
        # ECS 보고
        @logic
        def emit_control(self, code):
            if BCR1_Report: 
                bmov(경로정보[2], PLT, 4)
                bmov(경로정보[6], PID, 8)
                out(Report)
            if Rep_ACK:
                rst(BCR1_Report)
                out(BCR1_ACK)
            #if Report and not Rep_ACK: out(ECS_T3)
            if Report and not Rep_ACK: out(T3_Timming[[8]])
            if Confirm:
                out(Cfm_ACK)
                if p():
                    set(BCR1_Confirm)
                    mov(Cfm_DATA, BCR1_Result)
                    mov(Oper_No, BCR1_OpNo)
                    mov(Model_Type, BCR1_Type)
                    # ECS 모델 정보는 별도의 영역을 지정하여 받는다.
                    bmov(Model, ECS_Model, 10)
                    
            # 물리적으로 따로 할 일이 없으므로
            # Read Report만 다시 보낸다.
            if RetryReq:
                out(BCR1_Retry)
                out(RetryACK)
                
    class BcrReport2(BcrReport1):
        Report = Variable('BOOL', 'eqpB[B12]') 
        Rep_ACK = Variable('BOOL', 'ecsB[B12]')
        Confirm = Variable('BOOL', 'ecsB[B13]')
        Cfm_ACK = Variable('BOOL', 'eqpB[B13]')
        
        RetryReq = Variable('BOOL', 'ecsB[B31]')
        RetryACK = Variable('BOOL', 'eqpB[B31]')
        
        PID = Variable('BOOL', 'eqpW[W20]')
        PLT = Variable('BOOL', 'eqpW[W2B]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W28]')
        Model_Type = Variable('BOOL', 'ecsW[W29]')
        Oper_No = Variable('BOOL', 'ecsW[W2A]')
        Model = Variable('BOOL', 'ecsW[W1d0]')
        
    class BcrReport3(BcrReport1):
        Report = Variable('BOOL', 'eqpB[B14]') 
        Rep_ACK = Variable('BOOL', 'ecsB[B14]')
        Confirm = Variable('BOOL', 'ecsB[B15]')
        Cfm_ACK = Variable('BOOL', 'eqpB[B15]')
        
        RetryReq = Variable('BOOL', 'ecsB[B32]')
        RetryACK = Variable('BOOL', 'eqpB[B32]')
        
        PID = Variable('BOOL', 'eqpW[W30]')
        PLT = Variable('BOOL', 'eqpW[W3B]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W38]')
        Model_Type = Variable('BOOL', 'ecsW[W39]')
        Oper_No = Variable('BOOL', 'ecsW[W3A]')
        Model = Variable('BOOL', 'ecsW[W1e0]')
        
    class BcrReport4(BcrReport1):
        Report = Variable('BOOL', 'eqpB[B16]') 
        Rep_ACK = Variable('BOOL', 'ecsB[B16]')
        Confirm = Variable('BOOL', 'ecsB[B17]')
        Cfm_ACK = Variable('BOOL', 'eqpB[B17]')
        
        RetryReq = Variable('BOOL', 'ecsB[B33]')
        RetryACK = Variable('BOOL', 'eqpB[B33]')
        
        PID = Variable('BOOL', 'eqpW[W40]')
        PLT = Variable('BOOL', 'eqpW[W4B]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W48]')
        Model_Type = Variable('BOOL', 'ecsW[W49]')
        Oper_No = Variable('BOOL', 'ecsW[W4A]')
        Model = Variable('BOOL', 'ecsW[W1f0]')
        
    class BcrReport5(BcrReport1):
        Report = Variable('BOOL', 'eqpB[B18]') 
        Rep_ACK = Variable('BOOL', 'ecsB[B18]')
        Confirm = Variable('BOOL', 'ecsB[B19]')
        Cfm_ACK = Variable('BOOL', 'eqpB[B19]')
        
        RetryReq = Variable('BOOL', 'ecsB[B34]')
        RetryACK = Variable('BOOL', 'eqpB[B34]')
        
        PID = Variable('BOOL', 'eqpW[W50]')
        PLT = Variable('BOOL', 'eqpW[W5B]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W58]')
        Model_Type = Variable('BOOL', 'ecsW[W59]')
        Oper_No = Variable('BOOL', 'ecsW[W5A]')
        Model = Variable('BOOL', 'ecsW[W200]')
        
    class BcrReport6(BcrReport1):
        Report = Variable('BOOL', 'eqpB[B1a]') 
        Rep_ACK = Variable('BOOL', 'ecsB[B1a]')
        Confirm = Variable('BOOL', 'ecsB[B1b]')
        Cfm_ACK = Variable('BOOL', 'eqpB[B1b]')
        
        RetryReq = Variable('BOOL', 'ecsB[B35]')
        RetryACK = Variable('BOOL', 'eqpB[B35]')
        
        PID = Variable('BOOL', 'eqpW[W60]')
        PLT = Variable('BOOL', 'eqpW[W6B]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W68]')
        Model_Type = Variable('BOOL', 'ecsW[W69]')
        Oper_No = Variable('BOOL', 'ecsW[W6A]')
        Model = Variable('BOOL', 'ecsW[W210]')
        
    class BcrReport7(BcrReport1):
        Report = Variable('BOOL', 'eqpB[B1c]') 
        Rep_ACK = Variable('BOOL', 'ecsB[B1c]')
        Confirm = Variable('BOOL', 'ecsB[B1d]')
        Cfm_ACK = Variable('BOOL', 'eqpB[B1d]')
        
        RetryReq = Variable('BOOL', 'ecsB[B36]')
        RetryACK = Variable('BOOL', 'eqpB[B36]')
        
        PID = Variable('BOOL', 'eqpW[W70]')
        PLT = Variable('BOOL', 'eqpW[W7B]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W78]')
        Model_Type = Variable('BOOL', 'ecsW[W79]')
        Oper_No = Variable('BOOL', 'ecsW[W7A]')
        Model = Variable('BOOL', 'ecsW[W220]')
        
    class BcrReport8(BcrReport1):
        Report = Variable('BOOL', 'eqpB[B1e]') 
        Rep_ACK = Variable('BOOL', 'ecsB[B1e]')
        Confirm = Variable('BOOL', 'ecsB[B1f]')
        Cfm_ACK = Variable('BOOL', 'eqpB[B1f]')
        
        RetryReq = Variable('BOOL', 'ecsB[B37]')
        RetryACK = Variable('BOOL', 'eqpB[B37]')
        
        PID = Variable('BOOL', 'eqpW[W80]')
        PLT = Variable('BOOL', 'eqpW[W8B]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W88]')
        Model_Type = Variable('BOOL', 'ecsW[W89]')
        Oper_No = Variable('BOOL', 'ecsW[W8A]')
        Model = Variable('BOOL', 'ecsW[W230]')
        
    # Rfid Read Report & Read Confirm -> BCR 과 같은 형식 (PLC -> ECS)
    class RfidRead(ECSItemUnit):
        Report = Variable('BOOL', 'eqpB[B10]')
        Report_ACK = Variable('BOOL', 'ecsB[B10]')
        Confirm = Variable('BOOL', 'ecsB[B11]')
        Cfm_ACK = Variable('BOOL', 'eqpB[B11]')
        
        RetryReq = Variable('BOOL', 'ecsB[B30]')
        RetryACK = Variable('BOOL', 'eqpB[B30]')
        
        PID = Variable('BOOL', 'eqpW[W10]')
        PLT = Variable('BOOL', 'eqpW[W1A]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W18]')
        
        @logic
        def emit_control(self, code):
            if BcrRep:
                bmov(경로정보[2], PLT, 4)
                bmov(경로정보[6], PID, 8)
                out(Report)
            if Report_ACK:
                rst(BcrRep)
                out(BCR1_ACK)
                
            if Report and not Report_ACK:
                #out(RF_D_T3)
                out(ECS_T3)
            
            if Confirm:
                out(Cfm_ACK)
                if p():
                    set(BCR1_Confirm)
                    mov(Cfm_DATA, BCR1_Result)
                    
            # 물리적으로 따로 할 일이 없으므로
            # Read Request만 다시 보낸다.
            if RetryReq:
                set(BCR1_Retry)
                out(RetryACK)
        
    # Work Out -> Pallet 배출명령 (ECS-> PLC)
    class WorkOut(ECSItemUnit):
        Request = Variable('BOOL', 'ecsB[BA4]')
        Req_ACK = Variable('BOOL', 'eqpB[BA4]')
        #Confirm = Variable('BOOL', 'ecsB[Bb2]')
        #Cfm_ACK = Variable('BOOL', 'eqpB[Bb2]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W16a]')
        #PID = Variable('BOOL', 'ecsW[W140]')
        #PLT = Variable('BOOL', 'ecsW[W14a]')
        
        @logic
        def emit_control(self, code):
            if Request:
                out(Req_ACK)
                set(WorkOut_ACK)
                mov(Cfm_DATA, WorkOut_Result)
                    
    # PLTWork Out -> Pallet 배출 시 보고 (PLC -> ECS)
    class PLTWorkOut1(ECSItemUnit):
        Report = Variable('BOOL', 'eqpB[Bb0]')
        Rep_ACK = Variable('BOOL', 'ecsB[Bb0]')
        Confirm = Variable('BOOL', 'ecsB[Bb1]')
        Cfm_ACK = Variable('BOOL', 'eqpB[Bb1]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W158]')
        PID = Variable('BOOL', 'eqpW[W150]')
        PLT = Variable('BOOL', 'eqpW[W15B]')
        @logic
        def emit_control(self, code):
            if PLTWorkOut_Rpt:
                bmov(경로정보[2], PLT, 4)
                bmov(경로정보[6], PID, 8)
                out(Report)
            if Rep_ACK:
                rst(PLTWorkOut_Rpt)
                out(PLTWorkOut_ACK)
            #if Report and not Rep_ACK: out(Workout_T3)
            if Report and not Rep_ACK: out(T3_Timming[[9]])
            if Confirm:
                out(Cfm_ACK)
                if p():
                    set(PLTWorkOut_Confirm)
                    mov(Cfm_DATA, PLTWorkOut_Result)
                    
    class PLTWorkOut2(PLTWorkOut1):
        Report = Variable('BOOL', 'eqpB[Bb2]')
        Rep_ACK = Variable('BOOL', 'ecsB[Bb2]')
        Confirm = Variable('BOOL', 'ecsB[Bb3]')
        Cfm_ACK = Variable('BOOL', 'eqpB[Bb3]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W188]')
        PID = Variable('BOOL', 'eqpW[W180]')
        PLT = Variable('BOOL', 'eqpW[W18B]')
        
    class PLTWorkOut3(PLTWorkOut1):
        Report = Variable('BOOL', 'eqpB[Bb4]')
        Rep_ACK = Variable('BOOL', 'ecsB[Bb4]')
        Confirm = Variable('BOOL', 'ecsB[Bb5]')
        Cfm_ACK = Variable('BOOL', 'eqpB[Bb5]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W318]')
        PID = Variable('BOOL', 'eqpW[W310]')
        PLT = Variable('BOOL', 'eqpW[W31B]')
        
    class PLTWorkOut4(PLTWorkOut1):
        Report = Variable('BOOL', 'eqpB[Bb6]')
        Rep_ACK = Variable('BOOL', 'ecsB[Bb6]')
        Confirm = Variable('BOOL', 'ecsB[Bb7]')
        Cfm_ACK = Variable('BOOL', 'eqpB[Bb7]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W338]')
        PID = Variable('BOOL', 'eqpW[W330]')
        PLT = Variable('BOOL', 'eqpW[W33B]')
        
    class PLTWorkOut5(PLTWorkOut1):
        Report = Variable('BOOL', 'eqpB[Bb8]')
        Rep_ACK = Variable('BOOL', 'ecsB[Bb8]')
        Confirm = Variable('BOOL', 'ecsB[Bb9]')
        Cfm_ACK = Variable('BOOL', 'eqpB[Bb9]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W358]')
        PID = Variable('BOOL', 'eqpW[W350]')
        PLT = Variable('BOOL', 'eqpW[W35B]')
        
    class PLTWorkOut6(PLTWorkOut1):
        Report = Variable('BOOL', 'eqpB[Bba]')
        Rep_ACK = Variable('BOOL', 'ecsB[Bba]')
        Confirm = Variable('BOOL', 'ecsB[Bbb]')
        Cfm_ACK = Variable('BOOL', 'eqpB[Bbb]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W378]')
        PID = Variable('BOOL', 'eqpW[W370]')
        PLT = Variable('BOOL', 'eqpW[W37B]')
                    
    class PLTWorkOut7(PLTWorkOut1):
        Report = Variable('BOOL', 'eqpB[Bbc]')
        Rep_ACK = Variable('BOOL', 'ecsB[Bbc]')
        Confirm = Variable('BOOL', 'ecsB[Bbd]')
        Cfm_ACK = Variable('BOOL', 'eqpB[Bbd]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W398]')
        PID = Variable('BOOL', 'eqpW[W390]')
        PLT = Variable('BOOL', 'eqpW[W39B]')
        
    class PLTWorkOut8(PLTWorkOut1):
        Report = Variable('BOOL', 'eqpB[Bbe]')
        Rep_ACK = Variable('BOOL', 'ecsB[Bbe]')
        Confirm = Variable('BOOL', 'ecsB[Bbf]')
        Cfm_ACK = Variable('BOOL', 'eqpB[Bbf]')
        Cfm_DATA = Variable('BOOL', 'ecsW[W3B8]')
        PID = Variable('BOOL', 'eqpW[W3B0]')
        PLT = Variable('BOOL', 'eqpW[W3BB]')
                    
    # Pass Request -> Pallet 배출요청 (ECS -> PLC)
    class PassRequest1(ECSItemUnit):
        Request = Variable('BOOL', 'ecsB[B28]')
        Req_ACK = Variable('BOOL', 'eqpB[B28]')
        @logic
        def emit_control(self, code):
            if Request:
                out(Req_ACK)
                if p():
                    set(WorkPass_ACK)
    class PassRequest2(PassRequest1):
        Request = Variable('BOOL', 'ecsB[B29]')
        Req_ACK = Variable('BOOL', 'eqpB[B29]')
                    
    class PassRequest3(PassRequest1):
        Request = Variable('BOOL', 'ecsB[B2A]')
        Req_ACK = Variable('BOOL', 'eqpB[B2A]')
                    
    class PassRequest4(PassRequest1):
        Request = Variable('BOOL', 'ecsB[B2B]')
        Req_ACK = Variable('BOOL', 'eqpB[B2B]')
        
    class PassRequest5(PassRequest1):
        Request = Variable('BOOL', 'ecsB[B2C]')
        Req_ACK = Variable('BOOL', 'eqpB[B2C]')
        
    class PassRequest6(PassRequest1):
        Request = Variable('BOOL', 'ecsB[B2D]')
        Req_ACK = Variable('BOOL', 'eqpB[B2D]')
        
    class PassRequest7(PassRequest1):
        Request = Variable('BOOL', 'ecsB[B2E]')
        Req_ACK = Variable('BOOL', 'eqpB[B2E]')
        
    class PassRequest8(PassRequest1):
        Request = Variable('BOOL', 'ecsB[B2F]')
        Req_ACK = Variable('BOOL', 'eqpB[B2F]')
                    
    # BCR or RFID Mode Change Report -> BCR 사용/미사용 모드 보고 (PLC -> ECS)
    class ModeChangeReport(ECSItemUnit):
        Report = Variable('BOOL', 'eqpB[B04]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B04]')
        OpMode = Variable('INT', 'eqpW[W09]')

        @logic
        def emit_control(self, code):
            if p(모드보고) or p(RFID미사용) or f(RFID미사용):
                mov(0, OpMode)
                if RFID미사용:
                    mov(1, OpMode)
                mov(1, OpMode)
                set(Report)
            if Rpt_ACK:
                rst(Report)
            if Report and not Rpt_ACK: out(ModeChange_T3)
            if Report and not Rpt_ACK: out(T3_Timming[[1]])
            
    # BCR or RFID Mode Change Report -> 사용수량 보고 (PLC -> ECS)
    class ModeChangeReport4(ModeChangeReport):
        @logic
        def emit_control(self, code):
            if p(모드보고):
                mov(4, OpMode)
                set(Report)
            if Rpt_ACK:
                rst(Report)
            if Report and not Rpt_ACK: out(ModeChange_T3)
            if Report and not Rpt_ACK: out(T3_Timming[[1]])
            
    # BCR or RFID Mode Change Report -> 사용수량 보고 (PLC -> ECS)
    class ModeChangeReport5(ModeChangeReport):
        @logic
        def emit_control(self, code):
            if p(모드보고):
                mov(5, OpMode)
                set(Report)
            if Rpt_ACK:
                rst(Report)
            if Report and not Rpt_ACK: out(ModeChange_T3)
            if Report and not Rpt_ACK: out(T3_Timming[[1]])
            
    # BCR or RFID Pass Report -> BCR or RFID Pass 시 보고 (PLC -> ECS)
    class BCRPassReport1(ECSItemUnit):
        Report = Variable('BOOL', 'eqpB[B20]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B20]')
        #BCR_Mode = Variable('BOOL', 'eqpW[W09]')

        @logic
        def emit_control(self, code):
            if BCR1_Pass:
                out(Report)
            if Rpt_ACK:
                rst(BCR1_Pass)
                out(BCR1_Pass_ACK)
            #if Report and not Rpt_ACK: out(BCRPass_T3)
            if Report and not Rpt_ACK: out(T3_Timming[[2]])

            #if ECS미사용:
            #    mov (0, BCR_Mode)
            #if not ECS미사용:
            #    mov (1, BCR_Mode)
            #if (ECS미사용 and not BCR1_Pass) or (not ECS미사용 and BCR1_Pass):# or 모드보고:# and not ControlStatusChangeReport.Report):
            #    set(Report)
                
            #if Rpt_ACK:
            #    rst(Report)
            #    if p():
            #        if ECS미사용:
            #            set(BCR1_Pass)
            #        if not ECS미사용:
            #            rst(BCR1_Pass)
                        
            #if Report and not Rpt_ACK: out(BCRPass_T3)
    class BCRPassReport2(BCRPassReport1):
        Report = Variable('BOOL', 'eqpB[B21]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B21]')
        
    class BCRPassReport3(BCRPassReport1):
        Report = Variable('BOOL', 'eqpB[B22]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B22]')
        
    class BCRPassReport4(BCRPassReport1):
        Report = Variable('BOOL', 'eqpB[B23]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B23]')
        
    class BCRPassReport5(BCRPassReport1):
        Report = Variable('BOOL', 'eqpB[B24]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B24]')
        
    class BCRPassReport6(BCRPassReport1):
        Report = Variable('BOOL', 'eqpB[B25]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B25]')
        
    class BCRPassReport7(BCRPassReport1):
        Report = Variable('BOOL', 'eqpB[B26]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B26]')
        
    class BCRPassReport8(BCRPassReport1):
        Report = Variable('BOOL', 'eqpB[B27]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B27]')

    # ECS On/Off Line 모드를 보고, ECS 사용/미사용 보고 (ECS -> PLC)
    class ControlStatusChangeReport(ECSItemUnit):
        Report = Variable('BOOL', 'eqpB[B03]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B03]')
        Control_Mode = Variable('BOOL', 'eqpW[W08]')

        @logic
        def emit_control(self, code):
            if ECS미사용:
                mov (0, Control_Mode)
            if not ECS미사용:
                mov (1, Control_Mode)
            if (ECS미사용 and ECS_Online) or (not ECS미사용 and not ECS_Online) or (모드보고 and not ModeRpt.Report):
                set(Report)
            #if Control_T3 and ECST3_T and 에러리셋:
            if Control_T3 and ECST3_T and 에러리셋:
                rst(Report)
                
            if Rpt_ACK:
                rst(모드보고)
                rst(Report)
                if p():
                    if ECS미사용:
                        rst(ECS_Online)
                    if not ECS미사용:
                        set(ECS_Online)
            if Report and not Rpt_ACK: out(Control_T3)
            if Report and not Rpt_ACK: out(T3_Timming[[3]])
                    
    # ECS.EquipmentStop (섭비정지 시)
    class EquipmentStop(ECSItemUnit):
        Request = Variable('BOOL', 'ecsB[B0E]')
        Req_ACK = Variable('BOOL', 'eqpB[B0E]')
        
        @logic
        def emit_control(self, code):
            # 그냥 응답만 한다.
            # 실제로 장비를 멈추는 동작을 하지는 않는다.
            if Request:
                out(Req_ACK)
                
    # Label Print (프린트 후 수동부착 구간)
    class LabelPrint(ECSItemUnit):
        Request = Variable('BOOL', 'ecsB[BF0]')
        Req_ACK = Variable('BOOL', 'eqpB[BF0]')
        @logic
        def emit_control(self, code):
            if Request:
                out(Req_ACK)

                
    #class BuzzerOn(ECSItemUnit):
    #    Request = Variable('BOOL', 'ecsB[B02]')
    #    Req_ACK = Variable('BOOL', 'eqpB[B02]')
        
    #    @logic
    #    def emit_control(self, code):
    #        if Request:
    #            set(라인.Alarm.Display.ECS부저)
    #            out(Req_ACK)
        

    #class BuzzerOff(ECSItemUnit):
    #    Request = Variable('BOOL', 'ecsB[B03]')
    #    Req_ACK = Variable('BOOL', 'eqpB[B03]')
        
    #    @logic
    #    def emit_control(self, code):
    #        if Request:
    #            rst(라인.Alarm.Display.ECS부저)
    #            out(Req_ACK)
        
    # ECS.Restart (ECS 재시작)
    class Restart(ECSItemUnit):
        Request = Variable('BOOL', 'ecsB[B00]')
        Req_ACK = Variable('BOOL', 'eqpB[B00]')

        @logic
        def emit_control(self, code):
            if Request:
                out(Req_ACK)
            if f(Request):
                rst(BCR1_Pass)
                rst(ECS_Online)
                set(모드보고)
                
    # Handy BCR Read Report & Confirm
    class HandyBCR(ECSItemUnit):
        Data_Send = Variable('BOOL', 'ecsB[B90]')
        Data_ACK = Variable('BOOL', 'eqpB[B90]')

        PID = Variable('BOOL', 'ecsW[WA0]')
        Cfm_DATA = Variable('BOOL', 'ecsW[WA8]')

        @logic
        def emit_control(self, code):
            if Data_Send:
                bmov(PID, Handy_PID, 8)
                mov(Cfm_DATA, Handy_Result)
                out(Data_ACK)
                if Handy_Result == 0:
                    set(Handy_Ok)
                    
#==========================================================
# 표준ECS
#==========================================================
class 표준ECS(ShortnessMixin):
    Sbrt = Variable('POINTER')

    모드보고 = Variable('BOOL', 'id[D0.0]')
    ECS_Online = Variable('BOOL', 'id[D0.1]')
    
    LightAlarm_Req = Variable('BOOL', 'id[D0.2]')
    HeavyAlarm_Req = Variable('BOOL', 'id[D0.3]')
    
    # Bonding Report (ECS -> PLC) 서브파레트 체결 보고
    # A:체결, D: 해체
    Bonding_Report_A = Variable('BOOL', 'id[D0.4]')
    Bonding_Report_D = Variable('BOOL', 'id[D0.5]')
    Bonding_Confirm = Variable('BOOL', 'id[D0.6]')
    Bonding_Confirm_Data = Variable('INT', 'id[R3]')
    
    # BCR Read Report (PLC -> ECS)
    BCR1_Report = Variable('BOOL', 'id[D0.7]')
    BCR1_Confirm = Variable('BOOL', 'id[D0.8]')
    #BCR1_Result = Variable('INT', 'id[R0]') # 결과는 Hand BCR 과 동일
    #BCR1_OpNo = Variable('INT', 'id[R1]') # 경로정보
    #BCR1_Type = Variable('INT', 'id[R2]') # OBM/OCM 정보
    
    Change_Report = Variable('BOOL', 'id[D0.9]')
    Change_Confirm = Variable('BOOL', 'id[D0.A]')
    
    Lost_Request = Variable('BOOL', 'id[D0.B]')
    Lost_Confirm = Variable('BOOL', 'id[D0.C]')
    
    Prepro_Request = Variable('BOOL', 'id[D0.E]')
    Prepro_Confirm = Variable('BOOL', 'id[D0.F]')
    
    # LabelPrint (라벨프린터 발행, 부탁, 매칭 보고)
    Label_Request = Variable('BOOL', 'id[D1.0]') # 재발행
    Label_Report_A = Variable('BOOL', 'id[D1.1]') # 부착
    Label_Report_M = Variable('BOOL', 'id[D1.2]') # 매칭
    Label_발행완료 = Variable('BOOL', 'id[D1.3]') # 발행완료
    Label_Confirm_A = Variable('BOOL', 'id[D1.4]') # 부착응답
    Label_Confirm_M = Variable('BOOL', 'id[D1.5]') # 매칭응답
    Label_Confirm = Variable('BOOL', 'id[D1.6]') # 라벨응답완료
    
    # PUT-In 보고
    PutIn_Report = Variable('BOOL', 'id[D1.7]')
    PutIn_ACK = Variable('BOOL', 'id[D1.8]')
    PutIn_Confirm = Variable('BOOL', 'id[D1.9]')
    
    # 재투입 보고
    ReInput_Report = Variable('BOOL', 'id[D1.A]')
    ReInput_Confirm = Variable('BOOL', 'id[D1.B]')
    
    #
    ECS_T3 = Variable('BOOL', 'id[R1.B]')
    Workout_T3 = Variable('BOOL', 'id[R1.C]')
    ModeChange_T3 = Variable('BOOL', 'id[R1.D]')
    BCRPass_T3 = Variable('BOOL', 'id[R1.E]')
    Control_T3 = Variable('BOOL', 'id[R1.F]')
    
    T3_Timeover = Variable('BOOL', 'id[D1.F]')
    T3_Timming = Variable('INT', 'id[D3]')
    #T3_T = Variable('BOOL', 'T1106') -> 개별구간으로 이동
    Link_Time = Variable('TIMER')
    
    #=========================================================
    # 표준ECS.LinkTest
    # Link Test
    #=========================================================
    class LinkTest(ECSItemUnit):
        Request = Variable('BOOL', 'Request[0]')
        Req_ACK = Variable('BOOL', 'Req_ACK[0]')
        @logic
        def emit_control(self, code):
            #if Request:
            #    out(Req_ACK)
            if true:out(Link_Time,600)
            if Link_Time:
                out(Req_ACK)
                rst(Link_Time)
                
    # Time Set Tequest (ECS -> PLC)
    # ECS - PLC - Touch 시간동기화..
    class TimeSet(ECSItemUnit):
        Request = Variable('BOOL', 'ecsB[B01]')
        Req_ACK = Variable('BOOL', 'eqpB[B01]')
        TimeData = Variable('BOOL', 'ecsW[W00]')
        Year = Variable('BOOL', 'TimeData[0]')
        Month = Variable('BOOL', 'TimeData[1]')
        Day = Variable('BOOL', 'TimeData[2]')
        Hour = Variable('BOOL', 'TimeData[3]')
        Minute = Variable('BOOL', 'TimeData[4]')
        Second = Variable('BOOL', 'TimeData[5]')
        
        # 터치 시간설정
        Touch_Year = Variable('INT', 'D110') # 터치 시간설정
        Touch_Month = Variable('INT', 'D111') # 터치 시간설정
        Touch_Day = Variable('INT', 'D112') # 터치 시간설정
        Touch_Hour = Variable('INT', 'D114') # 터치 시간설정
        Touch_Minute = Variable('INT', 'D113') # 터치 시간설정
        Touch_Convert = Variable('BOOL', 'M100') # 터치 시간설정 변경
        
        @logic
        def emit_control(self, code):
            if Request:
                datewrp(TimeData)
                out(Req_ACK)
                
            ';*터치에 시간설정을 위해 데이터 변환'
            if Request:
                bcd(Year, 'k4M100')
                mov('k2M100', Touch_Year)
                bcd(Month, Touch_Month)
                bcd(Day, Touch_Day)
                bcd(Hour, Touch_Hour)
                bcd(Minute, Touch_Minute)
                btow(Touch_Minute, Touch_Minute, 2)
                rst(Touch_Hour)
            ';*변환된 시간 데이터 터치에 쓰기'    
            if Request:
                bmov(Touch_Year, Main1_T_Time, 4)
                bmov(Touch_Year, Main2_T_Time, 4)
                bmov(Touch_Year, Hand1_T_Time, 4)
                bmov(Touch_Year, Hand2_T_Time, 4)
                set(Main1_T_TimeSet)
                set(Main2_T_TimeSet)
                set(Hand1_T_TimeSet)
                set(Hand2_T_TimeSet)
            ';*터치 시간설정이 완료되면 시간설정 리셋'
            if not(not Main1_T_TimeSet and not Main2_T_TimeSet and not Hand1_T_TimeSet and not Hand2_T_TimeSet) and not Request:
                out(Touch시간동기, 5)
            if Touch시간동기:
                rst(Main1_T_TimeSet)
                rst(Main2_T_TimeSet)
                rst(Hand1_T_TimeSet)
                rst(Hand2_T_TimeSet)
                
    class TimeSet1(ECSItemUnit):
        Request = Variable('BOOL', 'ecsB[B01]')
        Req_ACK = Variable('BOOL', 'eqpB[B01]')
        @logic
        def emit_control(self, code):
            if Request:
                #datewrp(TimeData)
                out(Req_ACK)
                
    # No WorkOut - 무작업 보고 (PLC -> ECS)
    class NoWork(ECSItemUnit):
        Set = Variable('BOOL', 'ecsB[B05]')
        Set_ACK = Variable('BOOL', 'eqpB[B05]')
        Reset = Variable('BOOL', 'ecsB[B06]')
        Reset_ACK = Variable('BOOL', 'eqpB[B06]')
        @logic
        def emit_control(self, code):
            if Set:
                out(Set_ACK)
            if Reset:
                out(Reset_ACK)
    #===========================================
    # 표준ECS.LightAlarm            
    # Light Alarm (PLC -> ECS)
    #===========================================
    # 표준ECS.LightAlarm
    # wlogic/alarm/class Append(FaAlarmUnit) 구간에서 변경
    class LightAlarm(ECSItemUnit):
        
        Report = Variable('BOOL', 'Report[0]')
        Report_Data = Variable('INT', 'Report_Data[0]')
        Report_Set = Variable('BOOL', 'Report_Set[[0]]')
        Report_T = Variable('TIMER')
        
        @logic
        def emit_control(self, code):
            #if p(구간알람분류[0]) and false:
            #if Alarm.Append.Queue != 0 and not LightAlarm_Req:
            #if Alarm.Display.투입A알람:out,DummyBit00
            if Alarm.Append.Queue == 1 and not LightAlarm_Req:
                mov(Alarm.Append.AlarmCode, Report_Data)
                set(Report)
                set(LightAlarm_Req)
                set(Report_Set)
                
            if Alarm.Append.Queue == 0 and LightAlarm_Req:
                set(Report)
                rst(LightAlarm_Req)
                rst(Report_Set)
            if Report:out(Report_T,10)
            if Report_T:rst(Report)
            
    # Light Alarm (PLC -> ECS)
    class LightAlarm1(LightAlarm):
        @logic
        def emit_control(self, code):
            if false:
                set(Set)
                set(Reset)
                mov,0,SetCode
                mov,0,ResetCode
            if Set_ACK:
                rst(Set)
            if Reset_ACK:
                rst(Reset)
                
    # 표준ECS.HeavyAlarm
    # wlogic/alarm/class Append(FaAlarmUnit) 구간에서 변경
    class HeavyAlarm(ECSItemUnit):
        Report = Variable('BOOL', 'Report[0]')
        Report_Data = Variable('INT', 'Report_Data[0]')
        Report_Set = Variable('BOOL', 'Report_Set[[0]]')
        Report_T = Variable('TIMER')
        @logic
        def emit_control(self, code):
            if Alarm.Append.HeavyQueue == 1 and not HeavyAlarm_Req:
                set(Report)
                set(HeavyAlarm_Req)
                set,Report_Set
                mov(Alarm.Append.HeavyAlarmCode, Report_Data)
            if Alarm.Append.HeavyQueue == 0 and HeavyAlarm_Req:
                set(Report)
                rst(HeavyAlarm_Req)
                rst,Report_Set
            if Report:out(Report_T,10)
            if Report_T:rst(Report)
                
    # Heavy Alarm (PLC -> ECS)
    class HeavyAlarm1(HeavyAlarm):
        @logic
        def emit_control(self, code):
            if false:
                set(Set)
                set(Reset)
                mov,0,SetCode
                mov,0,ResetCode
            if Set_ACK:
                rst(Set)
            if Reset_ACK:
                rst(Reset)
                
    #=======================================================
    # 표준ECS.AccessoryReport
    # Accessory Unit Status 주변장치 상태보고
    #=======================================================
    class AccessoryReport(ECSItemUnit):
        Report1 = Variable('INT', 'Report[0]')
        Report2 = Variable('INT', 'Report[1]')
        Report3 = Variable('INT', 'Report[2]')
        Report4 = Variable('INT', 'Report[3]')
        Report5 = Variable('INT', 'Report[4]')
        Report6 = Variable('INT', 'Report[5]')
        Report7 = Variable('INT', 'Report[6]')
        Report8 = Variable('INT', 'Report[7]')
        Report9 = Variable('INT', 'Report[8]')
        Report10 = Variable('INT', 'Report[9]')
        Report11 = Variable('INT', 'Report[10]')
        Report12 = Variable('INT', 'Report[11]')
        Report13 = Variable('INT', 'Report[12]')
        Report14 = Variable('INT', 'Report[13]')
        Report15 = Variable('INT', 'Report[14]')
        Report16 = Variable('INT', 'Report[15]')
        Alarm1 = Variable('INT', 'Alarm[0]')
        Alarm2 = Variable('INT', 'Alarm[1]')
        Alarm3 = Variable('INT', 'Alarm[2]')
        Alarm4 = Variable('INT', 'Alarm[3]')
        Alarm5 = Variable('INT', 'Alarm[4]')
        Alarm6 = Variable('INT', 'Alarm[5]')
        Alarm7 = Variable('INT', 'Alarm[6]')
        Alarm8 = Variable('INT', 'Alarm[7]')
        Alarm9 = Variable('INT', 'Alarm[8]')
        Alarm10 = Variable('INT', 'Alarm[9]')
        Alarm11 = Variable('INT', 'Alarm[10]')
        Alarm12 = Variable('INT', 'Alarm[11]')
        Alarm13 = Variable('INT', 'Alarm[12]')
        Alarm14 = Variable('INT', 'Alarm[13]')
        Alarm15 = Variable('INT', 'Alarm[14]')
        Alarm16 = Variable('INT', 'Alarm[15]')
        
        @logic
        def emit_control(self, code):
            if true:
                fmov(0, Report1,16)
                fmov(0,Alarm1,16)
            if 라인.Alarm.Display.투입A알람:
                mov(1, Report1)
                mov(1, Alarm1)
            if 라인.Alarm.Display.투입B알람:
                mov(1, Report2)
                mov(1, Alarm2)
            if 라인.Alarm.Display.반전이재A알람:
                mov(1, Report3)
                mov(1, Alarm3)
                mov(1, Report4)
                mov(1, Alarm4)
            if 라인.Alarm.Display.반전이재B알람:
                mov(1, Report5)
                mov(1, Alarm5)
                mov(1, Report5)
                mov(1, Alarm5)
                
    #=====================================================
    # 표준ECS
    # 표준ECS.ControlStatusChangeReport (PLC -> ECS)
    #=====================================================
    # ECS On/Off Line 모드를 보고, ECS 사용/미사용 보고 (ECS -> PLC)
    class ControlStatusChangeReport(ECSItemUnit):
        Report = Variable('BOOL', 'Report[0]')
        #Online = Variable('BOOL', 'Online[0]')
        #Offline = Variable('BOOL', 'Online[1]')
        Confirm = Variable('BOOL', 'Cinfirm[0]')
        #Control_Mode = Variable('BOOL', 'eqpW[W08]')
        @logic
        def emit_control(self, code):
            if Stage_Data == 0:
                if Stage_Report and not Port1_Report and not Port2_Report:mov(1, Stage_Data)
                if not Stage_Report and Port1_Report and not Port2_Report:mov(2, Stage_Data)
                if not Stage_Report and not Port1_Report and Port2_Report:mov(3, Stage_Data)
            if Stage_Data != 0:
                set(Report)
            if Confirm:
                if Stage_Data == 1:
                    RST(Stage_Report)
                    if p():
                        set(Stage_Confirm)
                if Stage_Data == 2:
                    RST(Port1_Report)
                    if p():
                        set(Port1_Confirm)
                if Stage_Data == 3:
                    RST(Port2_Report)
                    if p():
                        set(Port2_Confirm)
                rst(Report)
                rst(Stage_Data)
                
    #=====================================================
    # 표준ECS
    # BCR1 or RFID Read Report & Read Confirm (PLC -> ECS)
    #=====================================================
    class BcrReport(ECSItemUnit):
        # 코멘트를 위하여 
        # PLC ->
        Report = Variable('BOOL', 'Report[0]')
        PLT_PID = Variable('INT', 'Report_Data[0]')#H0
        #PID = Variable('INT', 'Report_Data[0]')#H0
        GLS_CODE = Variable('INT', 'Report_Data[18]') # H12
        CEID = Variable('INT', 'Report_Data[159]')# H9F
        
        # ECS
        Confirm = Variable('BOOL', 'Confirm[0]')
        Cfm_DATA = Variable('INT', 'Confirm_Data[0]')
        Cfm_MODEL = Variable('INT', 'Confirm_Data[0]') # H10
        Cfm_ACK = Variable('INT', 'Confirm_Data[29]') # H1D
        Cfm_RTN = Variable('INT', 'Confirm_Data[30]') # H1E
        # 64워드
        Cfm_GLS_DATA = Variable('INT', 'Confirm_Data[32]') # H20
        Cfm_GLS_CODE = Variable('INT', 'Confirm_Data[50]') # H32
        Cfm_GLS_PID = Variable('INT', 'Confirm_Data[51]') # H33
        # 경로정보
        Oper_No = Variable('INT', 'Confirm_Data[66]') # H42 Glass Add Data(3)
        #Cfm_GLS_PLT = Variable('INT', 'Confirm_Data[81]') # H51
        
        # ECS 보고
        @logic
        def emit_control(self, code):
            if BCR1_Report: 
                if p():rst(ECST3_T)
                fmov (0, Report_Data, 160)
                bmov(경로정보[2], PLT_PID, 4)
                bmov(경로정보[6], PID, 8)
                out(Report)
            #if Report and not Rep_ACK: out(ECS_T3)
            if Report and not Confirm: out(T3_Timming[[8]])
            if Confirm:
                rst(BCR1_Report)
                if p():
                    set(BCR1_Confirm)
                    bmov(Cfm_GLS_DATA, GLS_DATA, 64)
                    bmov(Cfm_MODEL, ECS_Model, 10)
                    mov(Oper_No, ECS_경로)
                    mov(Cfm_GLS_CODE, ECS_GLSCode)
                    mov(Cfm_ACK, ECS_Result)
                    
    # 표준ECS.BcrReport_PLT
    class BcrReport_PLT(BcrReport):
        # ECS 보고
        @logic
        def emit_control(self, code):
            if BCR1_Report: 
                if p():rst(ECST3_T)
                fmov (0, Report_Data, 160)
                bmov(PLT번호, PLT_PID, 4)
                mov(GLS코드, GLS_CODE)
                mov,4, CEID
                out(Report)
            #if Report and not Rep_ACK: out(ECS_T3)
            if Report and not Confirm: out(T3_Timming[[8]])
            if Confirm:
                rst(BCR1_Report)
                if p():
                    set(BCR1_Confirm)
                    bmov(Cfm_GLS_DATA, GLS_DATA, 64)
                    bmov(Cfm_MODEL, ECS_Model, 10)
                    mov(Oper_No, ECS_경로)
                    mov(Cfm_GLS_CODE, ECS_GLSCode)
                    mov(Cfm_ACK, ECS_Result)
                    
    # 표준ECS.BcrReport_PID
    class BcrReport_PID(BcrReport):
        # ECS 보고
        @logic
        def emit_control(self, code):
            if p(BCR1_Report):rst(ECST3_T)
            if BCR1_Report: 
                fmov (0, Report_Data, 160)
                bmov(PID정보, PLT_PID, 8)
                mov(GLS코드, GLS_CODE)
                mov,1, CEID
                out(Report)
           
            #if Report and not Rep_ACK: out(ECS_T3)
            if Report and not Confirm: out(T3_Timming[[8]])
            if Confirm:
                rst(BCR1_Report)
                if p():
                    set(BCR1_Confirm)
                    bmov(Cfm_GLS_DATA, GLS_DATA, 64)
                    bmov(Cfm_MODEL, ECS_Model, 10)
                    mov(Oper_No, ECS_경로)
                    mov(Cfm_GLS_CODE, ECS_GLSCode)
                    mov(Cfm_ACK, ECS_Result)
                    
    # 표준ECS.ReInputReport (배면재투입)
    class ReInputReport(BcrReport):
    
        # 코멘트를 위하여 
        # PLC ->
        Report = Variable('*BOOL', 'ECS.BCR.Report[0]')
        
        Report_Data = Variable('*INT', 'ECS.BCR.Report_Data')#H0
        PLT_PID = Variable('*INT', 'ECS.BCR.Report_Data[0]')#H0
        #PID = Variable('INT', 'Report_Data[0]')#H0
        GLS_CODE = Variable('*INT', 'ECS.BCR.Report_Data[18]') # H12
        CEID = Variable('*INT', 'ECS.BCR.Report_Data[159]')# H9F
        
        Label_Data = Variable('*INT', 'ECS.Label.Label_Data') # W28C0
        
        # ECS
        Confirm = Variable('*BOOL', 'ECS.BCR.Confirm[0]')
        Cfm_DATA = Variable('*INT', 'ECS.BCR.Confirm_Data[0]')
        Cfm_MODEL = Variable('*INT', 'ECS.BCR.Confirm_Data[0]')
        Cfm_ACK = Variable('*INT', 'ECS.BCR.Confirm_Data[29]') # H1D
        Cfm_RTN = Variable('*INT', 'ECS.BCR.Confirm_Data[30]') # H1E
        # 64워드
        Cfm_GLS_DATA = Variable('*INT', 'ECS.BCR.Confirm_Data[32]') # H20
        Cfm_GLS_CODE = Variable('*INT', 'ECS.BCR.Confirm_Data[50]') # H32
        #Cfm_GLS_PID = Variable('*INT', 'ECS.BCR.Confirm_Data[51]') # H33
        Cfm_GLS_PID = Variable('*INT', 'ECS.BCR.Cfm_GLS_PID') # H33
        #Cfm_PLT = Variable('*INT', 'ECS.BCR.Confirm_Data[51]') # H33
        # 경로정보
        Oper_No = Variable('*BOOL', 'ECS.BCR.Confirm_Data[67]') # H43 Glass Add Data(3)
        # ECS
        
        # ECS 보고
        @logic
        def emit_control(self, code):
            if ReInput_Report: 
                if p():
                    rst(ECST3_T)
                    rst(ReInput_Confirm)
                fmov (0, Report_Data, 160)
                fmov (0, Label_Data, 10)
                bmov(PLT번호, PLT_PID, 4)
                bmov(Serial_ID, Label_Data, 10)
                #mov(GLS코드, GLS_CODE)
                mov,4, CEID
                set(Report)
            if Report and not Confirm: out(T3_Timming[[9]])
            if Confirm and p():
                rst(ReInput_Report)
            if ReInput_Report and Confirm:
                rst(ReInput_Report)
                if p():
                    rst(Report)
                    set(ReInput_Confirm)
                #    bmov(Cfm_GLS_DATA, GLS_DATA, 64)
                #    bmov(Cfm_MODEL, ECS_Model, 10)
                #    mov(Oper_No, ECS_경로)
                #    mov(Cfm_GLS_CODE, ECS_GLSCode)
                #    mov(Cfm_ACK, ECS_Result)
                    
    #===============================================
    # 표준ECS.ChangReport_PLT
    # Chang Report (PLC -> ECS) 64워드 보고
    #===============================================
    class ChangReport(ECSItemUnit):
        # Comment
        Report = Variable('BOOL', 'Report')
        
        # PLC ->
        GLS_CODE = Variable('INT', 'Report_Data[18]') # H12
        PID = Variable('INT', 'Report_Data[19]')#H13
        PLT = Variable('INT', 'Report_Data[49]')#H31
        
        CEID = Variable('INT', 'CEID[0]')
        
        # ECS 보고
        @logic
        def emit_control(self, code):
            if Change_Report: 
                if p():rst(ECS_C_T)
                fmov (0, Report_Data, 64)
                mov(GLS코드, GLS_CODE)
                bmov(PLT번호, PLT, 4)
                bmov(PID정보, PID,8)
                mov,7, CEID
                out(Report)
                out(ECS_C_T, ECS보고시간)
            if ECS_C_T:
                rst(Change_Report)
                set(Change_Confirm)
                
    class ChangReport_AVC(ECSItemUnit):
        # Comment
        Report = Variable('BOOL', 'Report')
        
        # PLC ->
        GLS_CODE = Variable('INT', 'Report_Data[18]') # H12
        PID = Variable('INT', 'Report_Data[19]')#H13
        PLT = Variable('INT', 'Report_Data[49]')#H31
        
        CEID = Variable('INT', 'CEID[0]')
        
        # ECS 보고
        @logic
        def emit_control(self, code):
            if Change_Report: 
                if p():rst(ECS_C_T)
                fmov (0, Report_Data, 64)
                mov(GLS코드, GLS_CODE)
                bmov(PLT번호, PLT, 4)
                bmov(PID정보, PID,8)
                mov,7, CEID
                out(리포트딜레이, 1)
                if 리포트딜레이:
                    out(Report)
                out(ECS_C_T, ECS보고시간)
            if ECS_C_T:
                rst(Change_Report)
                set(Change_Confirm)
                
    # Panel ID 보고
    class ChangReport_PID(ChangReport):
        # ECS 보고
        @logic
        def emit_control(self, code):
            if Change_Report: 
                if p():rst(ECS_T)
                fmov (0, Report_Data, 64)
                bmov(PID정보, PID, 8)
                mov(GLS코드, GLS_CODE)
                mov,7, CEID
                out(Report)
                out(ECS_C_T, ECS보고시간)
            if ECS_T:
                rst(Change_Report)
                set(Change_Confirm)
                
    #===============================================
    # 표준ECS.LostRequest
    # Lost Glass Data Request (PLC -> ECS)
    #===============================================
    class LostRequest(ECSItemUnit):
        # PLC ->
        Request = Variable('BOOL', 'Request[0]')
        PID = Variable('INT', 'Request_Data[0]')#H0
        GLS_CODE = Variable('INT', 'Request_Data[8]') # H8
        CEID = Variable('INT', 'Request_Data[9]')# H9F
        # ECS
        ACK = Variable('BOOL', 'ACK[0]')
        Report = Variable('BOOL', 'Report[0]')
        ACK_OK = Variable('BOOL', 'ACK[0]')
        ACK_NG = Variable('BOOL', 'ACK[1]')
        # 64워드 내 영역
        Cfm_DATA = Variable('INT', 'Report_Data[0]')
        #Cfm_MODEL = Variable('INT', 'Report_Data[0]')
        Cfm_PLT = Variable('INT', 'Report_Data[0]') # H0
        Cfm_GLSCODE = Variable('INT', 'Report_Data[18]') # H12
        Cfm_PID = Variable('INT', 'Report_Data[19]') # H13
        # 경로정보
        Oper_No = Variable('BOOL', 'Report_Data[34]') # H22
                    
    # Panel ID 보고
    class LostRequest_PID(LostRequest):
        @logic
        def emit_control(self, code):
            if Lost_Request: 
                if p():
                    rst(ECS_Result)
                    rst(ECST3_T)
                fmov (0, Request_Data, 10)
                bmov(PID정보, PID, 8)
                mov, 0, CEID
                out(Request)
            if Request:
                if not Report:
                    out(T3_Timming[[9]])
                if ACK_NG:
                    mov(1, ECS_Result)
            if Report:
                rst(Lost_Request)
                if p():
                    set(Lost_Confirm)
                    #bmov(Cfm_MODEL, ECS_Model, 10)
                    mov(Oper_No, ECS_경로)
                    
    # Pallet ID 보고
    class LostRequest_PLT(LostRequest):
        # ECS 보고
        @logic
        def emit_control(self, code):
            if Lost_Request:
                if p():
                    rst(ECS_Result)
                    rst(Lost_Confirm)
                    rst(ECST3_T)
                fmov (0, Request_Data, 16)
                bmov(PLT번호, PID, 4)
                mov, 0, CEID
                out(Request)
            if Request:
                if not Report:
                    out(T3_Timming[[9]])
                if ACK_NG:
                    mov(1, ECS_Result)
            if Report:
                rst(Lost_Request)
                if p():
                    set(Lost_Confirm)
                    if not ACK_NG:
                        bmov(Report_Data, GLS_DATA,64)
                        #bmov(Cfm_PLT, PLT번호,4)
                        bmov(Cfm_PID, PID정보,8)
                        mov(Cfm_GLSCODE,GLS코드)
                        mov(Oper_No, ECS_경로)
                    
    #=====================================================
    # 표준ECS.PreproRequest
    # PREPRO Data Request (PLC -> ECS)
    #=====================================================
    class PreproRequest(ECSItemUnit):
        # PLC
        
        Request = Variable('BOOL', 'Request[0]')
        Request_Data = Variable('INT', 'Request_Data[0]')
        
        # ECS
        Confirm = Variable('BOOL', 'Confirm[0]')
        GLS_CODE = Variable('INT', 'GLS_CODE[0]')
        ACK_Data = Variable('INT', 'ACK_Data[0]')
        Cfm_DATA = Variable('INT', 'Prepro_Data[0]')
        
        Cfm_MODEL = Variable('INT', 'Prepro_Data[0]')
        
        Cfm_LOT = Variable('INT', 'Prepro_Data[32]') #H20
        Cfm_GLSCODE = Variable('INT', 'Prepro_Data[50]') #H32
        Cfm_PID = Variable('INT', 'Prepro_Data[51]') # H33
        Cfm_Specific2 = Variable('INT', 'Prepro_Data[61]') # H3D Glass Specific Data2
        Cfm_ITCPort = Variable('INT', 'Prepro_Data[63]') # H3F Glass Specific Data4
        
        Oper_No = Variable('INT', 'Prepro_Data[66]') # H42 Glass Add Data3 경로정보
        
        # ECS 보고
        @logic
        def emit_control(self, code):
            if Prepro_Request: 
                if p():rst(ECST3_T)
                fmov (0, Request_Data, 1)
                mov(GLS코드, Request_Data)
                out(Request)
            
            if Request and not Confirm: out(T3_Timming[[10]])
            if Confirm:
                rst(Prepro_Request)
                if p():
                    set(Prepro_Confirm)
                    # ECS 모델 정보는 별도의 영역을 지정하여 받는다.
                    mov(ACK_Data, ECS_Result)
                    mov(GLS_CODE,GLS코드)
                    #bmov(Cfm_PID, PID정보,8)
                    mov(Oper_No, ECS_경로)
                    mov(Cfm_Specific2, ECS_Specific2)
                    mov(Cfm_ITCPort, ECS_ITCPort)
                    bmov(Cfm_MODEL, ECS_Model, 10)
                    bmov(Cfm_LOT, GLS_DATA,64)
                    
    # Panel ID 보고
    class PreproRequest_PID(PreproRequest):
        # ECS 보고
        @logic
        def emit_control(self, code):
            if Prepro_Request: 
                if p():rst(ECST3_T)
                fmov (0, Report_Data, 64)
                bmov(PID정보, PLT_PID, 8)
                mov(GLS코드, GLS_CODE)
                mov,1, CEID
                out(Report)
            #if Report and not Rep_ACK: out(ECS_T3)
            if Report and not Confirm: out(T3_Timming[[10]])
            if Confirm:
                rst(Prepro_Request)
                if p():
                    set(BCR1_Confirm)
                    bmov(Cfm_MODEL, ECS_Model, 10)
                    mov(Oper_No, ECS_경로)
                    mov(Cfm_ACK, ECS_Result)
                    
                    
    #======================================================
    # 표준ECS.BondingReport_체결
    # Bonding Report : OM 체결
    #======================================================
    class BondingReport_체결(ECSItemUnit):
        # PLC ->
        Report = Variable('BOOL', 'Report[0]')
        PLT = Variable('INT', 'Report_Data[0]')
        PID = Variable('INT', 'Report_Data[16]')
        # 팔레트 ID 숫자 상수
        PCZTCODE = Variable('INT', 'Report_Data[32]') #H20
        # 체결/해체
        Type = Variable('INT', 'Report_Data[158]')#H9E
        
        # ECS ->
        Confirm = Variable('BOOL', 'Confirm[0]')
        ACK = Variable('BOOL', 'ACK[0]')
        ACK_Data = Variable('INT', 'ACK_Data[0]')
        Cfm_DATA = Variable('INT', 'Confirm_Data[48]') #H30
        Model = Variable('INT', 'Model[0]') # 모델정보
        
        @logic
        def emit_control(self, code):
            if Bonding_Report_A:
                if p():rst(ECST3_T)
                fmov(0, PLT, 160)
                # 팔레트 ID 중 숫자 부분 상수로 변경
                fmov('H2020', DummyWord00,3)
                # 앞자리는 문자, 뒤자리 숫자
                dmov(PLT번호[1], DummyWord01)
                DABIN(DummyWord00, DummyWord04)
                mov(DummyWord04, PCZTCODE)
                mov(DummyWord04, PLT코드)
                
                bmov(PLT번호, PLT, 4)
                bmov(PID정보, PID, 8)
                '$mov','"A"',Type
                out(Report)
            #if Report and not Rep_ACK: out(ECS_T3)
            if Report and not Confirm: out(T3_Timming[[10]])
            if ACK:
                if p():
                    mov(ACK_Data, ECS_EPCR)
            if Confirm:
                rst(Bonding_Report_A)
                if p():
                    set(Bonding_Confirm)
                    mov(Cfm_DATA, ECS_Result)
                    bmov(Model, ECS_Model,10)
                    if ECS_EPCR != 'h2050':
                        #mov(ECS_EPCR,ECS_Result)
                        mov( 1, ECS_Result)
                        
    # Bonding Report : OM 분리
    class BondingReport_분리(BondingReport_체결):
        @logic
        def emit_control(self, code):
            if Bonding_Report_A:
                if p():rst(ECST3_T)
                fmov(0, PLT, 160)
                # 팔레트 ID 중 숫자 부분 상수로 변경
                fmov('H2020', DummyWord00,3)
                # 앞자리는 문자, 뒤자리 숫자
                dmov(PLT번호[1], DummyWord01)
                DABIN(DummyWord00, DummyWord04)
                
                mov(DummyWord04, PCZTCODE)
                bmov(PLT번호, PLT, 4)
                bmov(PID정보, PID, 8)
                '$mov','"D"',Type
                out(Report)
            #if Report and not Rep_ACK: out(ECS_T3)
            if Report and not Confirm: out(T3_Timming[[10]])
            if Confirm:
                rst(Bonding_Report_A)
                if p():
                    set(Bonding_Confirm)
                    #sub(Cfm_DATA,h30, Bonding_Confirm_Data)
                    sub(Cfm_DATA,h30, ECS_Result)
                    
    #=======================================================
    # 표준ECS.LabelPrint
    # Label Print 자동부착구간
    #=======================================================
    class LabelPrint(ECSItemUnit):
        #Cfm_DATA = Variable('INT', 'Confirm_Data[0]')
        #Cfm_Result = Variable('INT', 'Confirm_Data[31]') # H1F
        
        # 코멘트를 위하여 지정 필요
        # PLC
        Start_ACK = Variable('BOOL', 'Start_ACK')
        Report_A = Variable('BOOL', 'Report_A')
        Report_M = Variable('BOOL', 'Report_M')
        PID_Data = Variable('INT', 'PID_Data[0]')
        Label_Data = Variable('INT', 'Label_Data[0]')
        
        # ECS
        Start = Variable('BOOL', 'Start')
        Report_ACK_A = Variable('BOOL', 'Report_ACK_A')
        Report_ACK_M = Variable('BOOL', 'Report_ACK_M')
        Confirm = Variable('BOOL', 'Confirm')
        ACK_Confirm = Variable('BOOL', 'ACK_Confirm')
       
        @logic
        def emit_control(self, code):
            # 라벨발행 확인
            if Start:
                out(Start_ACK )
                if p():
                    rst(ECST3_T)
                    set(Label_발행완료)
            # 라벨부착 보고
            if Label_Report_A:
                if p():rst(ECST3_T)
                out(Report_A)
            if Report_A and not Report_ACK_A: out(T3_Timming[[11]])
            if Report_ACK_A:
                rst(Label_Report_A)
                if p():
                    set,Label_Confirm_A
                    
            # 라벨 매칭보고
            if Label_Report_M:
                if p():rst(ECST3_T)
                fmov(0, PID_Data, 32)
                fmov(0, Label_Data, 16)
                bmov(PID정보, PID_Data, 8)
                bmov(Serial_ID, Label_Data, 8)
                if ECS테스트:
                    bmov(PID정보, Label_Data, 8)
                out(Report_M)
            if Report_M and not Report_ACK_M: out(T3_Timming[[12]])
            if Report_ACK_M:
                rst(Label_Report_M)
                if p():
                    set,Label_Confirm_M
            # 라벨 완료
            #if Confirm:
            #    if Label_Confirm:set(Confirm_ACK)
            #if f(Confirm):rst(Confirm_ACK)
            if Confirm:
                rst(Label_Report_A)
                rst(Label_Report_M)
                rst(Label_발행완료)
                rst(Label_Confirm_A)
                rst(Label_Confirm_M)
                out(Confirm_ACK)
                mov(ACK_Confirm, ECS_Result)
                if p():
                    set(Label_Confirm)
                    #sub(Cfm_Result,h30, ECS_Result)
                    
    # 표준ECS
    # Label Print 재발행
    class LabelPrint_Re(ECSItemUnit):
        @logic
        def emit_control(self, code):
            if Label_Request:
                out(Request)
            if Request_ACK:
                rst(Label_Request)
                
    #class BuzzerOn(ECSItemUnit):
    #    Request = Variable('BOOL', 'ecsB[B02]')
    #    Req_ACK = Variable('BOOL', 'eqpB[B02]')
        
    #    @logic
    #    def emit_control(self, code):
    #        if Request:
    #            set(라인.Alarm.Display.ECS부저)
    #            out(Req_ACK)
        

    #class BuzzerOff(ECSItemUnit):
    #    Request = Variable('BOOL', 'ecsB[B03]')
    #    Req_ACK = Variable('BOOL', 'eqpB[B03]')
        
    #    @logic
    #    def emit_control(self, code):
    #        if Request:
    #            rst(라인.Alarm.Display.ECS부저)
    #            out(Req_ACK)
    
    #=====================================================
    # 표준ECS.PutInReport
    # PREPRO Data Request (PLC -> ECS)
    #=====================================================
    class PutInReport(ECSItemUnit):
        #PLC
        Report = Variable('BOOL', 'Report[0]')
        Confirm_ACK = Variable('BOOL', 'Confirm_ACK[0]')
        PID_Data = Variable('INT', 'PID_Data[0]')
        Label_Data = Variable('INT', 'Label_Data[0]')
        # ECS
        Report_ACK = Variable('BOOL', 'Report_ACK[0]')
        Confirm = Variable('BOOL', 'Confirm[0]')
        Cfm_Data = Variable('INT', 'Confirm_Data[0]')
        Cfm_Serial = Variable('INT', 'Confirm_Serial[0]')
        
        # ECS 보고
        @logic
        def emit_control(self, code):
            if PutIn_Report:
                if p():
                    rst(PutIn_Confirm)
                    rst(ECST3_T)
                fmov (0, PID_Data, 16)
                fmov (0, Label_Data, 16)
                bmov(PID정보, PID_Data,8)
                bmov(Serial_ID, Label_Data,10)
                out(Report)
            if Report_ACK:
                rst(PutIn_Report)
            if Report and not Confirm: out(T3_Timming[[10]])
            if Confirm:
                if p():
                    set(PutIn_Confirm)
                    mov(Confirm_Data, ECS_Result)
                    mov(Cfm_Serial, ECS_Serial)
                                    
    # BCR or RFID Mode Change Report -> BCR 사용/미사용 모드 보고 (PLC -> ECS)
    class ModeChangeReport(ECSItemUnit):
        Report = Variable('BOOL', 'eqpB[B04]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B04]')
        OpMode = Variable('INT', 'eqpW[W09]')

        @logic
        def emit_control(self, code):
            if p(모드보고) or p(RFID미사용) or f(RFID미사용):
                mov(0, OpMode)
                if RFID미사용:
                    mov(1, OpMode)
                mov(1, OpMode)
                set(Report)
            if Rpt_ACK:
                rst(Report)
            if Report and not Rpt_ACK: out(ModeChange_T3)
            if Report and not Rpt_ACK: out(T3_Timming[[1]])
            
            
    # BCR or RFID Pass Report -> BCR or RFID Pass 시 보고 (PLC -> ECS)
    class BCRPassReport1(ECSItemUnit):
        Report = Variable('BOOL', 'eqpB[B20]')
        Rpt_ACK = Variable('BOOL', 'ecsB[B20]')
        #BCR_Mode = Variable('BOOL', 'eqpW[W09]')

        @logic
        def emit_control(self, code):
            if BCR1_Pass:
                out(Report)
            if Rpt_ACK:
                rst(BCR1_Pass)
                out(BCR1_Pass_ACK)
            #if Report and not Rpt_ACK: out(BCRPass_T3)
            if Report and not Rpt_ACK: out(T3_Timming[[2]])

            #if ECS미사용:
            #    mov (0, BCR_Mode)
            #if not ECS미사용:
            #    mov (1, BCR_Mode)
            #if (ECS미사용 and not BCR1_Pass) or (not ECS미사용 and BCR1_Pass):# or 모드보고:# and not ControlStatusChangeReport.Report):
            #    set(Report)
                
            #if Rpt_ACK:
            #    rst(Report)
            #    if p():
            #        if ECS미사용:
            #            set(BCR1_Pass)
            #        if not ECS미사용:
            #            rst(BCR1_Pass)
                        
            #if Report and not Rpt_ACK: out(BCRPass_T3)
        
    #=================================================================
    # 표준ECS.OnlineState
    # ECS On/Off Line 모드를 보고, ECS 사용/미사용 보고 (PLC -> ECS)
    #=================================================================
    class OnlineState(ECSItemUnit):
        Online = Variable('BOOL', 'Report[0]')
        Offline = Variable('BOOL', 'Report[1]')
        PreviousTransferEnable = Variable('BOOL', 'Report[13]') #HD
        UnitAuto = Variable('BOOL', 'Report[5]')
        UnitRun = Variable('BOOL', 'Report[8]')
        UnitIdle = Variable('BOOL', 'Report[9]')
        UnitDown = Variable('BOOL', 'Report[10]')
        UnitEnable = Variable('BOOL', 'Report[13]')
        UnitOperationMode = Variable('BOOL', 'Report[16]') #H10
        Run = Variable('BOOL', 'Report[16]') #H10
        OperationModeChange = Variable('BOOL', 'Report[61]') #H3D

        @logic
        def emit_control(self, code):
            if not ECS미사용:
                out(Online)
            if ECS미사용:
                out(Offline)
            if 구역.운전:out(UnitAuto)
            if 구역.OM확인 or A_FFC.OM확인 or A_반전이재.OM확인 or A_Fusing.OM확인 or B_FFC.OM확인 or B_반전이재.OM확인 or B_Fusing.OM확인:out(UnitRun)
            if not UnitRun:out,UnitIdle
            #if 구간이상:out,UnitDown
            if Alarm.Display.알람발생 and EMO:out,UnitDown
            #if 구간자동:out, UnitOperationMode
            if true:out,UnitEnable
    
    def emit_main(self, code):
        #code = self.codes.new('data_sbrt')
        target = self.qualname() + '_ecs'
        @inline
        def logic(target):
            Sbrt
            collector(target)
            if true:
                rst(T3_Timeover)
            if T3_Timming != 0 and not ECS미사용:
                out(ECST3_T, ECS_제한시간)
                if ECST3_T:
                    out(T3_Timeover)
            ret()
        with code.target('data_sbrt'):
            logic(target)
#==========================================================
# 로더ECS
#==========================================================
class 로더ECS(ShortnessMixin):
    Sbrt = Variable('POINTER')
    모드보고 = Variable('BOOL', 'id[D0.0]')
    ECS_Online = Variable('BOOL', 'id[D0.1]')
    
    LightAlarm_Req = Variable('BOOL', 'id[D0.2]')
    HeavyAlarm_Req = Variable('BOOL', 'id[D0.3]')
    
    # Divice Command
    Stage_Report = Variable('BOOL', 'id[D0.4]')
    Stage_Confirm = Variable('BOOL', 'id[D0.5]')
    
    Port1_Report = Variable('BOOL', 'id[D0.6]')
    Port1_Confirm = Variable('BOOL', 'id[D0.7]')
    Port1_End_Rpt = Variable('BOOL', 'id[D0.8]')
    Port1_End_Conf = Variable('BOOL', 'id[D0.9]')
    
    CMD_Port_Check = Variable('BOOL', 'id[D1.6]')
    CSTMAP_Port_Check = Variable('BOOL', 'id[D1.7]')
    Process_Port_Check = Variable('BOOL', 'id[D1.8]')
    
    # CSTMAP
    CSTMAP_Confirm = Variable('BOOL', 'id[D1.9]')
    Process_Confirm = Variable('BOOL', 'id[D1.A]')
    CSTMAP_Request = Variable('BOOL', 'id[D1.C]')
    Process_Request = Variable('BOOL', 'id[D1.D]')
    
    # ECS
    ECS_Cmd_Read_Request = Variable('BOOL', 'id[D1.E]')
    PLC_Cmd_Read_Complete = Variable('BOOL', 'id[D1.F]')
    
    Report_Zone = Variable('INT', 'id[R0]')
    
    # PLC Command
    Port_Run = Variable('BOOL', 'id[D2.1]')
    Port_NotExist = Variable('BOOL', 'id[D2.3]')
    Port_Ready = Variable('BOOL', 'id[D2.4]')
    Port_LD_Request = Variable('BOOL', 'id[D2.5]')
    Port_UD_Request = Variable('BOOL', 'id[D2.6]')
    Port_IF_Error = Variable('BOOL', 'id[D2.7]')
    Port_NotUse = Variable('BOOL', 'id[D2.B]')
    Port_UD_Hold = Variable('BOOL', 'id[D2.C]')
    Port_RF_Read = Variable('BOOL', 'id[D2.E]')
    Port_Mapping = Variable('BOOL', 'id[D2.F]')
    Port1_Commad = Variable('INT', 'id[R2]')
    
    # ECS Commad
    ECS_CMD = Variable('INT', 'id[R2]')
    CMD_LD_Request = Variable('BOOL', 'id[R2.0]')
    CMD_UD_Request = Variable('BOOL', 'id[R2.1]')
    CMD_RF_Read_Req = Variable('BOOL', 'id[R2.2]')
    CMD_Mapping = Variable('BOOL', 'id[R2.3]')
    CMD_Manual = Variable('BOOL', 'id[R2.4]')
    CMD_Auto_Req = Variable('BOOL', 'id[R2.5]')
    CMD_Clamp_Req = Variable('BOOL', 'id[R2.6]')
    
    ECS_T3 = Variable('BOOL', 'id[R3.0]')
    Workout_T3 = Variable('BOOL', 'id[R3.1]')
    ModeChange_T3 = Variable('BOOL', 'id[R3.2]')
    BCRPass_T3 = Variable('BOOL', 'id[R3.4]')
    Control_T3 = Variable('BOOL', 'id[R3.5]')
    
    T3_Timeover = Variable('BOOL', 'id[R3.F]')
    T3_Timming = Variable('INT', 'id[D3]')
    Stage_T = Variable('TIMER')
    
    #=========================================================
    # 로더ECS.LinkTest
    #=========================================================
    class LinkTest(ECSItemUnit):
        Request = Variable('BOOL', 'Request[0]')
        Req_ACK = Variable('BOOL', 'Req_ACK[0]')
        @logic
        def emit_control(self, code):
            if not Request and false:
                out(Req_ACK)
                
    #=================================================================
    # 로더ECS.Online
    # ECS On/Off Line 모드를 보고, ECS 사용/미사용 보고 (PLC -> ECS)
    #=================================================================
    class Online(ECSItemUnit):
        Online = Variable('BOOL', 'Report[0]')
        Offline = Variable('BOOL', 'Report[1]')
        Stage = Variable('BOOL', 'Stage[0]')
        Confirm  = Variable('BOOL', 'Confirm[0]')
        @logic
        def emit_control(self, code):
            #if not Stage_Report:
            if ECS미사용:
                out(Offline)
                if p():
                    set(Stage)
                    #set(Stage_Report)
            if not ECS미사용:
                out(Online)
                if p():
                    set(Stage)
                    #set(Stage_Report)
            if Stage:out(Stage_T,10)
            if Stage_T or Confirm:
                rst(Stage)
                
    #=================================================================
    # 로더ECS.OnlineState
    # ECS On/Off Line 모드를 보고, ECS 사용/미사용 보고 (PLC -> ECS)
    #=================================================================
    class OnlineState(ECSItemUnit):
        Online = Variable('BOOL', 'Report[0]')
        Offline = Variable('BOOL', 'Report[1]')
        #PreviousTransferEnable = Variable('BOOL', 'Report[13]') #HD
        UnitAuto = Variable('BOOL', 'Report[5]')
        UnitRun = Variable('BOOL', 'Report[8]')
        UnitIdle = Variable('BOOL', 'Report[9]')
        UnitDown = Variable('BOOL', 'Report[10]')
        UnitEnable = Variable('BOOL', 'Report[13]')
        UnitOperationMode = Variable('BOOL', 'Report[16]') #H10
        Run = Variable('BOOL', 'Report[16]') #H10
        OperationModeChange = Variable('BOOL', 'Report[61]') #H3D
        @logic
        def emit_control(self, code):
            if not ECS미사용:
                out(Online)
            if ECS미사용:
                out(Offline)
            if 구역.운전:out(UnitAuto)
            if not 구간배출확인 :out(UnitRun)
            if not UnitRun:out,UnitIdle
            #if 구간이상:out,UnitDown
            if Alarm.Display.알람발생 and EMO:out,UnitDown
            if 구간자동:out, UnitOperationMode
            if true:out,UnitEnable
                
    #===============================================
    # 로더ECS.UnitStatusReport
    # 설비 Run/Idle/Down 보고
    #===============================================
    class UnitStatusReport(ECSItemUnit):
        Run = Variable('BOOL', 'Report[0]') # 제품 있을 시
        Idle = Variable('BOOL', 'Report[1]')
        Down = Variable('BOOL', 'Report[2]')
        @logic
        def emit_control(self, code):
            #if Alarm.알람발생:out(Down)
            if 구간이상:out(Down)
            if not 구간이상:
                if Port제품있음:out(Run)
                if not Port제품있음:out(Idle)
    #===============================================
    # 로더ECS.PortStateReport
    # 설비 Port 상태보고
    #===============================================
    class PortStateReport(ECSItemUnit):
        # PLC
        Auto = Variable('BOOL', 'Report_Data[0]') # 항시 On
        Run = Variable('BOOL', 'Report_Data[1]') # 제품있을 시
        Down = Variable('BOOL', 'Report_Data[2]') # 알람발생 시
        Not_Exist = Variable('BOOL', 'Report_Data[3]') # 제품 없을 시
        CR = Variable('BOOL', 'Report_Data[4]') # CST Ready 제품 있고 Clamp
        CLR = Variable('BOOL', 'Report_Data[5]') # CST Load Request
        CUR = Variable('BOOL', 'Report_Data[6]') # CST UnLoad Request
        
        # 하기 내역 미사용
        SIE = Variable('BOOL', 'Report_Data[7]') # STK I/F Error - 미사용
        ASD = Variable('BOOL', 'Report_Data[8]') # Area Sensor Detection 에러리어 센서 감지 - 미사용
        MAE = Variable('BOOL', 'Report_Data[9]') # Mapping Unit Action Error 매핑 유닛 동작 중 Error - 
        PGE = Variable('BOOL', 'Report_Data[10]') # Port Glass Exist 포트에 글라스 감지
        PNU = Variable('BOOL', 'Report_Data[11]') # Port Not Use 포트 미사용
        CUH = Variable('BOOL', 'Report_Data[12]') # CST Unload Hold 카세트 내부 반송 중
        
        #Commad_Code = Variable('INT', 'Commad_Code[0]')
        # ECS
        #PLT_ID = Variable('INT', 'PLT_ID[0]')
        
        @logic
        def emit_control(self, code):
            #if 구역.운전 and 구간자동:out(Auto)
            if 구간자동 or ECS테스트:out(Auto)
            if Port_Run:out(Run)
            if 구간이상:out(Down)
            if Port_NotExist:out(Not_Exist)
            if Port_Ready:out,CR
            if Port_LD_Request:out,CLR
            if Port_UD_Request:out,CUR
            if Port_IF_Error:out,SIE
            if Port_NotUse:out,PNU
            if Port_UD_Hold:out,CUH
            
            #if true:bmov(BCR.BCRDARA, PLT_ID,4)
                
    #===============================================
    # 로더ECS.DeviceCommand
    # Aging DeviceCommand/CSTMAP
    #===============================================
    class DeviceCommand(ECSItemUnit):
        # PLC
        Link_Req = Variable('BOOL', 'Report[0]')
        Change = Variable('BOOL', 'Report[1]')
        Read_Complete = Variable('BOOL', 'Report[2]')
        End_Req = Variable('BOOL', 'Report[3]')
        Process_End = Variable('BOOL', 'Process_End[0]')
        
        CSTMAP_End = Variable('BOOL', 'CSTMAP_End[0]')
        
        End_Code = Variable('INT', 'End_Code[0]')
        End_Port = Variable('INT', 'End_Code[1]')
        End_CST = Variable('INT', 'End_Code[2]')
        
        PLT_ID = Variable('INT', 'PLT_ID[0]',4)
        
        # ECS
        Link = Variable('BOOL', 'Request[0]')
        Change_Conf = Variable('BOOL', 'Request[1]')
        Read_Req = Variable('BOOL', 'Request[2]')
        End_Confirm = Variable('BOOL', 'Request[3]')
        Process_Start = Variable('BOOL', 'Process_Start[0]')
        
        CMD_Code = Variable('INT', 'Command_Code[0]')
        CMD_Port = Variable('INT', 'Command_Code[1]')
        CMD_CST = Variable('INT', 'Command_Code[2]')
        
        CSTMAP_Send = Variable('BOOL', 'Send[0]')
        #CSTMAP_Code = Variable('INT', 'CSTMAP_Data[0]')
        Process_Port = Variable('INT', 'Process_Port[0]')
        CSTMAP_Port = Variable('INT', 'CSTMAP_Port[0]')
        SLOT = Variable('INT', 'CSTMAP_Port[1]')
        
        
        PLT_1 = Variable('INT', 'CSTMAP_Data[16]') # H10
        공정_1 = Variable('INT', 'CSTMAP_Data[23]') # H17
        PID_1 = Variable('INT', 'CSTMAP_Data[24]') # H18
        
        PLT_2 = Variable('INT', 'CSTMAP_Data[32]') # H20
        공정_2 = Variable('INT', 'CSTMAP_Data[33]') # H27
        PID_2 = Variable('INT', 'CSTMAP_Data[40]') # H28
        
        PLT_3 = Variable('INT', 'CSTMAP_Data[48]') # H30
        공정_3 = Variable('INT', 'CSTMAP_Data[55]') # H37
        PID_3 = Variable('INT', 'CSTMAP_Data[56]') # H38
        
        PLT_4 = Variable('INT', 'CSTMAP_Data[64]') # H40
        공정_4 = Variable('INT', 'CSTMAP_Data[65]') # H47
        PID_4 = Variable('INT', 'CSTMAP_Data[72]') # H48
        
        PLT_5 = Variable('INT', 'CSTMAP_Data[80]') # H50
        공정_5 = Variable('INT', 'CSTMAP_Data[87]') # H57
        PID_5 = Variable('INT', 'CSTMAP_Data[88]') # H58
        
        PLT_6 = Variable('INT', 'CSTMAP_Data[96]') # H60
        공정_6 = Variable('INT', 'CSTMAP_Data[103]') # H17
        PID_6 = Variable('INT', 'CSTMAP_Data[104]') # H68
        
        PLT_7 = Variable('INT', 'CSTMAP_Data[112]') # H70
        공정_7 = Variable('INT', 'CSTMAP_Data[119]') # H77
        PID_7 = Variable('INT', 'CSTMAP_Data[120]') # H78
        
        PLT_8 = Variable('INT', 'CSTMAP_Data[128]') # H80
        공정_8 = Variable('INT', 'CSTMAP_Data[135]') # H87
        PID_8 = Variable('INT', 'CSTMAP_Data[136]') # H88
        
        # ECS 보고
        @logic
        def emit_control(self, code):
            # Device Control Command
            if CMD_Port == 포트번호:out,CMD_Port_Check
            #if p(Port1_End_Rpt):
            #    fmov(0, PLT_ID,4)
            
            # ECS 명령읽기
            if Read_Req and CMD_Port == 포트번호:
                out(ECS_Cmd_Read_Request)
                if p():
                    rst(Port1_End_Conf)
                    rst(ECS_CMD)
                    bmov(CMD_Code, PLC_Port_CmdCode,3)
            if PLC_Cmd_Read_Complete and CMD_Port == 포트번호:
                if Read_Req:
                    set(Read_Complete)
                if not Read_Req:
                    rst(Read_Complete)
                    
            # 보고에 대한 내역을 확인
            if PLC_Port_CmdCode == 1:set,CMD_LD_Request
            if PLC_Port_CmdCode == 2:set,CMD_UD_Request
            if PLC_Port_CmdCode == 3:set,CMD_RF_Read_Req
            if PLC_Port_CmdCode == 4:set,CMD_Mapping
            if PLC_Port_CmdCode == 7:set,CMD_Clamp_Req
            
            # 보고응답 요청
            if Port1_End_Rpt:# and CMD_Port == 포트번호:
                if p():
                    set(End_Req)
                if Port_LD_Request:
                    mov(1, PLC_Port_CmdCode)
                bmov(PLC_Port_CmdCode,End_Code,3)
                bmov(PLC_Port_PLT,PLT_ID,4)

            # End 보고에 대한 응답
            if End_Confirm:
                if CMD_Port == 포트번호:# or End_Port == 포트번호:
                    rst(End_Req)
                    rst(Port1_End_Rpt)
                    set(Port1_End_Conf)
                    
            ## 맵 확인
            ';ECS 데이터 확인'
            # 카세트 데이터는 1단 정보가 위에서 부터 내려옴 즉 슬롯 수량 마지막이 1단
            # 슬롯 수량 8 이면 8번지 데이터가 1단 데이터
            if p(CSTMAP_Send) and CSTMAP_Port == 포트번호:
                fmov(0,RFID_PLT,250)
                #rst(CSTMAP_Receive)
            if true:
                rst(Z0)
                rst(Z1)
                sub(SLOT, 1, DummyWord00)
                mul,DummyWord00, 16,Z0
               # mul,DummyWord00, 24,Z1
               
            # 슬롯 수량만큼 확인
            'FOR',SLOT
            # 8단 지정으로 변경
            #'FOR',8
            #if CSTMAP_Confirm and CMD_Port_Check and SLOT > 0:
            if CSTMAP_Send and CMD_Port_Check and SLOT > 0:
               bmov(PLT_1[Z0], RFID_PLT[Z1],4)
               bmov(PID_1[Z0], RFID_PID[Z1],8)
            if true:
                sub(Z0,16,z0)
                add(Z1,24,z1)
            next()
            # 데이터 확인 후 완료 보고를 보낸다.
            if CSTMAP_Send and CSTMAP_Port == 포트번호:
                mov(CSTMAP_Port, PLC_CSTMAP_Port)
                
            if not CSTMAP_Send and CSTMAP_Port == 포트번호 and CSTMAP_Confirm:
                rst(CSTMAP_End)
            if CSTMAP_Send and CSTMAP_Port == 포트번호 and SLOT > 0 and ECS데이터받기:
                set(CSTMAP_End)
                set(CSTMAP_Confirm)
                    
            ';ECS Process Start'
            # 배출가능을 ECS 로 부터 받는다.
            if Process_Port == 포트번호:
                if not Process_Start and Process_Confirm:
                    rst(Process_End)
                if Process_Start and ECS배출대기:
                    set(Process_Confirm)
                    set(Process_End)
                    
    #===============================================
    # 로더ECS.DeviceCommand_UD
    # Aging DeviceCommand/CSTMAP
    #===============================================
    class DeviceCommand_UD(ECSItemUnit):
        # PLC
        Link_Req = Variable('BOOL', 'Report[0]')
        Change = Variable('BOOL', 'Report[1]')
        Read_Complete = Variable('BOOL', 'Report[2]')
        End_Req = Variable('BOOL', 'Report[3]')
        
        End_Code = Variable('INT', 'End_Code[0]')
        End_Port = Variable('INT', 'End_Code[1]')
        End_CST = Variable('INT', 'End_Code[2]')
        
        PLT_ID = Variable('INT', 'PLT_ID[0]')
        
        # ECS
        Link = Variable('BOOL', 'Request[0]')
        Change_Conf = Variable('BOOL', 'Request[1]')
        Read_Req = Variable('BOOL', 'Request[2]')
        End_Confirm = Variable('BOOL', 'Request[3]')
        
        CMD_Code = Variable('INT', 'Command_Code[0]')
        CMD_Port = Variable('INT', 'Command_Code[1]')
        CMD_CST = Variable('INT', 'Command_Code[2]')
        
        # ECS 보고
        @logic
        def emit_control(self, code):
            # Device Control Command
            if CMD_Port == 포트번호:out,CMD_Port_Check
            #if p(Port1_End_Rpt):
            #    fmov(0, PLT_ID,4)
            
            if Read_Req and CMD_Port == 포트번호:
                set(Read_Complete)
                if p():
                    rst(Port1_End_Conf)
                    rst(ECS_CMD)
                    bmov(CMD_Code, PLC_Port_CmdCode,3)
                    
            # 보고에 대한 내역을 확인
            if PLC_Port_CmdCode == 1:set,CMD_LD_Request
            if PLC_Port_CmdCode == 2:set,CMD_UD_Request
            if PLC_Port_CmdCode == 3:set,CMD_RF_Read_Req
            if PLC_Port_CmdCode == 4:set,CMD_Mapping
            if PLC_Port_CmdCode == 7:set,CMD_Clamp_Req
                        
            if f(Read_Req) and CMD_Port == 포트번호:rst(Read_Complete)
            
            # 보고응답 요청
            if Port1_End_Rpt:
                if p():
                    set(End_Req)
                bmov(PLC_Port_CmdCode,End_Code,3)
                bmov(PLC_Port_PLT,PLT_ID,4)
                    
            # End 보고에 대한 응답
            if End_Confirm:
                if CMD_Port == 포트번호 or End_Port == 포트번호:
                    rst(End_Req)
                    rst(Port1_End_Rpt)
                    set(Port1_End_Conf)
                
                    
    #=====================================================
    # 로더ECS.ControlStatusChangeReport (PLC -> ECS)
    #=====================================================
    # ECS On/Off Line 모드를 보고, ECS 사용/미사용 보고 (ECS -> PLC)
    class ControlStatusChangeReport(ECSItemUnit):
        # PLC
        Link_Req = Variable('BOOL', 'Report[0]')
        Change = Variable('BOOL', 'Report[1]')
        Read = Variable('BOOL', 'Report[2]')
        End = Variable('BOOL', 'Report[3]')
        
        End_Code = Variable('INT', 'End_Code[0]')
        End_Port = Variable('INT', 'End_Code[1]')
        
        # ECS
        Link = Variable('BOOL', 'Request[0]')
        Change_Conf = Variable('BOOL', 'Request[1]')
        Read_Req = Variable('BOOL', 'Request[2]')
        End_Conf = Variable('BOOL', 'Request[3]')
        
        ECS_GLSCode = Variable('INT', 'Command_Code[0]')
        ECS_Port = Variable('INT', 'Command_Code[1]')
        
        @logic
        def emit_control(self, code):
            if Stage_Report and not Change_Conf:out(Change)
        
            #if not Stage_Report and not Port1_Report and not Port2_Report and not Port1_End_Rpt and not Port2_End_Rpt:mov(0, Report_Zone)
            #if Report_Zone == 0:
            #    if p():rst(Change)
            #    if Stage_Report and not Port1_Report and not Port2_Report and not Port1_End_Rpt and not Port2_End_Rpt:mov(1, Report_Zone)
            #    if not Stage_Report and Port1_Report and not Port2_Report and not Port1_End_Rpt and not Port2_End_Rpt:mov(2, Report_Zone)
            #    if not Stage_Report and not Port1_Report and Port2_Report and not Port1_End_Rpt and not Port2_End_Rpt:mov(3, Report_Zone)
            #    if not Stage_Report and not Port1_Report and not Port2_Report and Port1_End_Rpt and not Port2_End_Rpt:mov(4, Report_Zone)
            #    if not Stage_Report and not Port1_Report and not Port2_Report and not Port1_End_Rpt and Port2_End_Rpt:mov(5, Report_Zone)
            #    
            #if Report_Zone != 0:
            #    set(Change)
            #if Change_Conf:
            #    if Report_Zone == 1:
            #        RST(Stage_Report)
            #        if p():
            #            set(Stage_Confirm)
            #    if Report_Zone == 2:
            #        RST(Port1_Report)
            #        if p():
            #            set(Port1_Confirm)
            #    if Report_Zone == 3:
            #        RST(Port2_Report)
            #        if p():
            #            set(Port2_Confirm)
            #    rst(Report_Zone)
              
           
    def emit_main(self, code):
        #code = self.codes.new('data_sbrt')
        target = self.qualname() + '_ecs'
        @inline
        def logic(target):
            Sbrt
            collector(target)
            if true:
                rst(T3_Timeover)
            if T3_Timming != 0 and not ECS미사용:
                out(ECST3_T, ECS_제한시간)
                if ECST3_T:
                    out(T3_Timeover)
            ret()
        with code.target('data_sbrt'):
            logic(target)
