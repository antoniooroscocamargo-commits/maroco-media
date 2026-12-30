import re,difflib,sherpa_onnx,glob,wave,json,numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig
L=[("¿Por qué se desprenden las piezas a mitad de la impresión?",None),
("A veces, la culpa no es del láser: es de la base.",None),
("Si quedan restos o desniveles, la capa de polvo sale dispareja.",None),
("Donde sobra polvo, el láser no funde hasta el fondo,",None),
("y la pieza pierde agarre.",None),
("La solución es rectificar la base en el torno,",None),
("hasta dejarla lisa y pareja.",None),
("Así, la capa sale uniforme y la pieza queda firme.",None),
("Este es nuestro torno, trabajando.",None),
("Una buena impresión empieza en la base.",None),
("MAROCO Importaciones.","Maroco Importaciones. Tecnología dental, elegida por un técnico.")]
v=PiperVoice.load(glob.glob('voz/vits-piper-es_MX-claude-high/*/*.onnx')[0]);SR=22050
D='asr/sherpa-onnx-whisper-small/small-'
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',tokens=D+'tokens.txt',language='es',num_threads=2)
t=.15;out=[np.zeros(int(.15*SR))];T=[]
for i,(c,s) in enumerate(L):
    best=(-1,None,'')
    for n in range(10):
        f=f'v2/{i:02d}.wav'
        with wave.open(f,'wb') as w: v.synthesize_wav(s or c,w,syn_config=SynthesisConfig(length_scale=.95,noise_scale=.6,noise_w_scale=.6))
        with wave.open(f) as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
        st=rec.create_stream();st.accept_waveform(SR,a.astype(np.float32));rec.decode_stream(st);h=st.result.text.strip()
        N=lambda z:re.sub('[^a-záéíóúñü ]','',z.lower()).replace('marocco','maroco')
        q=difflib.SequenceMatcher(None,N(h),N(s or c)).ratio()
        if q>best[0]: best=(q,a,h)
        if q>.995: break
    a=best[1];print(round(best[0],3),best[2])
    k=np.where(np.abs(a)>.015)[0];a=a[max(0,k[0]-300):k[-1]+900]
    T.append(dict(c=c,a=round(t,3),b=round(t+len(a)/SR,3)))
    g={3:.1,5:.1,9:.4}.get(i,.24); out+=[a,np.zeros(int(g*SR))]; t+=len(a)/SR+int(g*SR)/SR
x=np.concatenate(out)
with wave.open('voz.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x/np.abs(x).max()*.95*32767).astype(np.int16).tobytes())
json.dump(T,open('t.json','w'),ensure_ascii=False)
for q in T: print(q)
