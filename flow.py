# flow.py : wet concrete as a real flowing sheet (a stiff fluid that only moves where its slope is steep enough). Pure numpy. Gives, for every frame, the thickness and two sets of travelling texture coordinates.
import numpy as np, math
X0,X1,Y0,Y1,DX=-4.8,2.6,-2.7,5.0,.036
FULL=.108
def hose(f):      # where the hose stands: it swings across the front while the front walks to the right
    k=min(f,92.)/92; return (-2.25+1.85*k*(1.45-.45*k*k)/1.0+.05*math.sin(2*math.pi*f/24), .55+1.05*math.sin(2*math.pi*f/48-.9))
def blur(a,n=1):
    for _ in range(n): p=np.pad(a,1,mode='edge'); a=(p[1:-1,1:-1]*4+2*(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])+p[:-2,:-2]+p[:-2,2:]+p[2:,:-2]+p[2:,2:])/16
    return a
def samp(A,x,y):
    i=np.clip((x-X0)/DX,0,A.shape[0]-1.001); j=np.clip((y-Y0)/DX,0,A.shape[1]-1.001); a=i.astype(int); b=j.astype(int); u=i-a; v=j-b
    if A.ndim==3: u=u[...,None]; v=v[...,None]
    return (A[a,b]*(1-u)+A[a+1,b]*u)*(1-v)+(A[a,b+1]*(1-u)+A[a+1,b+1]*u)*v
class Flow:
    K=190.; TY=.0062; SUB=96; VOL=.0105; RST=44
    def __init__(s,noise):
        s.x=np.arange(X0,X1,DX); s.y=np.arange(Y0,Y1,DX); s.U,s.V=np.meshgrid(s.x,s.y,indexing='ij'); fr=-2.35+.22*noise(s.V*.9,0*s.V+3,5,3)+.10*noise(s.V*3.1,0*s.V+1,6,3)
        d=np.minimum(fr-s.U,1.2*(s.V+1.55+.18*noise(s.U*1.2,0*s.U,9,3))); s.h=FULL*np.clip(d/.30,0,1)**.55*(1+.10*noise(s.U*2.2,s.V*2.2,11,4)); s.mob=1+.45*noise(s.U*1.7,s.V*1.7,21,4)       # stiffer here, looser there: the front grows tongues
        I=np.stack([s.U,s.V],-1); s.a=[I.copy(),I.copy()]; s.f=0; s.H=[s.h.astype(np.float32)]; s.A=[(I.astype(np.float32),I.astype(np.float32),.5)]
    def step(s):
        f=s.f; h=s.h; dt=.04/s.SUB; vx=np.zeros_like(h); vy=np.zeros_like(h); hx,hy=hose(f+.5); src=np.exp(-((s.U-hx)**2+(s.V-hy)**2)/(2*.15**2)); src*=s.VOL*(1. if f<84 else max(.10,1-(f-84)/14))/s.SUB/(src.sum()*DX*DX)
        for _ in range(s.SUB):
            gx=np.diff(h,axis=0)/DX; hm=(h[1:]+h[:-1])/2; mx=(s.mob[1:]+s.mob[:-1])/2; t=hm*np.abs(gx); qx=-s.K*mx*hm*np.minimum(hm,.13)**2*gx*np.clip(1-s.TY/(t+1e-9),0,1); qx=np.clip(qx,-.4,.4)
            gy=np.diff(h,axis=1)/DX; hn=(h[:,1:]+h[:,:-1])/2; my=(s.mob[:,1:]+s.mob[:,:-1])/2; t=hn*np.abs(gy); qy=-s.K*my*hn*np.minimum(hn,.13)**2*gy*np.clip(1-s.TY/(t+1e-9),0,1); qy=np.clip(qy,-.4,.4)
            d=np.zeros_like(h); d[:-1]-=qx; d[1:]+=qx; d[:,:-1]-=qy; d[:,1:]+=qy; h=np.maximum(0,h+dt*d/DX+src)
            vx[:-1]+=qx/np.maximum(hm,.02); vy[:,:-1]+=qy/np.maximum(hn,.02)
        s.h=h; vx=blur(vx,2)*dt; vy=blur(vy,2)*dt
        for i in(0,1):
            s.a[i]=samp(s.a[i],s.U-vx,s.V-vy); p=(f+i*s.RST//2)%s.RST
            if p==0 and f>0: s.a[i]=np.stack([s.U+.37*(f%7),s.V+.61*(f%5)],-1)
        w=abs(((f+.5)%s.RST)/s.RST*2-1); s.f+=1; s.H.append(h.astype(np.float32)); s.A.append((s.a[0].astype(np.float32),s.a[1].astype(np.float32),1-w))      # weight of the first set: nothing at its own reset, full half way
    def at(s,f):
        f=max(0.,f); i=int(f); w=f-i
        while s.f<i+1: s.step()
        return s.H[i]*(1-w)+s.H[i+1]*w,s.A[i+1]
