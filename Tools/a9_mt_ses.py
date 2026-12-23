# Yer titreşimi: göktaşı çarpmasından sonra bota gelen çok alçak uğultu. Sentez; tamamı bu projede üretildi.
import numpy as np, wave, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/08_Ses/Expedition/'; SR = 48000; r = np.random.default_rng(1969); n = SR*11; t = np.arange(n)/SR
F = np.fft.rfft(r.normal(0, 1, n)); f = np.fft.rfftfreq(n, 1/SR); F *= np.exp(-((f-38)/17)**2)+.35*np.exp(-((f-74)/16)**2); x = np.fft.irfft(F, n)
# Ay'da titreşim yavaş büyür, uzun sürer.
x *= (1-np.exp(-t/1.1))*np.exp(-t/3.2)*np.clip((11-t)/2, 0, 1)*(1+.35*np.sin(2*np.pi*.9*t+1)); x = x/np.abs(x).max()*.8
w = wave.open(P+'SW_EX_YerTitresimi.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
