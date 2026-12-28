"""Nombres de bichos/personajes y etiquetas del HUD como imágenes (streams de 640 bytes)."""
import pickle,collections
def run(rom,rich1,FONT,lzc,stream_len,colr,p):
    RAW=[]
    ss=pickle.load(open('/tmp/names.pkl','rb')) if False else rom.NAMES
    BUG=BUGS
    PER={67:'Yuko',68:'Dr. King',69:'Dr. Black',70:'Johnny',71:'Rey Mushi',72:'Rey Kuwa',73:'Honey',74:'Densuke',75:'Taeko',76:'Yoshito',77:'Kazuaki',78:'Hitomi',79:'Aoi',80:'Taiyo',81:'Nao',82:'Sr. Tokunaga',83:'Catherine',84:'Masayoshi',85:'Kimihiro',86:'Yoshinobu',87:'Kei',88:'Noboru',89:'Takeru',90:'Kumagoro',91:'Takuma',92:'Akira',93:'Enc. Nishiyama',94:'Nahmin',96:'Láminas:'}
    LAB={45:'C. técnica',50:'C. técnica',51:'C. bicho',46:'Bicho 1',47:'Bicho 2',48:'Tag: bicho 1',49:'Tag: bicho 2'}
    def lum(i):
        r,g,b=colr(p,256+8*16+i);return r*3+g*6+b
    def wrap(t):
        return wrap_(t,FONT)
    todo={}
    for k,t in list(BUG.items())+list(PER.items())+list(LAB.items()):todo[k]=t
    for k,t in sorted(todo.items()):
        o=rom.NAMES[k];d=rom.stream(o)
        from PIL import Image
        im=Image.new('P',(64,16));px=im.load()
        cnt=collections.Counter()
        for y in range(16):
            for x in range(64):
                tt=(x//32)*8+(y//8)*4+(x%32)//8;q=d[tt*32+(y%8)*4+(x%8)//2];c=(q>>4) if x&1 else q&15;px[x,y]=c
                if c:cnt[c]+=1
        if k in PER:fill,out=9,8
        elif k in (45,50,51):fill,out=13,15
        elif k in (46,47,48,49):fill,out=1,4
        else:fill,out=1,15
        L=stream_len(rom.orig,o);pat=bytes(rom.orig[o:o+L])
        lines0,sz0=wrap(t) if k in BUG or k in PER or k in (48,49) else ([t],9)
        d[512:640]=bytes(128)
        for att in range(4):
            AL=getattr(rom,'ALIGN','c') if False else 'c'
            for y in range(16):
                for x in range(64):px[x,y]=0
            lines,sz=lines0,sz0-(att>>1)
            ol=out if att%2==0 else None
            if len(lines)==1:
                rich1(im,(0,0,64,16),[(lines[0],fill)],FONT,sz,outline=ol,cross=False,align='c')
            else:
                rich1(im,(0,0,64,8),[(lines[0],fill)],FONT,sz,outline=None,cross=False,align='c')
                rich1(im,(0,8,64,16),[(lines[1],fill)],FONT,sz,outline=None,cross=False,align='c')
            for y in range(16):
                for x in range(0,64,2):
                    tt=(x//32)*8+(y//8)*4+(x%32)//8;d[tt*32+(y%8)*4+(x%8)//2]=px[x,y]|px[x+1,y]<<4
            cz=lzc(bytes(d))
            if len(cz)<=L:break
        assert len(cz)<=L,(k,len(cz),L)
        i=0;n=0
        while True:
            i=rom.orig.find(pat,i)
            if i<0:break
            rom.A[i:i+L]=cz+bytes(L-len(cz));n+=1;i+=1
        del rom.streams[o]
    print('nombres',len(todo))

def raw(rom,rich1,FONT):
    """Tablas raw de nombres: A=0x104e0b0 (alineado a la derecha), B=0x1055d98 (izquierda)."""
    import namepatch as N
    from PIL import ImageFont,Image
    BUG=N.BUGS
    def render(t,align,fill=1,out=15):
        lines,sz=N.wrap(t,FONT)
        im=Image.new('P',(64,16));px=im.load()
        for att in range(2):
            for y in range(16):
                for x in range(64):px[x,y]=0
            ol=out if att==0 else None
            sz2=sz-att
            if len(lines)==1:rich1(im,(0,0,64,16),[(lines[0],fill)],FONT,sz2,outline=ol,cross=False,align=align)
            else:
                rich1(im,(0,0,64,8),[(lines[0],fill)],FONT,sz2,outline=None,cross=False,align=align)
                rich1(im,(0,8,64,16),[(lines[1],fill)],FONT,sz2,outline=None,cross=False,align=align)
        return im
    def pack(im):
        px=im.load();b=bytearray(512)
        for y in range(16):
            for x in range(0,64,2):
                tt=(x//32)*8+(y//8)*4+(x%32)//8;b[tt*32+(y%8)*4+(x%8)//2]=px[x,y]|px[x+1,y]<<4
        return bytes(b)
    extra={45:BUG[19],46:BUG[25],47:BUG[17],48:'Kabutomaru',49:'King',50:BUG[17]}
    n=0
    for k in range(3,51):
        t=BUG.get(k) or extra.get(k)
        if not t:continue
        if k in extra:t=extra[k]
        a=0x1055d98+k*0x280;rom.A[a:a+640]=pack(render(t,'l'))+bytes(128);n+=1
        if k<=44:
            a=0x104e0b0+k*0x280;rom.A[a:a+640]=pack(render(t,'r'))+bytes(128);n+=1
    print('raw nombres',n)

BUGS={1:'Escarabajo Hércules',3:'Ciervo sierra jirafa',4:'Escarabajo Hércules',5:'Gran ciervo Grandis',6:'Escarabajo del Cáucaso',7:'Escarabajo elefante',8:'Gran ciervo volante',9:'Escarabajo de cinco cuernos',10:'Ciervo máscara',11:'Ciervo volante menor',12:'Ciervo de lomo rojo',13:'Ciervo Miyama',14:'Ciervo volante plano',15:'Ciervo sierra',16:'Ciervo rojo esbelto',17:'Escarabajo rinoceronte',18:'Cinco cuernos tailandés',19:'Kabuto blanco Grant',20:'Kabuto de cuerno serrado',21:'Elefante Actaeon',22:'Ciervo gigante Palawan',23:'Kabuto máscara',24:'Ciervo asta Speciosus',25:'Escarabajo Neptuno',26:'Escarabajo Atlas',27:'Kabuto de pala Hirtus',28:'Kabuto color óxido',29:'Ciervo brillante Lacordaire',30:'Ciervo cabeza pequeña',31:'Ciervo brillante Tarandus',32:'Ciervo ogro dorado',33:'Ciervo brillante Burmeister',34:'Kabuto Mollenkampi',35:'Kabuto enano',36:'Ciervo Mandibularis',37:'Escarabajo Centauro',38:'Ciervo Maximus',39:'Escarabajo Satán',40:'Ciervo gigante Fruhstorferi',41:'Ciervo brillante Imperialis',42:'Hércules Ricky Blue',43:'Elefante Anubis',44:'Ciervo sierra Fabricius',0:'Ciervo Mandibularis'}
def wrap_(t,FONT):
    from PIL import ImageFont
    f=ImageFont.truetype(FONT,9)
    if f.getlength(t)<=62:return [t],9
    w=t.split(' ');best=None
    for k in range(1,len(w)):
        a,b=' '.join(w[:k]),' '.join(w[k:]);m=max(f.getlength(a),f.getlength(b))
        if best is None or m<best[0]:best=(m,[a,b])
    if best is None:return [t],7
    g=ImageFont.truetype(FONT,7)
    sz=8 if max(ImageFont.truetype(FONT,8).getlength(x) for x in best[1])<=62 else (7 if max(g.getlength(x) for x in best[1])<=62 else 6)
    return best[1],sz

wrap=lambda t,FONT:wrap_(t,FONT)
