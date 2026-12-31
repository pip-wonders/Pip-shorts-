"""fireworks drawn in screen space from real 3D points through the shot camera. BGR uint8 additive layers."""
import numpy as np, cv2, math
GOLD=(20,165,255); PINK=(130,40,255); CYAN=(255,190,40); MINT=(150,255,110); VIO=(255,90,190); RED=(70,70,255); WHITE=(235,245,255)
def _face():
    r=np.random.RandomState(5); P=[]; K=[]
    for k in range(46): a=2*math.pi*k/46; P.append((math.cos(a),math.sin(a))); K.append(0)
    for s in (-1,1):
        P.append((s*.34,.30)); K.append(1)
        for k in range(8): a=2*math.pi*k/8; P.append((s*.34+.075*math.cos(a),.30+.125*math.sin(a))); K.append(1)
    for k in range(19): a=math.radians(202+136*k/18); P.append((.60*math.cos(a),.05+.60*math.sin(a))); K.append(2)
    P=np.array(P)*(1+r.uniform(-.012,.012,(len(P),1))); return P,np.array(K)
FACE,KIND=_face()
class Cam:
    def __init__(s,loc,tgt,lens,W,H):
        s.c=np.array(loc,float); f=np.array(tgt,float)-s.c; s.f=f/np.linalg.norm(f); r=np.cross(s.f,(0,0,1)); s.r=r/np.linalg.norm(r); s.u=np.cross(s.r,s.f); s.k=lens/24*H; s.W,s.H=W,H
    def p(s,P):
        d=np.atleast_2d(P)-s.c; z=np.maximum(.05,d@s.f); return np.stack([s.W/2+s.k*(d@s.r)/z, s.H/2-s.k*(d@s.u)/z],1)
def basis(C,cam,tilt=0,yaw=0,roll=0):
    """face basis relative to the viewer: 0,0,0 = perfect smile; tilt/yaw 90 = edge on; roll turns it in the picture"""
    n=cam.c-C; n/=np.linalg.norm(n); a=np.cross((0,0,1),n); a/=np.linalg.norm(a); b=np.cross(n,a); t=math.radians(tilt); y=math.radians(yaw); q=math.radians(roll)
    A=np.array([1,0,0.]); B=np.array([0,1,0.]); Rx=np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]]); Ry=np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]); Rz=np.array([[math.cos(q),-math.sin(q),0],[math.sin(q),math.cos(q),0],[0,0,1]]); M=Rz@Rx@Ry
    E=np.stack([a,b,n],1); return E@(M@A),E@(M@B)
def grow(t): return 1-math.exp(-max(0,t)*3.6)
S=4
def burst(im,cam,b,t):
    """b: t0,C,R,tilt,yaw,roll,pal,life. returns brightness"""
    q=t-b.get("t0",0)
    if q<0: return 0
    C=np.array(b["C"],float); R=b["R"]; life=b.get("life",2.6); A,B=b.get("_b") or basis(C,cam,b.get("tilt",0),b.get("yaw",0),b.get("roll",0)); b["_b"]=(A,B)
    pal=b.get("pal",(GOLD,CYAN,PINK)); I=1.0 if q<life*.62 else max(0,1-(q-life*.62)/(life*.38)); k=cam.W/1080
    D=np.outer(FACE[:,0],A)+np.outer(FACE[:,1],B); dist=np.linalg.norm(C-cam.c); px=cam.k/dist*R
    def at(z): return cam.p(C+D*R*grow(z)-np.array([0,0,.055*R*max(0,z)**2]))
    hist=[at(q-.030*j-.0055*j*j) for j in range(9)]; rs=np.random.RandomState(int(q*30)//2); th=max(1,px*.026)
    for i in range(len(FACE)):
        c=np.array(pal[KIND[i]],float); tw=I*(1 if q<life*.55 else rs.uniform(.45,1.15))
        for j in range(7,-1,-1):
            f=tw*(1-j/8)**1.7*.8; p0,p1=hist[j+1][i],hist[j][i]; cv2.line(im,(int(p0[0]*S),int(p0[1]*S)),(int(p1[0]*S),int(p1[1]*S)),tuple(c*f),max(1,int(th*(1.25-j*.09))),cv2.LINE_AA,2)
    for i in range(len(FACE)):
        c=np.array(pal[KIND[i]],float); tw=I*(1 if q<life*.55 else rs.uniform(.5,1.1)); h=c*.86+np.array(WHITE)*.14; cv2.circle(im,(int(hist[0][i][0]*S),int(hist[0][i][1]*S)),int(th*(.95+.35*min(1,q/.6))*S*(.55+.45*I)),tuple(np.clip(h*tw,0,255)),-1,cv2.LINE_AA,2)
    if q<.16: o=cam.p(C)[0]; cv2.circle(im,(int(o[0]),int(o[1])),int(px*(.12+1.1*q)),tuple(np.array(WHITE,float)*(1-q/.16)),-1,cv2.LINE_AA)
    return I*(1+1.6*math.exp(-q*9))*b.get("lit",1)
def rise(im,cam,b,t):
    a,z=b["ta"],b["tb"]
    if not a<=t<=z+.25: return 0
    P0,P1=np.array(b["P0"],float),np.array(b["C"],float); u=lambda x:1-(1-min(1,max(0,(x-a)/(z-a))))**1.8; rs=np.random.RandomState(int(b.get("seed",1)*77+t*30)); th=b.get("th",5)*cam.W/1080
    for j in range(16,-1,-1):
        x=t-j*.022; x1=x+.024
        if x<a or x>z: continue
        w=np.array([math.sin(x*17+b.get("seed",1))*.012*np.linalg.norm(P1-P0),0,0]); p=cam.p(P0+(P1-P0)*u(x)+w*.4)[0]; p1=cam.p(P0+(P1-P0)*u(min(z,x1))+w*.4)[0]; f=(1-j/17)**1.5
        cv2.line(im,(int(p[0]*4),int(p[1]*4)),(int(p1[0]*4),int(p1[1]*4)),tuple(np.array((90,190,255.))*f),max(1,int(th*(1-.03*j))),cv2.LINE_AA,2)
        for _ in range(2): s=p+rs.normal(0,th*1.6*(1+j*.2),2); cv2.circle(im,(int(s[0]*4),int(s[1]*4)),int(th*.28*4),tuple(np.array((120,205,255.))*f*rs.uniform(.4,1)),-1,cv2.LINE_AA,2)
    if t<=z: p=cam.p(P0+(P1-P0)*u(t))[0]; cv2.circle(im,(int(p[0]),int(p[1])),max(2,int(th*1.1)),(240,250,255),-1,cv2.LINE_AA)
    return .12
def layer(items,t,cam):
    im=np.zeros((cam.H,cam.W,3),np.uint8); L=np.zeros(3); 
    for b in items:
        v=rise(im,cam,b,t) if "ta" in b else burst(im,cam,b,t)
        if v: L+=np.array(b.get("lc",(120,190,255)))/255*v
    if im.any():
        s=cv2.resize(im,(cam.W//4,cam.H//4),interpolation=cv2.INTER_AREA); g=cv2.addWeighted(cv2.GaussianBlur(s,(0,0),3.2*cam.W/1080+.3),.75,cv2.GaussianBlur(s,(0,0),13*cam.W/1080+.3),.9,0); im=cv2.add(im,cv2.resize(g,(cam.W,cam.H),interpolation=cv2.INTER_LINEAR))
    return im,L
def relight(e,L,t=0):
    """burst light on snow, ice and houses: brightens what is already lit, in the burst colour"""
    if L.max()<.01: return e
    g=1+np.clip(L,0,3)*.20; return cv2.LUT(e,np.dstack([np.clip(np.arange(256)*g[k]+6*min(2,L[k]),0,255) for k in range(3)]).astype(np.uint8))
F_=(0,62)
B=lambda t0,x,z,R,tilt=0,yaw=0,roll=0,y=62,**k: dict(t0=t0,C=(x,y,z),R=R,tilt=tilt,yaw=yaw,roll=roll,**k)
Rz=lambda ta,tb,P0,C,**k: dict(ta=ta,tb=tb,P0=P0,C=C,**k)
GRN=(MINT,GOLD,CYAN); PNK=(PINK,GOLD,CYAN); BLU=(CYAN,GOLD,PINK); VLT=(VIO,CYAN,GOLD)
SHOTS={}
UP=(-1.9,3.2,1.2)
SHOTS.update({
"s01":[B(-.32,0,27.5,12.5,tilt=0,yaw=22,roll=100)],
"s02":[B(-.10,-3.5,30,12.0,tilt=-30,yaw=15,roll=205,pal=PNK)],
"s05":[Rz(-.5,.10,(6,60,0),(0,62,28)),B(.12,0,28,13.5,tilt=90,roll=9,pal=(GOLD,)*3)],
"s10":[B(.13,0,24,20,pal=GRN)],
"s11":[B(-.12,0,2.2,6.4,y=15,life=3.5)],
"s12":[B(-.10,0,27,14.5,life=3.4)],
"s16":[Rz(-.6,.05,(4,60,0),(0,62,27)),B(.07,0,27.5,13.0,pal=GRN,life=3)],
"s17":[B(.05,-4.6,-1.4,6.0,y=30,tilt=-63,roll=-28,pal=PNK,life=3)],
"s18":[B(.06,0,28,13.5,tilt=90,roll=-8,pal=(GOLD,)*3,life=3)],
"s21":[Rz(.42+.05*k,1.15+.05*k,(-9+2.3*k,60,2),(-13+3.3*k,62,34+5*math.sin(k*2.1)),seed=k+2,th=5) for k in range(9)],
"s22":[B(-.10,1,31,9.0,pal=(GOLD,CYAN,PINK),life=4,lit=.6),B(-.02,-11,43,6.5,tilt=90,roll=25,pal=PNK),B(.10,11,45,6.5,tilt=40,roll=120,pal=GRN),B(.2,-12,24,6.2,yaw=70,roll=20,pal=BLU),B(.3,12.5,27,6.0,tilt=-66,roll=30,pal=VLT),B(.42,0,51,6.0,roll=180,pal=GRN),B(.55,-11,14.5,5.0,tilt=90,roll=-30,pal=VLT),B(.65,11,14.0,5.0,yaw=60,roll=80,pal=PNK)],
"s23":[Rz(.25,.98,(5,60,1),(0,62,28.5),th=7),B(1.0,0,28.5,13.5,tilt=90,roll=7,life=3.2,pal=(GOLD,)*3)],
"s24":[Rz(-.2,.62,(-4,60,1),(0,62,28.0),th=7),B(.64,0,28,13.5,life=3.4)],
"s25":[B(-.9,4,24,11,life=2.6)],
"s26":[B(.10,0,29.5,13.0,roll=180,life=4.6)],
})

for q in SHOTS['s22'][1:]: q['lit']=.12
