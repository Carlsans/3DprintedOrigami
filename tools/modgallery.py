#!/usr/bin/env python3
"""A finished model as it should look, units in their exact places; the steepest folded ones orange.

    python3 tools/modgallery.py fold90 out.png 148     # 148: half the picture's width, mm (the same for all: true to scale)"""
import sys
import numpy as np
import modshapes as sh, foldsim, render3d, fold3d
from types import SimpleNamespace
from PIL import Image
name,out,R=sys.argv[1],sys.argv[2],float(sys.argv[3])
d="fit=-0.08 neck=3.5 lead=1.2 deep=[2.5,4] spare=[.5,1] spread=11 turn=21 ends=12 shift=-0.5".split()
import modproof; M=sh.crossing(name,50.0,modproof.FOLD,d,h=6)
at=M.place; X=M.X-M.X.mean(0); T=np.concatenate([p.T+M.at[k] for k,p in enumerate(M.pieces)]); part=np.concatenate([[k]*len(p.T) for k,p in enumerate(M.pieces)])
fo=np.array([round(at.fold(k)) for k in range(len(at.F))]); steep=fo==fo.min() if len(set(fo))>1 else np.zeros(len(fo),bool)
col=np.where(steep[part][:,None],(.96,.58,.20),(.40,.64,.86))
e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); e,k=np.unique(e,axis=0,return_counts=True)
v=SimpleNamespace(tris=T,draw_edges=[(a,b,fold3d.BOUNDARY) for a,b in e[k==1].tolist()])
Image.fromarray(np.asarray(render3d.render(X,v,az=-62,el=28,size=(620,620),ss=2,fit=R*foldsim.SPHERE,colors=col,crease_px=1,edge_px=1.2),np.uint8)).save(out)
print(name,len(at.F),"across %.0f"%(2*np.linalg.norm(X,axis=1).max()))
