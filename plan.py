"""plan.py [SHOT[:CHUNK] …] [--missing DIR] : job list for the workflow. No shot given = everything, landscape and portrait."""
import sys,json,os
SH={'home':('majlis.py',78,8),'facade':('villa.py',80,7),'hub':('villa.py',110,7),'rewind':('build.py',170,8),'raw':('raw.py',122,8),'mix':('raw.py',104,8),'mould':('plant.py',60,8),'birth':('plant.py',58,8),'yard':('yard.py',75,8),'press':('lab.py',48,12),'crush':('lab.py',64,9),'fire':('lab.py',124,8),'heart':('heart.py',72,9),'road':('road.py',130,9),'wall':('build.py',60,9),'lay':('build.py',44,11),'proj':('proj.py',78,9),'night':('majlis.py',64,8),'bars':('stories.py',126,7),'tie':('stories.py',44,9),'cage':('stories.py',84,7),'pour':('stories.py',136,6),'kit':('stories.py',144,7),'shut':('stories.py',92,7),'clamp':('stories.py',44,9),'strip':('stories.py',92,7),'cast':('stories.py',100,7),'relief':('stories.py',96,10),'tour':('villa.py',224,7),'beam':('more.py',66,8),'nail':('more.py',62,8),'deck':('more.py',148,7)}
USE={'home':(0,75),'rewind':(14,136)}      # only the frames the edit really uses
def plan(names,miss=None):
    J=[]
    for q in names:
        s,_,c=q.partition(':'); k=s[:-1] if s.endswith('P') else s; f,n,d=SH[k]; c=int(c or d); o='P' if s.endswith('P') else 'L'; t=f'{f} {k} {o}'
        if miss:
            m=[i for i in range(n) if not os.path.exists(f'{miss}/{s}/{i:04d}.jpg')]; i=0
            while i<len(m):
                e=i+1
                while e<len(m) and m[e]==m[e-1]+1 and e-i<c: e+=1
                J.append({'s':t,'f0':m[i],'f1':m[e-1]+1}); i=e
        else:
            u0,u1=USE.get(k,(0,n)); m_=u1-u0; k_=max(1,round(m_/c)); b=[u0+round(m_*i/k_) for i in range(k_+1)]; J+=[{'s':t,'f0':x,'f1':y} for x,y in zip(b,b[1:])]
    return J
if __name__=='__main__':
    a=sys.argv[1:]; miss=None
    if '--missing' in a: i=a.index('--missing'); miss=a[i+1]; a=a[:i]+a[i+2:]
    J=plan(a or [s for k in SH for s in(k,k+'P')],miss); print(json.dumps(J,separators=(',',':'))); print(len(J),'jobs',sum(j['f1']-j['f0'] for j in J),'frames',file=sys.stderr)
