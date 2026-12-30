import numpy as np,wave,json,subprocess
D=round((json.load(open('t.json'))[-1]['a']-.1)*30)/30+5.8
subprocess.run(['python3','music.py','mus.wav',str(D+.2)],check=True)
SR=44100;N=int(D*SR);T=json.load(open('t.json'));rng=np.random.default_rng(5)
def rd(f):
    w=wave.open(f);x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768;x=x.reshape(-1,w.getnchannels())[:,0]
    if w.getframerate()!=SR:x=np.interp(np.arange(int(len(x)*SR/w.getframerate()))*w.getframerate()/SR,np.arange(len(x)),x)
    y=np.zeros(N);y[:min(N,len(x))]=x[:N];return y
v,m=rd('voz.wav'),rd('mus.wav');fx=np.zeros(N);tt=lambda d:np.arange(int(d*SR))/SR
def put(s,t):i=max(0,int(t*SR));j=min(N,i+len(s));fx[i:j]+=s[:j-i]
def hp(n,k):return n-np.convolve(n,np.ones(k)/k,'same')
def lp(n,k):return np.convolve(n,np.ones(k)/k,'same')
def woosh(d=.45,g=.5):x=tt(d);return g*lp(rng.standard_normal(len(x)),14)*np.exp(-((x-d*.45)/(d*.2))**2)
def thud(k):x=tt(.4);return k*(np.sin(2*np.pi*(55+70*np.exp(-x*25))*x)*np.exp(-x*11))
def laser(d,g=.09):
    x=tt(d);n=hp(rng.standard_normal(len(x)),6)*(.5+.5*(rng.random(len(x)//300+1).repeat(300)[:len(x)]));s=.5*np.sin(2*np.pi*120*x)+.25*np.sin(2*np.pi*2100*x+2*np.sin(2*np.pi*37*x))
    return g*(n*.8+s)*np.minimum(1,x*20)*np.minimum(1,(d-x)*12)
def tick(g=.12):x=tt(.05);return g*np.sin(2*np.pi*4200*x)*np.exp(-x*120)
a=[l['a']-.1 for l in T]
x=tt(1.3);put(.3*sum(np.sin(2*np.pi*f*x)*np.exp(-x*4) for f in(1320,1980,2640))/2,0)
x=tt(1.0);put(.5*np.sin(2*np.pi*(140-60*x)*x)*np.exp(-x*3),1.15)
for i in(1,2,3,4,5,6,7,8,9):put(woosh(),a[i]-.2)
d=a[2]-a[1];put(laser(d,.13),a[1])
for k in range(30):put(tick(.1+.1*rng.random()),a[1]+.9+k*.1)
for k in range(24):
    x=tt(.09);put(.14*np.sin(2*np.pi*(500+rng.random()*500)*x)*np.exp(-x*45),a[2]+1.4+rng.random()*1.7)
d=a[4]-a[3];x=tt(d*.36);put(.35*lp(rng.standard_normal(len(x)),8)*np.sin(np.pi*x/x[-1]),a[3]+.1);put(laser(d*.4,.09),a[3]+d*.42);put(thud(.6),a[3]+d*.85)
d=a[5]-a[4];x=tt(d);put((.2*lp(rng.standard_normal(len(x)),4)*(.55+.45*np.sin(2*np.pi*15*x))+.12*np.sin(2*np.pi*70*x))*np.minimum(1,x*8)*np.minimum(1,(x[-1]-x)*8),a[4])
d=a[6]-a[5];x=tt(d-.4);put(.22*hp(rng.standard_normal(len(x)),5)*np.minimum(1,x*4)*np.minimum(1,(x[-1]-x)*6),a[5]+.4)
d=a[7]-a[6];put(laser(d*.62,.08),a[6]+d*.36);put(thud(.5),a[7]-.1);put(thud(.5),a[8])
e=np.convolve(np.abs(v),np.ones(4410)/4410,'same') if 0 else lp(np.abs(v),4410);duck=lp(1-.62*np.clip(e/.03,0,1),8820)
o=v*.9+m*.27*duck+fx*.42;f=np.ones(N);f[-SR//2:]=np.linspace(1,0,SR//2);o=np.tanh(o*f)
w=wave.open('mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o/np.abs(o).max()*.93*32767).astype(np.int16).tobytes());w.close()
