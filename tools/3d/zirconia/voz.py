import glob,wave,json,numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig
Z="[[ siɾkˈoniˌa ]]"
L=[("¿Por qué la zirconia es tan difícil de romper?",f"¿Por qué la {Z} es tan difícil de romper?"),
("Cuando la fresas, es blanda y porosa, casi como una tiza.",None),
("En el horno, a unos 1500 grados, sus granos se unen,","En el horno, a unos mil quinientos grados, sus granos se unen,"),
("y la corona se encoge entre un 20 y un 25 por ciento.","y la corona se encoge entre un veinte y un veinticinco por ciento."),
("Pero su verdadero secreto está adentro.",None),
("Está hecha de millones de cristales diminutos, muy apretados.",None),
("Si una fisura quiere avanzar, los cristales de la punta reaccionan:",None),
("cambian de forma y crecen.",None),
("Al crecer, aprietan la fisura y la frenan.",None),
("Es como una puerta de madera que se hincha y se traba en el marco.",None),
("Por eso la zirconia aguanta donde más se muerde: en las muelas.",f"Por eso la {Z} aguanta donde más se muerde: en las muelas."),
("Blanda para fresar. Durísima para morder.",None),
("MAROCO Importaciones. Tecnología dental, elegida por un técnico.","Maroco Importaciones. Tecnología dental, elegida por un técnico.")]
v=PiperVoice.load(glob.glob('voz/vits-piper-es_MX-claude-high/*/*.onnx')[0]);SR=22050
t=.15;out=[np.zeros(int(.15*SR))];T=[]
for i,(c,s) in enumerate(L):
    f=f'v2/{i:02d}.wav'
    with wave.open(f,'wb') as w: v.synthesize_wav(s or c,w,syn_config=SynthesisConfig(length_scale=.98,noise_scale=.6,noise_w_scale=.6))
    with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
    k=np.where(np.abs(a)>.015)[0];a=a[max(0,k[0]-300):k[-1]+900]
    T.append(dict(c=c,a=round(t,3),b=round(t+len(a)/SR,3)))
    g={2:.12,6:.12,11:.45}.get(i,.28); out+=[a,np.zeros(int(g*SR))]; t+=len(a)/SR+int(g*SR)/SR
x=np.concatenate(out)
with wave.open('voz.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x/np.abs(x).max()*.95*32767).astype(np.int16).tobytes())
json.dump(T,open('t.json','w'),ensure_ascii=False)
for q in T: print(q)
