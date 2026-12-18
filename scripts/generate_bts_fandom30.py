"""30 pixel-first fan animations: user-supplied tour emblem, BT21 and SUGA.

Hand-drawn five-row sprites, no raster editing or device access. The tour emblem
is adapted from the reference supplied by the user; character designs belong
to their respective owners. These are unofficial pixel interpretations.
Run after generate_expansion140.py to extend the base 200 to 230 presets.
"""
import hashlib
import json
import math
from pathlib import Path
import zipfile
from PIL import Image, ImageDraw, ImageSequence
from generate_presets import preview_font

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'public/presets'
W,H,N,DELAY=51,5,48,80
COLORS={'.':(0,0,0),'R':(242,16,65),'W':(255,255,255),'P':(185,65,255),
 'B':(90,190,255),'Y':(255,210,35),'C':(183,109,48),'D':(76,35,20),
 'K':(20,25,40),'F':(255,204,168),'M':(70,225,172),'G':(150,160,178),
 'I':(255,115,187),'O':(255,120,25),'V':(115,100,215)}
# Three separate circles: ring / two horizontal gaps / gaps plus a central slot.
EMBLEM=['.RRRRR...RRRRR...RRRRR.','RRRRRRR................',
        'RRR.RRR.RRRRRRR.RRR.RRR','RRRRRRR................',
        '.RRRRR...RRRRR...RRRRR.']
CHARACTERS={
 'koya':['BB...BB','BVBBBBB','BB.B.BB','.BBVBB.','..BBB..'],
 'rj':['.W...W.','WWWWWWW','WW.W.WW','.WWDWW.','..RRR..'],
 'shooky':['..CCC..','.CCDCC.','CC.C.CC','.CW.WC.','..CCC..'],
 'mang':['.VVVV..','VVVVVBB','V.VBBBB','.VVBBR.','..VVV..'],
 'chimmy':['.YYYYY.','KYWYWYK','KWW.WWK','.WWRWW.','..YYY..'],
 'tata':['.RR.RR.','RRRRRRR','R.RRR.R','.RRYYR.','..BBB..'],
 'cooky':['.I...I.','.II.II.','IIIIIII','I.I.I.I','.IWWWI.'],
 'van':['..GWW..','.GGWWW.','GGKWWKW','.GGWWW.','..GWW..'],
 'suga':['.KKKKKKK.','KKKKFKKKK','KFFKFKFFK','.FFFFFF.','..FFWFF..'],
 'suga_mint':['.MMMMMMM.','MMMMFMMMM','MFFKFKFFM','.FFFFFF.','..FFWFF..'],
 'suga_blond':['.YYYYYYY.','YYYYFYYYY','YFFKFKFFY','.FFFFFF.','..FFWFF..'],
 'performer':['..KK...','..FF.W.','.WWWWK.','WWWW...','.W.W...'],
 'heart':['.II.II.','IIIIIII','IIIIIII','.IIIII.','..III..'],
 'cookie':['..CCC..','.CDCDC.','CCCDCCC','.CDCDC.','..CCC..'],
}
LABELS={
'bts-logo':[
 'Tour logo · sweeping wave|Лого тура · сильная волна|Logo jelajah · ombak kuat|巡演标志 · 强波浪',
 'Tour logo · red parade|Лого тура · красный парад|Logo jelajah · perarakan merah|巡演标志 · 红色巡游',
 'Tour logo · white stage|Лого тура · белая сцена|Logo jelajah · pentas putih|巡演标志 · 白色舞台',
 'Tour logo · spotlight scan|Лого тура · световой проход|Logo jelajah · sorotan bergerak|巡演标志 · 聚光扫过',
 'Tour logo · three signs unite|Лого тура · три знака вместе|Logo jelajah · tiga simbol bersatu|巡演标志 · 三符汇聚',
 'Tour logo · digital glitch|Лого тура · цифровой глитч|Logo jelajah · gangguan digital|巡演标志 · 数字故障',
 'Tour logo · beating lights|Лого тура · пульс огней|Logo jelajah · denyut cahaya|巡演标志 · 灯光脉冲',
 'Tour logo · purple lightsticks|Лого тура · фиолетовые лайтстики|Logo jelajah · lightstick ungu|巡演标志 · 紫色应援棒',
 'Tour logo · orbiting sparks|Лого тура · орбита искр|Logo jelajah · orbit percikan|巡演标志 · 环绕火花',
 'Tour logo · opening curtain|Лого тура · открытие занавеса|Logo jelajah · tirai terbuka|巡演标志 · 幕布开启'],
'bt21':[
 'KOYA · sleepy moonwalk|KOYA · сонная лунная походка|KOYA · langkah bulan mengantuk|KOYA · 困倦月步',
 'RJ · scarf breeze|RJ · шарф на ветру|RJ · selendang ditiup angin|RJ · 围巾微风',
 'SHOOKY · cookie bounce|SHOOKY · прыжки печеньки|SHOOKY · biskut melantun|SHOOKY · 饼干弹跳',
 'MANG · dance floor|MANG · танцпол|MANG · lantai tarian|MANG · 舞池',
 'CHIMMY · sunny dance|CHIMMY · солнечный танец|CHIMMY · tarian ceria|CHIMMY · 阳光舞蹈',
 'TATA · heart parade|TATA · парад сердец|TATA · perarakan hati|TATA · 爱心巡游',
 'COOKY · bunny hops|COOKY · кроличьи прыжки|COOKY · lompatan arnab|COOKY · 兔子跳跃',
 'VAN · space patrol|VAN · космический патруль|VAN · rondaan angkasa|VAN · 太空巡逻',
 'BT21 · friends parade|BT21 · парад друзей|BT21 · perarakan sahabat|BT21 · 好友巡游',
 'BT21 · heart relay|BT21 · эстафета сердец|BT21 · geganti hati|BT21 · 爱心接力'],
'suga':[
 'SUGA · mint portrait|SUGA · мятный пиксельный портрет|SUGA · potret rambut pudina|SUGA · 薄荷发色像素肖像',
 'SUGA · dark-haired portrait|SUGA · портрет с тёмными волосами|SUGA · potret rambut gelap|SUGA · 黑发像素肖像',
 'Agust D · golden portrait|Agust D · золотой пиксельный портрет|Agust D · potret keemasan|Agust D · 金发像素肖像',
 'SUGA · microphone walk|SUGA · выход с микрофоном|SUGA · berjalan dengan mikrofon|SUGA · 麦克风登场',
 'SUGA · piano night|SUGA · ночь у рояля|SUGA · malam piano|SUGA · 钢琴之夜',
 'SUGA and SHOOKY · duet|SUGA и SHOOKY · дуэт|SUGA dan SHOOKY · duet|SUGA 与 SHOOKY · 二重奏',
 'SHOOKY · rolling cookies|SHOOKY · катящиеся печеньки|SHOOKY · biskut berguling|SHOOKY · 滚动饼干',
 'SHOOKY · mischievous grin|SHOOKY · озорная улыбка|SHOOKY · senyuman nakal|SHOOKY · 调皮笑脸',
 'Agust D · stage flames|Agust D · огни сцены|Agust D · api pentas|Agust D · 舞台火焰',
 'SUGA and SHOOKY · purple encore|SUGA и SHOOKY · фиолетовый бис|SUGA dan SHOOKY · encore ungu|SUGA 与 SHOOKY · 紫色安可']}

def draw_sprite(im,rows,x,y=0,blink=False,flip=False,palette=None):
 palette=palette or COLORS
 for yy,row in enumerate(rows):
  if flip:row=row[::-1]
  for xx,c in enumerate(row):
   px,py=round(x)+xx,round(y)+yy
   if c!='.' and 0<=px<W and 0<=py<H:
    im.putpixel((px,py),palette[c])
 # Blink is a deliberate two-pixel face expression, not a random color swap.
 if blink:
  for dx in (2,4):
   px,py=round(x)+dx,round(y)+2
   if 0<=px<W and 0<=py<H:im.putpixel((px,py),COLORS['W'])

def side_lights(im,t,color='P',style=0):
 d=ImageDraw.Draw(im)
 for x in range(W):
  if x<12 or x>38:
   y=round(2+2*math.sin(x*.45+t*math.pi/12))
   if style==0:d.line((x,y,x,4),fill=COLORS[color])
   elif style==1:d.point((x,(x+t//3)%5),fill=COLORS[color])
   else:d.line((x,0,x,4),fill=COLORS[color] if (x+t//2)%6<2 else COLORS['K'])

def logo_scene(k,t):
 im=Image.new('RGB',(W,H),COLORS['W'] if k==2 else COLORS['.']);d=ImageDraw.Draw(im);p=2*math.pi*t/N
 if k==0:
  side_lights(im,t,'R',2);draw_sprite(im,EMBLEM,14+round(7*math.sin(p)))
 elif k==1:
  for base in (-32,0,32,64):draw_sprite(im,EMBLEM,base+t*32/N)
 elif k==2:
  draw_sprite(im,EMBLEM,14+round(6*math.sin(p)))
  for j in range(12):
   x=(j*7+t)%W
   if x<7 or x>43:d.point((x,(j+t//4)%5),fill=COLORS['R'])
 elif k==3:
  side_lights(im,t,'R',0);draw_sprite(im,EMBLEM,14)
  sweep=t*W//N
  for x in range(sweep-2,sweep+2):
   if 0<=x<W:
    for y in range(H):
     if im.getpixel((x,y))==COLORS['R']:im.putpixel((x,y),COLORS['W'])
 elif k==4:
  spread=round(11*(1-math.cos(p))/2)
  for i,dx in enumerate((-spread,0,spread)):
   rows=[row[i*8:i*8+7] for row in EMBLEM];draw_sprite(im,rows,14+i*8+dx)
 elif k==5:
  side_lights(im,t,'P',1)
  for y,row in enumerate(EMBLEM):
   shift=round(3*math.sin(p*4+y)) if t%24<7 else 0
   draw_sprite(im,[row],14+shift,y)
  if t%12<2:d.line((0,t%5,9,t%5),fill=COLORS['W'])
 elif k==6:
  side_lights(im,t,'R',0)
  palette=dict(COLORS);palette['R']=(242,16+32*round(4*(1+math.sin(p*2))/2),65)
  draw_sprite(im,EMBLEM,14,palette=palette)
 elif k==7:
  for x in (0,7,40,47):
   y=round(math.sin(p*2+x)*1);draw_sprite(im,['.P.','PPP','.P.','.W.','.W.'],x,y)
  draw_sprite(im,EMBLEM,14+round(2*math.sin(p)))
 elif k==8:
  draw_sprite(im,EMBLEM,14)
  for j in range(12):
   angle=p+j*math.pi/6;x=round(25+24*math.cos(angle));y=round(2+2*math.sin(angle))
   if x<13 or x>37:d.point((x,y),fill=COLORS['W' if j%2 else 'R'])
  side_lights(im,t,'R',1)
 elif k==9:
  draw_sprite(im,EMBLEM,14)
  edge=round(12*(1+math.sin(p))/2)
  for x in range(edge):d.line((x,0,x,4),fill=COLORS['R']);d.line((50-x,0,50-x,4),fill=COLORS['R'])
  for x in (edge,50-edge):d.line((x,0,x,4),fill=COLORS['W'])
 return im

def bt21_scene(k,t):
 im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im);p=2*math.pi*t/N
 kinds=['koya','rj','shooky','mang','chimmy','tata','cooky','van']
 if k<8:
  kind=kinds[k]
  for j,base in enumerate((-12,3,18,33,48)):
   x=base+t*15/N if k in (0,2,5,7) else base+round(3*math.sin(p+j))
   y=round(math.sin(p*2+j)) if k in (2,3,4,6) else 0
   draw_sprite(im,CHARACTERS[kind],x,y,blink=t%24 in (10,11))
  for j in range(8):
   x=(j*7+t)%W;y=(j+t//4)%H
   if im.getpixel((x,y))==(0,0,0):d.point((x,y),fill=COLORS[['B','R','C','V','Y','R','I','G'][k]])
  if k==1:
   for base in (3,18,33,48):d.line((base+5,4,base+8+round(2*math.sin(p)),4),fill=COLORS['R'])
 elif k==8:
  shift=t*80/N
  for j in range(-1,15):draw_sprite(im,CHARACTERS[kinds[j%8]],j*10-shift,0)
 elif k==9:
  for j,base in enumerate((0,11,22,33,44)):
   kind=kinds[(j+t//12)%8]
   draw_sprite(im,CHARACTERS[kind],base,0)
  x=t*60/N-7;draw_sprite(im,CHARACTERS['heart'],x,round(math.sin(p)))
 return im

def suga_scene(k,t):
 im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im);p=2*math.pi*t/N
 if k in (0,1,2):
  kind=['suga_mint','suga','suga_blond'][k];side_lights(im,t,['M','P','O'][k],0)
  x=21+round(4*math.sin(p));draw_sprite(im,CHARACTERS[kind],x)
  # Microphone at face level, with a moving glint.
  d.line((x+10,2,x+13,2),fill=COLORS['G']);d.point((x+10,1+t//6%2),fill=COLORS['W'])
  for j in (0,1):draw_sprite(im,CHARACTERS['shooky' if k==1 else 'heart'],1+j*43,-int(t//8%2),flip=bool(j))
 elif k==3:
  for j,base in enumerate((-12,4,20,36,52)):
   draw_sprite(im,CHARACTERS['performer'],base+t*16/N,-int((t//6+j)%2))
  for x in range(W):
   if (x+t)%6<2:d.point((x,4),fill=COLORS['P'])
 elif k==4:
  draw_sprite(im,CHARACTERS['suga'],5+round(2*math.sin(p)))
  for x in range(19,47):
   d.line((x,2,x,4),fill=COLORS['W'] if x%4 else COLORS['K'])
   if (x+t//2)%7<2:d.point((x,2),fill=COLORS['P'])
  d.line((18,1,48,1),fill=COLORS['G']);d.point((25+round(10*math.sin(p*2)),1),fill=COLORS['F'])
  d.point((35+round(8*math.cos(p*2)),1),fill=COLORS['F'])
 elif k==5:
  draw_sprite(im,CHARACTERS['suga_mint'],9+round(4*math.sin(p)))
  draw_sprite(im,CHARACTERS['shooky'],33-round(4*math.sin(p)),0,blink=t%24<2)
  draw_sprite(im,CHARACTERS['heart'],22,round(math.sin(p*2)))
  side_lights(im,t,'P',1)
 elif k==6:
  for j,base in enumerate((-12,1,14,27,40,53)):
   kind='shooky' if j%2 else 'cookie';draw_sprite(im,CHARACTERS[kind],base+t*13/N,round(math.sin(p*2+j)),flip=t//12%2==1)
 elif k==7:
  for base in (2,17,32,47):draw_sprite(im,CHARACTERS['shooky'],base+round(2*math.sin(p)),0,blink=t%16<3)
  for j in range(14):
   x=(j*11+t)%W;y=(j+t//3)%H
   if im.getpixel((x,y))==(0,0,0):d.point((x,y),fill=COLORS['C'])
 elif k==8:
  for x in range(W):
   h=round(2+2*math.sin(x*.8+p*3));d.line((x,h,x,4),fill=COLORS['O' if x%3 else 'R'])
  for x in (7,22,37):draw_sprite(im,CHARACTERS['performer'],x+round(2*math.sin(p)),0)
 elif k==9:
  side_lights(im,t,'P',2)
  draw_sprite(im,CHARACTERS['suga'],15+round(3*math.sin(p)))
  draw_sprite(im,CHARACTERS['shooky'],30+round(3*math.sin(p)),0)
  for x in (0,43):draw_sprite(im,CHARACTERS['heart'],x,round(math.sin(p*2)))
 return im

NOTES='''BTS fandom add-on: 30 animations, 51 x 5 RGB, 48 frames, 80 ms, 3.84-second loops.
10 tour-logo animations adapted from the user-supplied three-symbol reference.
10 BT21 character animations. 10 SUGA / Agust D scenes, including SHOOKY.
Unofficial fan-made pixel interpretations. Existing logos and character designs
belong to their respective owners. Portraits are symbolic five-row fan art,
not photographic likenesses. No music, photographs or concert footage included.
Open JSON in ATMOS Pixel Studio for exact RGB frames, or import the individual GIF.
Preview contact sheets are enlarged galleries, not keyboard-import files.
Selecting and previewing are local; hardware upload is a separate explicit action.
'''
def archive(name,entries):
 with zipfile.ZipFile(OUT/name,'w',zipfile.ZIP_DEFLATED) as z:
  for e in entries:
   for field in ('gif','project','poster'):z.write(OUT/e[field],e[field])
  z.writestr('index.json',json.dumps(entries,ensure_ascii=False,indent=2));z.writestr('README.txt',NOTES)

def main():
 entries=[];metrics=[];hashes=set();font=preview_font(16)
 for cat,labels in LABELS.items():
  group=[];previews=[]
  for k,label in enumerate(labels):
   names=dict(zip(('en','ru','ms','zh'),label.split('|')));slug=f'{cat}-{k+1:02}'
   renderer={'bts-logo':logo_scene,'bt21':bt21_scene,'suga':suga_scene}[cat]
   frames=[renderer(k,t) for t in range(N)]
   colors=sorted(set(c for f in frames for c in f.get_flattened_data()));assert len(colors)<=256
   palette=Image.new('P',(1,1));flat=[c for color in colors for c in color];palette.putpalette(flat+[0]*(768-len(flat)))
   quant=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
   quant[0].save(OUT/f'{slug}.gif',save_all=True,append_images=quant[1:],duration=DELAY,loop=0,disposal=1,optimize=False)
   frames[0].save(OUT/f'{slug}.png')
   project=dict(format='atmos-pixel-studio/1',name=names['en'],width=W,height=H,delay=DELAY,frames=[list(f.tobytes()) for f in frames])
   (OUT/f'{slug}.json').write_text(json.dumps(project,separators=(',',':')),encoding='utf-8')
   with Image.open(OUT/f'{slug}.gif') as gif:
    assert gif.info['loop']==0
    decoded=[f.convert('RGB').tobytes() for f in ImageSequence.Iterator(gif) for _ in range(f.info['duration']//DELAY)]
   assert decoded==[f.tobytes() for f in frames],slug
   unique=len(set(decoded));assert unique>=12,(slug,unique)
   digest=hashlib.sha256(b''.join(decoded)).hexdigest();assert digest not in hashes;hashes.add(digest)
   change=sum(sum(a!=b for a,b in zip(frames[t].get_flattened_data(),frames[(t+6)%N].get_flattened_data())) for t in range(N))/N
   assert change>=15,(slug,change)
   metrics.append(dict(id=slug,uniqueFrames=unique,meanChangedPixels480ms=round(change,1),sha256=digest))
   e=dict(id=slug,name=names['en'],names=names,category=cat,description='Unofficial five-row pixel fan art.',frames=N,delay=DELAY,gif=f'{slug}.gif',project=f'{slug}.json',poster=f'{slug}.png')
   group.append(e);entries.append(e);previews.append(frames)
  archive(f'{cat}-10-presets.zip',group)
  sheets=[]
  for t in range(0,N,2):
   sheet=Image.new('RGB',(1120,510),(12,19,30));sd=ImageDraw.Draw(sheet)
   sd.text((22,8),f'{cat.upper()} / 10 ANIMATIONS / 51 x 5 / UNOFFICIAL PIXEL FAN ART',font=font,fill=COLORS['I'])
   for j in range(10):
    x=22+(j%2)*550;y=48+(j//2)*90
    sd.text((x,y),f'{j+1:02}  {group[j]["name"]}',font=font,fill=COLORS['W'])
    sheet.paste(previews[j][t].resize((510,50),Image.Resampling.NEAREST),(x,y+25))
   sheets.append(sheet)
  sheets[0].save(OUT/f'{cat}-preview.png')
  sheets[0].save(OUT/f'{cat}-preview.gif',save_all=True,append_images=sheets[1:],duration=DELAY*2,loop=0,optimize=True)
 old=json.loads((OUT/'index.json').read_text(encoding='utf-8'))
 combined=[e for e in old if e['category'] not in LABELS and e['category']!='suga-names']+entries
 assert len(combined)==230
 (OUT/'index.json').write_text(json.dumps(combined,ensure_ascii=False,indent=2),encoding='utf-8')
 (OUT/'bts-fandom-30-README.txt').write_text(NOTES,encoding='utf-8')
 archive('bts-fandom-30-presets.zip',entries)
 archive('atmos-230-presets.zip',combined)
 (ROOT/'test-results').mkdir(exist_ok=True)
 (ROOT/'test-results/bts-fandom30-validation.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
 print(f'Generated {len(entries)} fan animations; {len(combined)} total. Exact GIF decode, unique sequences and motion verified.')
 print(f'Motion range: {min(m["meanChangedPixels480ms"] for m in metrics)} to {max(m["meanChangedPixels480ms"] for m in metrics)} pixels / 480 ms.')

if __name__=='__main__':main()
