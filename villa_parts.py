# villa_parts.py : materials shared by the opened house, the site scenes and the products
from base import *
def ribbed():
    g=G('Rib'); x,y,z=g.xyz(); n=g.noise(7,6,.7); g.bsdf(g.mix(g.rng(n,.36,.66),(.115,.108,.104),(.27,.135,.075)),g.rng(n,.40,.66,.95,.35),g.rng(n,.4,.66,.34,.78),g.bump(g.ma('PINGPONG',g.add(g.add(x,y),z),.012),1.,1.)); return g.m
def skin0(nm,id,m,tint,sat,norm): g=G(nm); v=tmap(g,g.P,1/m); c=gain(g,hs(g,tx(g,id,'Diffuse',v),sat),tuple(norm*t for t in tint)); g.bsdf(c,0.,.30,g.bump(g.xyz(tx(g,id,'Displacement',v))[0],.0006),spec=.5,coat=.35); return g.m
