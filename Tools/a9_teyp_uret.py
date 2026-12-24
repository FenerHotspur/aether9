# Mars gemisindeki teyp: gemiyi kuranların beş kısa bandı. Ses: Kokoro-82M (Apache-2.0), yerelde. Bant: dar frekans, hafif hız salınımı, tıslama, düğme sesi.
#   python3 Tools/a9_teyp_uret.py      -> Kaynak_Varliklar/08_Ses/Teyp/SW_A9_TB_1..5.wav      Metinler A9ItvLoose.cpp ile aynıdır.
import os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import butter, sosfilt
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/08_Ses/Teyp/'; os.makedirs(K, exist_ok=True)
k = Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx', '/home/claude/tts/voices-v1.0.bin'); SR = 24000; g = np.random.default_rng(4)
L = [('bm_george', "Assembly crew, tape one. We closed the last ring today. Nobody cheered. We just looked at it for a while."),
     ('af_sarah', "A note for whoever flies her. The left galley window creaks at sunrise. It is only the frame, warming up. It scared us too."),
     ('am_onyx', "My daughter asked me what Mars smells like. I said rust. I hope somebody on this ship finds out, and tells her."),
     ('bf_emma', "We wrote our names behind panel four. Please don't look for them. Just know that they are there."),
     ('bm_george', "Last tape. The air is yours now. Keep the plants alive. And be kind to each other after dinner. That is when it gets hard.")]
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'bandpass', fs=SR, output='sos'), x)
def tik(d=.03, f=900): t = np.arange(int(SR*d))/SR; return bp(g.standard_normal(len(t)), f*.6, f*2.4)*np.exp(-t*160)
for i, (v, t) in enumerate(L, 1):
    s, _ = k.create(t, voice=v, speed=.96, lang='en-us'); s = s.astype(float); s /= np.abs(s).max()
    s = np.r_[np.zeros(int(.55*SR)), s, np.zeros(int(.7*SR))]; n = np.arange(len(s))/SR
    w = np.arange(len(s))+SR*(.0011*np.sin(2*np.pi*.9*n)+.00016*np.sin(2*np.pi*7.3*n)); s = np.interp(w, np.arange(len(s)), s)      # hız salınımı
    y = np.tanh(1.7*bp(s, 150, 5600))*.8+.011*bp(g.standard_normal(len(s)), 900, 8000)
    a = min(len(y), int(.35*SR)); y[:a] *= np.linspace(0, 1, a)
    c = tik()*1.2; y[:len(c)] += c; c = tik(.04, 700)*1.4; y[-len(c)-900:-900] += c; y *= .78/np.abs(y).max()
    sf.write(K+'SW_A9_TB_%d.wav' % i, y, SR, subtype='PCM_16'); print(i, round(len(y)/SR, 1))
