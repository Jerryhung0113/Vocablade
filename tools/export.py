import sys,os
from PIL import Image
cut,src,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True); tot=0
for f in sorted(os.listdir(cut)):
    n=f[:-4]; im=Image.open(os.path.join(cut,f))
    m=512 if n.startswith('boss') else 384 if n.startswith(('hero','monster')) else 128
    im.thumbnail((m,m),Image.LANCZOS); p=os.path.join(out,n+'.webp'); im.save(p,'WEBP',quality=88,method=6); tot+=os.path.getsize(p)
for s,d in [('retro_shopping_street_bg.jpg','bg_floor1'),('bg_floor2.jpg','bg_floor2'),('bg_floor3.jpg','bg_floor3')]:
    im=Image.open(os.path.join(src,s)).convert('RGB'); im.thumbnail((1280,1280),Image.LANCZOS); p=os.path.join(out,d+'.webp'); im.save(p,'WEBP',quality=80,method=6); tot+=os.path.getsize(p); print(d,im.size)
ic=Image.open(os.path.join(src,'app_icon.jpg')).convert('RGB')
for s in (512,192): ic.resize((s,s),Image.LANCZOS).save(os.path.join(out,'..','icon-%d.png'%s),optimize=True)
print(len(os.listdir(out)),'files',tot//1024,'KB')
