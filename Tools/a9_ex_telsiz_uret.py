# Sefer (Expedition) telsiz konuşmaları. Ses: Kokoro-82M (Apache-2.0), işleme Tools/a9_er_telsiz_uret.py ile aynı.
#   python3 Tools/a9_ex_telsiz_uret.py            metinler ayrıca Kaynak_Varliklar/Expedition/telsiz.json'a yazılır
import os, re, json
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA)
L = {
 'EX_Welcome': "Good morning, Aether nine. Weather is clear, and the vehicle is ready. Let's wake her up.",
 'EX_PreCrew': "Copy, Houston. Starting the checklist.",
 'EX_Checks': "Your board is green, nine. All stations report go for launch.",
 'EX_Count': "Ten. Nine. Eight. Ignition sequence start. Six. Five. Four. Three. Two. One. Zero. Lift off! We have a lift off.",
 'EX_Tower': "Tower clear. Houston has you, nine.",
 'EX_MaxQ': "Coming up on maximum pressure. She'll shake a little.",
 'EX_Stage1': "First stage is spent. Stand by for staging.",
 'EX_StageCrew': "Good staging. Second stage is lit.",
 'EX_Stage2': "Second stage away. Third stage looks good.",
 'EX_Pitch': "Nine, you're off the line. Follow the arrow.",
 'EX_Orbit': "Shutdown. Aether nine, you are in orbit.",
 'EX_OrbitCrew': "Roger, Houston. The view is something else.",
 'EX_TliGo': "Aether nine, Houston. You are go for the Moon.",
 'EX_TliBurn': "Ignition confirmed. Thrust is good.",
 'EX_TliCut': "Good burn, nine. You are on your way to the Moon.",
 'EX_BusTrip': "Nine, we show main bus B off line. Reset the breaker when you can.",
 'EX_BusOk': "Bus B is back. Nice work.",
 'EX_BusGround': "We reset bus B from the ground, nine. Watch your batteries.",
 'EX_Mcc': "Nine, your path is off by a hair. We need a small correction burn.",
 'EX_MccOk': "That's it. You are right down the middle.",
 'EX_LoiGo': "You are go for lunar orbit. You'll burn behind the Moon, out of contact. See you on the other side.",
 'EX_LoiCrew': "Ignition. We're on our own now.",
 'EX_LoiOk': "Aether nine, Houston. We have your signal. Good orbit!",
 'EX_Undock': "You are go for undocking, nine. The Moon is yours.",
 'EX_Eva': "Nine, you're go for the surface. Watch your footing on the ladder.",
 'EX_EvaCrew': "I'm on the surface. It's fine powder. My boots leave clear prints.",
 'EX_Sample': "Good sample. The geologists are smiling.",
 'EX_Station': "We have a signal from your station. All instruments are talking.",
 'EX_Seismo': "Seismometer is live. We can see your footsteps on the trace.",
 'EX_Flag': "We see it, nine. That's a fine picture.",
 'EX_Inspect': "Copy your inspection. The lander looks healthy from here.",
 'EX_Oxygen': "Nine, watch your oxygen. Start back to the lander.",
 'EX_OxygenLow': "Oxygen is critical, nine. Get inside now!",
 'EX_EvaDone': "Hatch closed. Good work out there.",
 'EX_AscentGo': "You are go for lift off from the Moon.",
 'EX_AscentCrew': "Engine arm. Ascent. Proceed. We're off!",
 'EX_AscentOk': "Shutdown. You are in orbit, nine. The command ship is waiting.",
 'EX_Range': "Closing nicely. Keep her slow and centered.",
 'EX_Fast': "Too fast, nine. Slow down.",
 'EX_Docked': "Capture! Good docking. Welcome back aboard.",
 'EX_TeiGo': "Aether nine, you are go for the burn that brings you home.",
 'EX_TeiOk': "Good burn. You are coming home, nine.",
 'EX_Vent': "Nine, venting has pushed you off the corridor. Trim your entry angle.",
 'EX_VentOk': "Entry angle looks good. The corridor is yours.",
 'EX_CommCrew': "Houston, you're breaking up. Houston, do you read?",
 'EX_CommOk': "There you are, nine. We lost you for a while. Reading you loud and clear.",
 'EX_Lost': "Aether nine, Houston. We've lost your data. Nine, please respond.",
}
def yaz(): 
    os.makedirs(KOK+'/Kaynak_Varliklar/Expedition', exist_ok=True)
    json.dump({k: v.replace('nine', '9') if v.startswith('Aether nine') else v for k, v in L.items()}, open(KOK+'/Kaynak_Varliklar/Expedition/telsiz.json', 'w'), indent=1)
if __name__ == '__main__':
    yaz(); s = open(BURA+'/a9_er_telsiz_uret.py', encoding='utf-8').read()
    s = re.sub(r"L=\{.*?\n\}\n", "", s, flags=re.S).replace("a9/er/telsiz", "a9/ex/telsiz").replace("n=='ER_Heli'", "False")
    exec(s)
