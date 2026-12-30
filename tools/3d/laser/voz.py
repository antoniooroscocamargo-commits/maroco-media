import re,difflib,sherpa_onnx,glob,wave,json,numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig
L=[("¿Cómo un láser convierte polvo en una corona dental?",None),
("Todo empieza con polvo de cromo cobalto, más fino que la arena.",None),
("La máquina extiende una capa más delgada que un cabello.",None),
("El láser dibuja la forma de cada corona,",None),
("y funde el polvo en un instante.",None),
("Baja la plataforma, llega otra capa, y el láser vuelve a pasar.",None),
("Cientos de capas después, se retira el polvo y aparecen las piezas.",None),
("Sin encerar, sin revestir y sin colar.","Sin encerar, sin revestir, y sin colar."),
("Y esto ya no es animación: son trabajos reales, impresos por MAROCO.","Y esto ya no es animación: son trabajos reales, impresos por Maroco."),
("Lleva la impresión láser a tu laboratorio.",None),
("MAROCO Importaciones.","Maroco Importaciones. Tecnología dental, elegida por un técnico.")]
v=PiperVoice.load(glob.glob('voz/vits-piper-es_MX-claude-high/*/*.onnx')[0]);SR=22050
D='asr/sherpa-onnx-whisper-small/small-'
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',tokens=D+'tokens.txt',language='es',num_threads=2)
t=.15;out=[np.zeros(int(.15*SR))];T=[]
for i,(c,s) in enumerate(L):
    best=(-1,None,'')
    for n in range(10):
        f=f'v2/{i:02d}.wav'
        with wave.open(f,'wb') as w: v.synthesize_wav(s or c,w,syn_config=SynthesisConfig(length_scale=.98,noise_scale=.6,noise_w_scale=.6))
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
        st=rec.create_stream();st.accept_waveform(SR,a.astype(np.float32));rec.decode_stream(st);h=st.result.text.strip()
        N=lambda z:re.sub('[^a-záéíóúñü ]','',z.lower()).replace('marocco','maroco')
        q=difflib.SequenceMatcher(None,N(h),N(s or c)).ratio()
        if q>best[0]: best=(q,a,h)
        if q>.995: break
    a=best[1];print(round(best[0],3),best[2])
    k=np.where(np.abs(a)>.015)[0];a=a[max(0,k[0]-300):k[-1]+900]
    T.append(dict(c=c,a=round(t,3),b=round(t+len(a)/SR,3)))
    g={3:.1,9:.45}.get(i,.28); out+=[a,np.zeros(int(g*SR))]; t+=len(a)/SR+int(g*SR)/SR
x=np.concatenate(out)
with wave.open('voz.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x/np.abs(x).max()*.95*32767).astype(np.int16).tobytes())
json.dump(T,open('t.json','w'),ensure_ascii=False)
for q in T: print(q)
