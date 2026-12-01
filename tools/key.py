import sys,os,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
src,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True)
NAME={'Accountant Adventurer Sprite.jpg':'hero_accountant_idle','purple_slime_sprite_looking_left.jpg':'monster_typo_slime'}
def keyness(a,kind):
    r,g,b=[a[...,i].astype(np.float32) for i in range(3)]
    mx=np.maximum(np.maximum(r,g),b)+1
    if kind=='g': k=(g-np.maximum(r,b))/mx
    else: k=(np.minimum(r,b)-g)/mx
    return k,mx
OV={'icon_phoenix_feather':(0.12,0),'node_event':(0.1,0),'boss_audit':(0.3,1),'monster_overtime_ghost':(0.18,0),'icon_abacus':(0.3,1),'monster_inflation_balloon':(0.25,0),'monster_shredder_croc':(0.3,1),'boss_tax_giant':(0.3,0)}
EX={'monster_inflation_balloon':lambda r,g,b:(g>r*1.15)&(g>b*1.15),'boss_tax_giant':lambda r,g,b:(g>r*1.02)&(g>b*1.5)&(g>120),'icon_phoenix_feather':lambda r,g,b:(g>0.78*r),'monster_overtime_ghost':lambda r,g,b:(r-g>22)&(b>=g-6),'node_event':lambda r,g,b:(np.minimum(r,b)-g>18)&(b>g+10)}
def cut(path,thr=0.62,hall=1,extra=None):
    im=Image.open(path).convert('RGB'); a=np.asarray(im).copy(); H,W,_=a.shape
    border=np.concatenate([a[:8].reshape(-1,3),a[-8:].reshape(-1,3),a[:,:8].reshape(-1,3),a[:,-8:].reshape(-1,3)])
    bg=np.median(border,0); kind='g' if bg[1]>bg[0] else 'm'
    k,mx=keyness(a,kind); kb=float(np.median(keyness(border[None],kind)[0]))
    kn=k/kb                                  # 1 = pure background hue
    cand=(kn>thr)&(mx>40)
    if extra is not None:
        f=a.astype(np.float32); cand|=extra(f[...,0],f[...,1],f[...,2])
    lab,n=ndi.label(cand)
    edge=np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])); edge=edge[edge>0]
    bgm=np.isin(lab,edge)
    # enclosed holes: strongly background-coloured, reasonably big
    strong=((kn>0.85)&(np.abs(a.astype(np.float32)-bg).sum(-1)<120) if (thr>0.5 or not hall) else cand)&~bgm
    l2,n2=ndi.label(strong)
    if n2:
        sz=ndi.sum(strong,l2,range(1,n2+1)); big=np.where(sz>(H*W)*(0.00012 if (thr>0.5 or not hall) else 0))[0]+1
        holes=np.isin(l2,big); holes=ndi.binary_dilation(holes,iterations=2)&cand
        bgm|=holes
    bgm=ndi.binary_dilation(bgm,iterations=1)
    alpha=np.where(bgm,0,255).astype(np.uint8)
    # drop tiny floating specks
    fg=alpha>0; l3,n3=ndi.label(fg)
    if n3>1:
        sz=ndi.sum(fg,l3,range(1,n3+1)); small=np.where(sz<(H*W)*0.00004)[0]+1
        alpha[np.isin(l3,small)]=0
    # despill on a band near the cut
    band=ndi.binary_dilation(alpha==0,iterations=max(3,W//340))&(alpha>0)
    r,g,b=[a[...,i].astype(np.float32) for i in range(3)]
    if kind=='g':
        lim=np.maximum(r,b); g2=np.where(band&(g>lim),lim,g); a[...,1]=g2
    else:
        ex=np.minimum(r,b)-g; ex=np.where(band&(ex>0),ex*0.85,0); a[...,0]=r-ex; a[...,2]=b-ex
    A=Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(W/1400))
    rgba=Image.fromarray(a).convert('RGBA'); rgba.putalpha(A)
    return rgba,kind
for f in sorted(os.listdir(src)):
    if f.startswith(('bg_','retro','app_')): continue
    name=NAME.get(f,os.path.splitext(f)[0])
    o=OV.get(name,(0.62,1)); im,kind=cut(os.path.join(src,f),o[0],o[1],EX.get(name))
    bb=im.getchannel('A').point(lambda v:255 if v>24 else 0).getbbox()
    im=im.crop(bb); im.save(os.path.join(out,name+'.png')); print(name,kind,im.size)
