import numpy as np,wave,json,subprocess
subprocess.run(['python3','music.py','mus.wav','49.2'],check=True)
SR=44100;N=int(49.0*SR);T=json.load(open('t.json'));rng=np.random.default_rng(3)
def rd(f):
    w=wave.open(f);x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768;x=x.reshape(-1,w.getnchannels())[:,0];
    if w.getframerate()!=SR:x=np.interp(np.arange(int(len(x)*SR/w.getframerate()))*w.getframerate()/SR,np.arange(len(x)),x)
    y=np.zeros(N);y[:min(N,len(x))]=x[:N];return y
v,m=rd('voz.wav'),rd('mus.wav');fx=np.zeros(N)
def put(s,t):i=int(t*SR);j=min(N,i+len(s));fx[i:j]+=s[:j-i]
tt=lambda d:np.arange(int(d*SR))/SR
def clink(k):x=tt(.7);return k*sum(np.sin(2*np.pi*f*x)*np.exp(-x*d)*a for f,d,a in[(2350,9,.3),(3710,13,.2),(5230,18,.12),(180,30,.6)])
def woosh():x=tt(.45);n=np.convolve(rng.standard_normal(len(x)),np.ones(14)/14,'same');return .5*n*np.exp(-((x-.2)/.09)**2)
def thud(k=1):x=tt(.4);return k*(np.sin(2*np.pi*(55+70*np.exp(-x*25))*x)*np.exp(-x*11)+.15*rng.standard_normal(len(x))*np.exp(-x*60))
for q,k in((.95,.55),(1.95,.4),(2.75,.25)):put(clink(k),q)
a=[l['a']-.1 for l in T]
for i in(1,2,3,4,5,9,10,11,12):put(woosh(),a[i]-.2)
x=tt(2.35);put(.05*(np.sin(2*np.pi*620*x)+.6*np.sin(2*np.pi*1240*x+3*np.sin(40*x)))*np.minimum(1,x*8)*np.minimum(1,(2.35-x)*8),a[1]+.3)
for q in np.linspace(a[6]+.4,a[6]+2.5,16):put(.16*rng.standard_normal(700)*np.exp(-np.arange(700)/120),q)
put(thud(.6),a[8]+1.3);d=a[10]-a[9];put(thud(.8),a[9]+.42*d);put(thud(.5),a[9]+.75*d)
P=1/.85
for n in range(1,5):
    q=a[10]+n*P
    if q<a[11]:put(clink(.16)+0,q);put(thud(.4),q)
e=np.convolve(np.abs(v),np.ones(4410)/4410,'same');duck=1-.62*np.clip(e/.03,0,1);duck=np.convolve(duck,np.ones(8820)/8820,'same')
o=v*.9+m*.27*duck+fx*.45;f=np.ones(N);f[-SR//2:]=np.linspace(1,0,SR//2);o=np.tanh(o*f)
w=wave.open('mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o/np.abs(o).max()*.93*32767).astype(np.int16).tobytes());w.close()
