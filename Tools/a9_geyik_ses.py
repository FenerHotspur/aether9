"""Geyiğin toynağı: gerçek tahta ve taş darbe kayıtları (Kenney, CC0), iki yarım toynak 9-16 ms arayla basar. Beş çekim. -> Florida/Doga/ses/SW_GY_Toynak_N.wav   python3 Tools/a9_geyik_ses.py"""
import os,runpy,io,contextlib,numpy as np
H=os.path.dirname(os.path.abspath(__file__));s=open(H+'/a9_ck_mekanik_ses.py',encoding='utf-8').read();__file__=H+'/a9_ck_mekanik_ses.py';exec(s[:s.index('# --- vurmal')]);O=H+'/../Kaynak_Varliklar/Florida/Doga/ses/SW_GY_'
for c in range(5):
    p=(1.,1.08,.93,1.03,.97)[c];g=(.009,.013,.011,.016,.010)[c]
    yaz('Toynak_%d'%(c+1),oda(kat(.30,(0,1.,lp(oku(WO('light',c),1.05*p,0,.10),3800)),(g,.62,lp(oku(WO('medium',c+1),1.25*p,0,.10),3000)),(0,.35,alt(.10,120,70)),(.004,.10,bp(oku(ME('light',c),1.2*p,0,.03),2500,8000))),.05,.12),.6)
