import json,sys,base64
sys.path.insert(0,'design'); sys.path.insert(0,'.')
import ants as A
from PIL import Image, ImageDraw, ImageFont
ms=[(t,A.Ant(f'mobspecs/{n}.mobspec.json'),n,s) for t,n,s in (('Worker','worker_ant',8.4),('Soldier','soldier_ant',4.4),('Queen','ant_queen',5.0))]
font=ImageFont.load_default(size=18); frames=[]
for label,i in [('walk',i) for i in range(28)]+[('attack',i) for i in range(24)]:
    im=Image.new('RGB',(1260,340),(24,20,24)); d=ImageDraw.Draw(im)
    for j,(t,m,n,s) in enumerate(ms):
        names=['idle'] if n=='ant_queen' else ['walk']
        if label=='attack': names.append('attack')
        im.paste(m.show(names,i*0.07,420,300,s,46,46),(j*420,40)); d.text((j*420+10,10),t+('  attacking' if label=='attack' else ''),fill=(240,240,240),font=font)
    frames.append(im)
frames[34].save('/tmp/antpack.png'); pal=frames[34].quantize(colors=220)
q=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in frames]
q[0].save('../images/ants_fixed.gif',save_all=True,append_images=q[1:],duration=70,loop=0)
