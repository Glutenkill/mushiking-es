from gfxlib import *
import glob
PAL2=[(64,144,56),(16,16,16),(88,88,88),(120,120,120),(144,144,144),(176,176,176),(48,56,40),(56,104,40),(80,144,64),(88,80,24),(248,248,160),(152,136,40),(208,192,96),(248,232,120),(232,208,88),(200,176,16)]
def make(text='EL CAMINO AL GRAN CAMPEÓN',fname='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',size=22,var=None,W=216,H=32,arch=2):
    while True:
        f=font(fname,size*4,var);bb=ImageDraw.Draw(Image.new('L',(10,10))).textbbox((0,0),text,font=f)
        if (bb[2]-bb[0])/4<=W-20 or size<=6:break
        size-=0.5
    m=np.array(mask(text,f,W-8,H-6,arch=arch,shear=0.22))>110
    M=np.zeros((H,W),bool);M[3:3+H-6,4:4+W-8]=m
    from scipy.ndimage import binary_dilation as dil
    s=np.ones((3,3),bool)
    D1=dil(M,s,1);D2=dil(M,s,2);D3=dil(M,s,3) if False else D2
    out=np.zeros((H,W),np.uint8)
    out[D2]=4;out[D1]=1
    # relleno dorado con degradado vertical
    ys=np.nonzero(M.any(1))[0];y0,y1=ys.min(),ys.max()
    ramp=[13,13,14,14,12,15,15,11,9]
    for y in range(H):
        t=(y-y0)/max(1,y1-y0);i=min(len(ramp)-1,max(0,int(t*len(ramp))))
        out[y][M[y]]=ramp[i]
    # bisel: borde superior claro
    top=M&~np.roll(M,1,0);out[top]=10
    return out
if __name__=='__main__':
    o=make();im=Image.fromarray(o,'P');pp=[];[pp.extend(c) for c in PAL2];im.putpalette(pp+[0]*(768-len(pp)))
    bg=Image.new('RGB',im.size,PAL2[0]);bg.paste(im.convert('RGB'),mask=Image.fromarray(((o>0)*255).astype(np.uint8)).convert('L'))
    bg.resize((im.width*4,im.height*4),Image.NEAREST).save('/tmp/emu/subnew.png')
