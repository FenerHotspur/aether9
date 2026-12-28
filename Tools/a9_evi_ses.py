# Evi Alia: sesi C (sahip, 28 Aralık 2026 16:05).   python3 Tools/a9_evi_ses.py   Örnekleri /tmp altına yazar
import re,os
p='/home/claude/aether9/Tools/a9_ak_ses.py';t=open(p,encoding='utf-8').read();exec(t[:t.index('S=dict(Gunaydin')].replace("os.makedirs(K0,exist_ok=True)",""));j=t.index('def soyle');exec(t[j:t.index('KES=dict')])
KIM=dict(A=(v('af_nicole')*.35+v('af_sarah')*.65,.88),B=(v('bf_emma')*.6+v('af_kore')*.4,.92),C=(v('af_aoede')*.55+v('bf_isabella')*.45,.90))
M="Good morning. You are late, but it is in one piece. ... Do not move it yet. ... Zero, point, three, two. ... Did something happen on the road?"
for k in KIM:
    x=yol(soyle(k,M),'d');x=x/np.abs(x).max()*.8;wavfile.write('/tmp/evi_%s.wav'%k,SR,(x*32767).astype('int16'));print(k,round(len(x)/SR,1));os.system('ffmpeg -y -loglevel error -i /tmp/evi_%s.wav -b:a 160k /mnt/user-data/outputs/a9/Evi_ses_%s.mp3'%(k,k))
