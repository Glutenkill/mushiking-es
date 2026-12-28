# Acorta las opciones de menú de elección (límite visible: 12 caracteres)
import csv,re,glob,sys
M={'２回目から':'Desde 2. vez','さいしょから':'Desde cero','研究所だよ':'Laboratorio','なれてきた':'Ya me adapto','ネブ博士だ':'Dr. Nebu',
'画面のぞく':'Ver pantalla','ゴルフずき':'Ama el golf','せつめいきく':'Explicación','そんなのヤダ':'No quiero','２回目いこう':'A la 2. vez',
'相手のムシと':'Bicho rival','相手の女の子と':'Chica rival','相手のわざと':'Su técnica','うつくしくして':'Embellecer','強くさせて':'Hacer fuerte','弱くさせて':'Hacer débil',
'手に入れて':'Conseguir','じぶんのムシを':'Tu bicho','じぶんのふくを':'Tu ropa','じぶんのわざを':'Tu técnica','こうかんして':'Intercambiar','セガに送って':'Enviar a SEGA',
'たくさん集めて':'Reunir','うまカードを':'C. caballo','まほうカードを':'C. de magia','ひざカードを':'C. rodilla','わざカードを':'C. técnica','クワカードと':'C. Kuwa y','ムシカードと':'C. Mushi y',
'ムシワードと':'Pal. Mushi y','先生様とよべ':'Dime maestro','先生だなんて':'¡Qué dices!','いやだなあ':'Qué apuro','見たことない':'Nunca lo vi','小がた甲虫':'Pequeño','中がた甲虫':'Mediano','大がた甲虫':'Grande',
'よーし勝負だ':'¡A pelear!','出ないかも':'Quizá no','そのつもり':'Eso pienso','ゆだんする':'Descuidarse','実はテキトー':'Era broma','まかせといて':'Déjamelo','そ　そうだな　':'S-sí, claro',
'にげたいな～':'Quiero huir','おぼえてない':'No recuerdo','前と同じだ':'Como antes','わすれてた':'Se me olvidó','また　こんど':'Otro día','スターが来る':'Hay estrella','公式大会かな':'¿Torneo?','さあ　クワ王':'Venga, Kuwa'}
ONLY={'リョータの家':{'3A20C8'}}
vis=lambda s:len(re.sub(r'\*\w\d?','',s))
rows=list(csv.reader(open('/mnt/user-data/outputs/mushiking_guion_jp.csv',encoding='utf-8-sig')))[1:]
rows=[r for r in rows if len(r)>=5 and 0x39a000<=int(r[0],16)<0x4a0000]
sh=lambda r:'\\n' not in r[3] and vis(r[3])<=7 and r[4] and '\\n' not in r[4]
G=[];cur=[]
for r in rows:
    if sh(r) and (not cur or int(r[0],16)-int(cur[-1][0],16)<=0x14):cur.append(r)
    else:
        if len(cur)>=2:G.append(cur)
        cur=[r] if sh(r) else []
if len(cur)>=2:G.append(cur)
new={}
for g in G:
    for r in g:
        if r[3] in M:new[r[0]]=M[r[3]]
        elif r[3] in ONLY and r[0] in ONLY[r[3]]:new[r[0]]='Casa Ryota'
for f in glob.glob('mh/guion/bloque*.txt'):
    L=open(f,encoding='utf-8').read().split('\n');ch=0
    for i,l in enumerate(L):
        k=l.split('|',1)[0]
        if k in new:L[i]=k+'|'+new[k];ch+=1
    if ch:open(f,'w',encoding='utf-8').write('\n'.join(L))
print(len(new))
