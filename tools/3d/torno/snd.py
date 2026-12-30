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
put(laser(1.45),0)
x=tt(.5);put(.8*rng.standard_normal(len(x))*np.exp(-x*16)+1.0*np.sin(2*np.pi*90*x)*np.exp(-x*9),1.45)
for q in(1.62,1.78,2.0,2.15):put(tick(.25),q)
for i in(1,2,3,4,5,7,8,9,10):put(woosh(),a[i]-.2)
d=a[3]-a[2];x=tt(d*.6);put(.35*lp(rng.standard_normal(len(x)),8)*np.sin(np.pi*x/x[-1]),a[2]+.35)
put(laser((a[4]-a[3])*.8,.1),a[3]);put(thud(.8),a[4]+.35)
d=a[6]-a[5];x=tt(d*1.04);n=hp(rng.standard_normal(len(x)),4);put((.16*n*(.7+.3*np.sin(2*np.pi*11*x))+.07*np.sin(2*np.pi*(900+500*x/x[-1])*x)+.1*np.sin(2*np.pi*95*x))*np.minimum(1,x*8)*np.minimum(1,(x[-1]-x)*8),a[5]+.25)
x=tt(1.0);put(.25*sum(np.sin(2*np.pi*f*x)*np.exp(-x*4) for f in(1320,1980,2640))/2,a[6]+.5)
d=a[8]-a[7];put(laser(d*.57,.08),a[7]+d*.33);put(thud(.5),a[7]+d*.92)
x=tt(a[9]-a[8]);put(.09*lp(rng.standard_normal(len(x)),5)*(.7+.3*np.sin(2*np.pi*9*x))+.05*np.sin(2*np.pi*95*x),a[8])
put(woosh(1.2,.4),a[9]+.1)
e=np.convolve(np.abs(v),np.ones(4410)/4410,'same') if 0 else lp(np.abs(v),4410);duck=lp(1-.62*np.clip(e/.03,0,1),8820)
o=v*.9+m*.27*duck+fx*.42;f=np.ones(N);f[-SR//2:]=np.linspace(1,0,SR//2);o=np.tanh(o*f)
w=wave.open('mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o/np.abs(o).max()*.93*32767).astype(np.int16).tobytes());w.close()
