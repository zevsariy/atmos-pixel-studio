"""40 original, animated 51x5 Malaysia motifs. Offline; never opens USB."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageSequence
import json, math, zipfile
from generate_presets import FONT, text, text_width, sprite, CRESCENT, STAR, HEART, preview_font

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'public/presets'; OUT.mkdir(exist_ok=True)
W,H,N,DELAY=51,5,48,80
RED=(255,35,55); WHITE=(255,250,230); GOLD=(255,204,30)
CYAN=(20,220,255); GREEN=(55,245,95); PINK=(255,65,160)
NAVY=(0,5,28); BLACK=(0,0,0)
def sprite(im,pattern,x,y,color):
 d=ImageDraw.Draw(im)
 for yy,row in enumerate(pattern):
  for xx,v in enumerate(row):
   if v!='.':d.point((x+xx,y+yy),fill=color)

def text(im,label,x,color):
 d=ImageDraw.Draw(im)
 for c in label:
  glyph=FONT[c]
  for y,row in enumerate(glyph):
   for xx,v in enumerate(row):
    if v=='1':d.point((x+xx,y),fill=color)
  x+=len(glyph[0])+1

FONT.update({'2':['111','001','111','100','111'],'3':['111','001','111','001','111'],
 '4':['101','101','111','001','001'],'6':['111','100','111','101','111'],
 '7':['111','001','010','010','010'],'8':['111','101','111','101','111'],
 '9':['111','101','111','001','111'],'!':['1','1','1','0','1']})

# Every motif is a deliberate five-row silhouette, rather than a resized photograph.
SHAPES={
 'towers':['..#.....#..','.###...###.','.###...###.','.#########.','#####.#####'],
 'tower':['.....#.....','...#####...','....###....','.....#.....','....###....'],
 'bridge':['.#.......#.','###.....###','.#.##.##.#.','###########','.#.......#.'],
 'steps':['.....###...','....####...','...#####...','..######...','###########'],
 'house':['...#####...','..#######..','###########','..#..#..#..','..#######..'],
 'boat':['.....#.....','.....###...','.....#####.','###########','.#########.'],
 'mountain':['.....#.....','....###....','..#.####...','.#########.','###########'],
 'flower':['..##.##..','.#######.','###.#.###','.#######.','..##.##..'],
 'kite':['....#....','..#####..','#########','..#.#.#..','.##...##.'],
 'ketupat':['....#....','...###...','..#####..','...###...','....#.#..'],
 'drum':['..#####..','.#######.','.#.....#.','.#######.','..#####..'],
 'gong':['...###...','..#####..','..##.##..','..#####..','...###...'],
 'top':['....#....','..#####..','.#######.','..#####..','....#....'],
 'lantern':['..#####..','..#.#.#..','..#####..','...###...','....#....'],
 'bird':['......####.','.....######','###.####...','.######....','...##......'],
 'tiger':['##.....##','#########','##.#.#.##','#########','..#####..'],
 'turtle':['....###....','.#.#####.#.','###########','.#.#####.#.','....###....'],
 'palm':['.###.###.','#########','..#####..','....#....','....#....'],
 'fish':['..####..#','.########','#########','.########','..####..#'],
 'monkey':['###...###','#########','##.#.#.##','.#######.','..#...#..'],
 'rice':['....#....','...###...','..#####..','.#######.','#########'],
 'skewer':['.##.##.##..','###########','.##.##.##..','...........','###########'],
 'cup':['.#######...','.##...##.##','.##...##..#','.#######.##','..#####....'],
 'durian':['..#.#.#..','.#######.','#########','.#######.','..#.#.#..'],
 'bowl':['...........','.#.#.#.#.#.','###########','.#########.','..#######..'],
 'roti':['...#####...','.#########.','###########','.#########.','...#####...'],
 'cake':['...#####...','..#######..','..#######..','.#########.','###########'],
}

# slug, display title, short label, motif, motion, accent
SPECS=[
 ('flag-surf','Флаг · сильная волна','', 'flag','wave',GOLD),
 ('flag-parade','Флаг · парад флажков','', 'flag','parade',GOLD),
 ('flag-fold','Флаг · складки','', 'flag','fold',GOLD),
 ('flag-ribbon','Флаг · летящая лента','', 'flag','ribbon',GOLD),
 ('merdeka','MERDEKA · праздник','MERDEKA','moon','burst',GOLD),
 ('malaysia','MALAYSIA · бегущая надпись','MALAYSIA','moon','travel',GOLD),
 ('jalur','JALUR · полосы славы','JALUR','moon','wave',GOLD),
 ('love-my','MY · сердца','MY','heart','parade',RED),
 ('petronas','Петронас · башни и прожекторы','KL','towers','scan',CYAN),
 ('kl-tower','Куала-Лумпур · телебашня','KL TOWER','tower','scan',GOLD),
 ('penang','Пенанг · мост','PENANG','bridge','travel',CYAN),
 ('melaka','Мелака · красные дома','MELAKA','house','parade',RED),
 ('batu','Batu Caves · цветные ступени','BATU','steps','rise',GOLD),
 ('langkawi','Лангкави · море и лодка','LANGKAWI','boat','sail',CYAN),
 ('sabah','Сабах · Кинабалу','SABAH','mountain','scan',GREEN),
 ('sarawak','Саравак · длинный дом','SARAWAK','house','travel',GOLD),
 ('bunga-raya','Bunga Raya · раскрытие','BUNGA','flower','bloom',RED),
 ('wau-bulan','Wau Bulan · полёт','WAU','kite','sail',PINK),
 ('batik-dance','Батик · танец ромбов','BATIK','pattern','diamond',PINK),
 ('songket','Сонгкет · золотое плетение','SONGKET','pattern','weave',GOLD),
 ('ketupat','Кетупат · качающиеся плетёнки','KETUPAT','ketupat','swing',GREEN),
 ('kompang','Компанґ · ритм барабанов','KOMPANG','drum','beat',GOLD),
 ('gasing','Гасинг · вращающийся волчок','GASING','top','spin',PINK),
 ('raya','RAYA · праздничные огни','RAYA','lantern','burst',GREEN),
 ('hornbill','Птица-носорог · полёт','BORNEO','bird','fly',GOLD),
 ('harimau','Малайский тигр · бег','HARIMAU','tiger','run',GOLD),
 ('penyu','Морская черепаха · заплыв','PENYU','turtle','swim',GREEN),
 ('tropics','Тропики · ветер в пальмах','MY PALM','palm','swing',GREEN),
 ('reef','Малайзия · рыбы рифа','MY REEF','fish','swim',CYAN),
 ('orangutan','Борнео · орангутан','BORNEO','monkey','swing',(255,120,25)),
 ('rafflesia','Раффлезия · огромный цветок','BORNEO','flower','bloom',(255,90,35)),
 ('monsoon','Малайзия · ливень','MY RAIN','rain','rain',CYAN),
 ('nasi-lemak','Наси лемак · пар над рисом','NASI','rice','steam',GREEN),
 ('satay','Сатай · огонь гриля','SATAY','skewer','grill',GOLD),
 ('teh-tarik','Те тарик · переливание чая','TEH','cup','pour',(255,165,65)),
 ('durian','Дуриан · вращение','DURIAN','durian','spin',GREEN),
 ('laksa','Лакса · горячая лапша','LAKSA','bowl','steam',RED),
 ('roti-canai','Роти чанай · подбрасывание','ROTI','roti','flip',GOLD),
 ('cendol','Чендол · ледяной десерт','CENDOL','bowl','rain',GREEN),
 ('kuih','Куих · разноцветные слои','KUIH','cake','rise',PINK),
]

def pattern(motif,t):
 if motif=='moon': return CRESCENT
 if motif=='heart': return HEART
 return SHAPES.get(motif,STAR)

def render(spec,t):
 _,_,label,motif,mode,color=spec
 p=t/N; phase=math.tau*p
 im=Image.new('RGB',(W,H),BLACK); d=ImageDraw.Draw(im)
 if motif=='flag':
  if mode=='parade':
   for base in range(-18,70,18):
    x=base-(t*18//N)
    for dx in range(16):
     for y in range(H):
      if 0<=x+dx<W:im.putpixel((x+dx,y),NAVY if dx<6 else (RED if y%2==0 else WHITE))
    sprite(im,CRESCENT,x,0,GOLD)
   return im
  for x in range(15,W):
   wave=round(2*math.sin(phase-(x-15)/3))
   for y in range(H):
    if mode=='ribbon':
     c=[RED,WHITE,RED][(y-wave)%3] if abs(y-2-wave)<2 else BLACK
    elif mode=='fold':c=RED if (y+wave+x//5+t//3)%4<2 else WHITE
    else:c=RED if (y-wave)%4<2 else WHITE
    im.putpixel((x,y),c)
  d.rectangle((0,0,14,4),fill=NAVY)
  sprite(im,CRESCENT,1,0,GOLD);sprite(im,STAR,8,0,GOLD)
  return im

 # Left stage has 16 pixels; right stage is a legible label on black.
 stage=Image.new('RGB',(16,5),BLACK); sd=ImageDraw.Draw(stage)
 shape=pattern(motif,t); width=len(shape[0]); x=round((16-width)/2+2*math.sin(phase)); y=0
 if mode in ('travel','parade','sail','swim','fly','run'):
  x=round((16-width)*(.5+.5*math.sin(phase)))
  sprite(stage,shape,x,y,color)
 else:sprite(stage,shape,x,y,color)
 if mode=='scan':
  # Tall bright beams sweep through the silhouette, stars cross the scene.
  for bx in [t*16//N,(t*16//N+8)%16]:
   sd.line((bx,0,bx,4),fill=WHITE)
 elif mode in ('bloom','spin','flip','beat'):
  factor=(.35+.65*abs(math.cos(phase))) if mode!='beat' else (.55+.45*(1-((t%12)/12)))
  sw=max(3,round(width*factor)); sh=5 if mode!='flip' else max(1,round(5*abs(math.cos(phase))))
  icon=Image.new('RGB',(width,5));sprite(icon,shape,0,0,color)
  icon=icon.resize((sw,sh),Image.Resampling.NEAREST)
  stage=Image.new('RGB',(16,5));stage.paste(icon,((16-sw)//2,(5-sh)//2));sd=ImageDraw.Draw(stage)
  if mode=='bloom':sd.point((8,2),fill=GOLD)
 elif mode in ('diamond','weave'):
  for xx in range(16):
   for yy in range(5):
    a=(xx-t//2)%8;b=abs(yy-2)
    on=(min(a,8-a)+b)%4==0 if mode=='diamond' else (xx+yy*2-t//2)%5<2
    stage.putpixel((xx,yy),color if on else NAVY)
 elif mode=='swing':
  shifted=Image.new('RGB',(16,5))
  for yy in range(5):
   offset=round(2*math.sin(phase+yy*.7))
   shifted.paste(stage.crop((0,yy,16,yy+1)),(offset,yy))
  stage=shifted;sd=ImageDraw.Draw(stage)
 elif mode=='pour':
  sd.line((2,0,5+round(3*math.sin(phase)),3),fill=WHITE)
 elif mode in ('steam','grill','rain'):
  for k in range(5):
   xx=(k*3+t//3)%16; yy=(k+t//2)%5
   sd.point((xx,4-yy if mode!='rain' else yy),fill=WHITE if mode!='grill' else RED)
 elif mode=='rise':
  for yy in range(5):
   for xx in range(16):
    if stage.getpixel((xx,yy))!=BLACK:stage.putpixel((xx,yy),[RED,GOLD,GREEN,CYAN,PINK][(yy+t//3)%5])
 elif mode=='burst':
  r=t%12//2
  for dx,dy in [(1,0),(-1,0),(1,1),(-1,1),(0,-1)]:
   sd.line((8+dx*r,2+dy*r,8+dx*(r+1),2+dy*(r+1)),fill=WHITE)
 if motif=='tiger':
  for xx in range(0,16,3):
   if stage.getpixel((xx,2))!=BLACK:stage.putpixel((xx,2),BLACK)
 if mode in ('swim','sail'):sd.line(((t//2)%16,4,min(15,(t//2)%16+4),4),fill=CYAN)
 if mode in ('fly','run'):
  sd.line((x+3,0 if t%12<6 else 4,x+6,1 if t%12<6 else 3),fill=WHITE)
 im.paste(stage,(0,0))
 labelim=Image.new('RGB',(33,5),BLACK); lw=text_width(label)
 if lw<=29:
  lx=(33-lw)//2+round(2*math.sin(phase))
  text(labelim,label,lx,WHITE)
 else:
  period=lw+9;offset=t*period//N
  for base in (-offset,period-offset):text(labelim,label,base,WHITE)
 # High-contrast moving accent travels across glyphs, never hides their outlines.
 for xx in range(33):
  if (xx-t*33//N)%16<4:
   for yy in range(5):
    if labelim.getpixel((xx,yy))!=BLACK:labelim.putpixel((xx,yy),color)
 im.paste(labelim,(18,0))
 return im

def main():
 entries=[];all_frames=[];metrics=[]
 for spec in SPECS:
  slug='my40-'+spec[0];frames=[render(spec,t) for t in range(N)]
  assert len({f.tobytes() for f in frames})>=12,slug
  proj=dict(format='atmos-pixel-studio/1',name=spec[1],width=W,height=H,delay=DELAY,frames=[list(f.tobytes()) for f in frames])
  (OUT/(slug+'.json')).write_text(json.dumps(proj,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
  atlas=Image.new('RGB',(W,H*N))
  for i,f in enumerate(frames):atlas.paste(f,(0,i*H))
  pal=atlas.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
  quant=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in frames]
  quant[0].save(OUT/(slug+'.gif'),save_all=True,append_images=quant[1:],duration=DELAY,loop=0,disposal=1,optimize=False)
  frames[0].save(OUT/(slug+'.png'))
  # Decode saved GIF and compare every frame to RGB source, including duration.
  with Image.open(OUT/(slug+'.gif')) as gif:
   decoded=[(f.convert('RGB').tobytes(),f.info.get('duration')) for f in ImageSequence.Iterator(gif)]
   assert all(delay%DELAY==0 for _,delay in decoded),slug
   expanded=[b for b,delay in decoded for _ in range(delay//DELAY)]
   assert expanded==[f.tobytes() for f in frames],slug
  changed=[]
  for i in range(N):
   a=list(frames[i].get_flattened_data());b=list(frames[(i+6)%N].get_flattened_data())
   changed.append(sum(x!=y for x,y in zip(a,b)))
  metrics.append({'id':slug,'uniqueFrames':len({f.tobytes() for f in frames}),'meanChangedPixels480ms':round(sum(changed)/N,1)})
  entries.append(dict(id=slug,name=spec[1],category='Малайзия',description='Малайзия +40 · '+{'wave':'Крупная движущаяся волна.','parade':'Непрерывный парад силуэтов.'}.get(spec[4],'Крупный движущийся мотив и контрастные акценты.'),frames=N,delay=DELAY,gif=slug+'.gif',project=slug+'.json',poster=slug+'.png'))
  all_frames.append(frames)
 old=json.loads((OUT/'index.json').read_text(encoding='utf-8'))
 combined=[e for e in old if not e['id'].startswith('my40-')]+entries
 (OUT/'index.json').write_text(json.dumps(combined,ensure_ascii=False,indent=2),encoding='utf-8')
 (OUT/'malaysia-40-index.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
 notes='''Малайзия +40 — 40 новых авторских процедурных анимаций для ATMOS Pixel Studio.
51 × 5 RGB, 48 кадров, 80 мс/кадр, 3.84 секунды, бесконечный цикл.
JSON — точные кадры для нашего редактора. GIF — импорт через «Загрузить GIF».
Это не формат пресетов AETHER и не прошивка. Для загрузки в устройство используется отдельная кнопка редактора.
На клавиатуру ничего не записывалось. Аппаратный лимит проверяется редактором при подключении.
Мотивы сильно стилизованы для пяти строк; подписи помогают их узнавать.
Флаг не воспроизводит точно 14 полос и 14 лучей звезды на столь низком разрешении.
Четыре обзорных GIF показывают все 40 анимаций крупно, по 10 на страницу; не загружайте обзоры на клавиатуру.
'''
 (OUT/'malaysia-40-README.txt').write_text(notes,encoding='utf-8')
 font=preview_font(18)
 for page in range(4):
  sheets=[]
  for t in range(N):
   sheet=Image.new('RGB',(1120,510),(12,19,30));sd=ImageDraw.Draw(sheet)
   sd.text((22,8),f'MALAYSIA +40 / {page+1} OF 4 / 51 x 5 PIXELS',font=font,fill=GOLD)
   for j in range(10):
    i=page*10+j;x=22+(j%2)*550;y=48+(j//2)*90
    sd.text((x,y),f'{i+1:02}  {entries[i]["name"]}',font=font,fill=WHITE)
    sheet.paste(all_frames[i][t].resize((510,50),Image.Resampling.NEAREST),(x,y+25))
   sheets.append(sheet)
  sheets[0].save(OUT/f'malaysia-40-preview-{page+1}.png')
  sheets[0].save(OUT/f'malaysia-40-preview-{page+1}.gif',save_all=True,append_images=sheets[1:],duration=DELAY,loop=0,optimize=True)
 with zipfile.ZipFile(OUT/'malaysia-40-presets.zip','w',zipfile.ZIP_DEFLATED) as z:
  for e in entries:
   for k in ('gif','project','poster'):z.write(OUT/e[k],e[k])
  z.write(OUT/'malaysia-40-index.json','index.json');z.write(OUT/'malaysia-40-README.txt','README.txt')
 with zipfile.ZipFile(OUT/'atmos-60-presets.zip','w',zipfile.ZIP_DEFLATED) as z:
  for e in combined:
   for k in ('gif','project','poster'):z.write(OUT/e[k],e[k])
  z.write(OUT/'index.json','index.json');z.write(OUT/'malaysia-40-README.txt','MALAYSIA-40.txt')
 (ROOT/'test-results').mkdir(exist_ok=True)
 (ROOT/'test-results/malaysia-40-validation.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
 print(f'Generated {len(entries)} new presets; {len(combined)} total. GIFs decoded and compared to every source frame.')
 print(f'Motion: {min(m["meanChangedPixels480ms"] for m in metrics)} to {max(m["meanChangedPixels480ms"] for m in metrics)} changed pixels per 480 ms, out of 255.')

if __name__=='__main__':main()
