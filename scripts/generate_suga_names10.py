"""Ten animated nameplates; run after generate_bts_fandom30.py. No device I/O."""
import hashlib
import json
import math
import zipfile
from PIL import Image, ImageDraw, ImageSequence
from generate_presets import text, text_width, preview_font
from generate_bts_fandom30 import ROOT, OUT, W, H, N, DELAY, COLORS, CHARACTERS, draw_sprite

LABELS=[
 'SUGA · neon sweep|SUGA · неоновый проход|SUGA · sapuan neon|SUGA · 霓虹扫光',
 'AGUST D · stage flames|AGUST D · сценическое пламя|AGUST D · api pentas|AGUST D · 舞台火焰',
 'YOONGI · heart wave|YOONGI · волна сердец|YOONGI · gelombang hati|YOONGI · 爱心波浪',
 'MIN YOONGI · name parade|MIN YOONGI · парад имени|MIN YOONGI · perarakan nama|MIN YOONGI · 名字巡游',
 'SUGA and SHOOKY · bounce|SUGA и SHOOKY · прыжки|SUGA dan SHOOKY · lantunan|SUGA 与 SHOOKY · 弹跳',
 'AGUST D · golden spotlight|AGUST D · золотой прожектор|AGUST D · sorotan emas|AGUST D · 金色聚光灯',
 'YOONGI · mint equalizer|YOONGI · мятный эквалайзер|YOONGI · penyama pudina|YOONGI · 薄荷均衡器',
 'SUGA / AGUST D · name change|SUGA / AGUST D · смена имени|SUGA / AGUST D · pertukaran nama|SUGA / AGUST D · 名字切换',
 'YOONGI and SHOOKY · cookie trail|YOONGI и SHOOKY · след печенек|YOONGI dan SHOOKY · jejak biskut|YOONGI 与 SHOOKY · 饼干轨迹',
 'MIN YOONGI · purple ribbon|MIN YOONGI · фиолетовая лента|MIN YOONGI · reben ungu|MIN YOONGI · 紫色彩带']

def render(k,t):
 im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im);p=2*math.pi*t/N
 words=['SUGA','AGUST D','YOONGI','MIN YOONGI','SUGA','AGUST D','YOONGI','SUGA' if t<24 else 'AGUST D','YOONGI','MIN YOONGI']
 word=words[k];width=text_width(word);left=(W-width)//2
 if k==3:
  period=width+14;shift=t*period//N
  for x in (-shift,period-shift):text(im,word,x,COLORS['W'])
  for x in range(W):
   if (x-t)%17<3:
    for y in range(H):
     if im.getpixel((x,y))==COLORS['W']:im.putpixel((x,y),COLORS['P'])
  return im
 # Side accents leave a clear black field behind all five rows of the lettering.
 for x in range(W):
  if x<left-1 or x>left+width:
   if k in (1,5):
    h=round(2+2*math.sin(x*.65+p*3));d.line((x,h,x,4),fill=COLORS['O' if k==1 else 'Y'])
   elif k==6:
    h=round(2+2*math.cos(x+p*2));d.line((x,h,x,4),fill=COLORS['M'])
   else:
    d.point((x,(x+t//3)%5),fill=COLORS['P' if k!=9 else 'I'])
 if k in (0,5):
  text(im,word,left,lambda x,y:COLORS['W' if (x-t*W//N)%W<6 else 'P' if k==0 else 'Y'])
 elif k==1:
  text(im,word,left,lambda x,y:COLORS['W' if (x+y-t//2)%9<3 else 'R'])
 elif k==2:
  text(im,word,left,COLORS['I']);draw_sprite(im,CHARACTERS['heart'],0,round(math.sin(p*2)));draw_sprite(im,CHARACTERS['heart'],44,round(-math.sin(p*2)))
 elif k==4:
  text(im,word,19+round(2*math.sin(p)),COLORS['W']);draw_sprite(im,CHARACTERS['shooky'],4,round(math.sin(p*2)),blink=t%16<2);draw_sprite(im,CHARACTERS['shooky'],40,round(-math.sin(p*2)))
 elif k==6:
  text(im,word,left,lambda x,y:COLORS['W' if (x+t//2)%12<3 else 'M'])
 elif k==7:
  # Hold each complete name, then slide briefly before changing identity label.
  phase=t%24;offset=0 if phase<16 else round((phase-16)*4)
  text(im,word,left+offset,COLORS['W' if t<24 else 'Y'])
  for j in range(10):
   x=(j*7+t)%W
   if x<left-1 or x>left+width:d.point((x,(j+t//2)%5),fill=COLORS['P'])
 elif k==8:
  text(im,word,13,COLORS['W']);draw_sprite(im,CHARACTERS['shooky'],2,0,blink=t%16<2)
  for base in (41,50,59):draw_sprite(im,CHARACTERS['cookie'],base-(t*9//N),round(math.sin(p*2)))
 elif k==9:
  text(im,word,left,lambda x,y:COLORS['W' if abs(y-round(2+2*math.sin(x*.3-p*2)))<1 else 'P'])
 return im

def archive(name,entries):
 with zipfile.ZipFile(OUT/name,'w',zipfile.ZIP_DEFLATED) as z:
  for e in entries:
   for key in ('gif','project','poster'):z.write(OUT/e[key],e[key])
  z.writestr('index.json',json.dumps(entries,ensure_ascii=False,indent=2))
  z.writestr('README.txt','ATMOS Pixel Studio: 51 x 5 RGB GIF and JSON presets. Nameplates use SUGA, AGUST D, YOONGI and MIN YOONGI. Unofficial pixel fan art. Each new nameplate has 48 frames at 80 ms. Use individual GIFs or open JSON for exact RGB. Enlarged preview sheets are not keyboard import files. No keyboard write is performed by generation or preview.\n')

def main():
 entries=[];all_frames=[];hashes=set();metrics=[]
 for k,label in enumerate(LABELS):
  names=dict(zip(('en','ru','ms','zh'),label.split('|')));slug=f'suga-names-{k+1:02}'
  frames=[render(k,t) for t in range(N)]
  colors=sorted(set(c for f in frames for c in f.get_flattened_data()));palette=Image.new('P',(1,1));flat=[c for color in colors for c in color];palette.putpalette(flat+[0]*(768-len(flat)))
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
  assert change>=15,(slug,change);metrics.append(dict(id=slug,uniqueFrames=unique,changedPixels480ms=round(change,1)))
  entries.append(dict(id=slug,name=names['en'],names=names,category='suga-names',description='Animated SUGA / Agust D / Yoongi nameplate.',frames=N,delay=DELAY,gif=f'{slug}.gif',project=f'{slug}.json',poster=f'{slug}.png'));all_frames.append(frames)
 old=json.loads((OUT/'index.json').read_text(encoding='utf-8'));combined=[e for e in old if e['category']!='suga-names']+entries;assert len(combined)==240
 (OUT/'index.json').write_text(json.dumps(combined,ensure_ascii=False,indent=2),encoding='utf-8')
 archive('suga-names-10-presets.zip',entries);archive('atmos-240-presets.zip',combined)
 font=preview_font(16);sheets=[]
 for t in range(0,N,2):
  sheet=Image.new('RGB',(1120,510),(12,19,30));sd=ImageDraw.Draw(sheet);sd.text((22,8),'SUGA / AGUST D / YOONGI / MIN YOONGI — 10 ANIMATED NAMEPLATES',font=font,fill=COLORS['I'])
  for j in range(10):
   x=22+(j%2)*550;y=48+(j//2)*90;sd.text((x,y),f'{j+1:02}  {entries[j]["name"]}',font=font,fill=COLORS['W']);sheet.paste(all_frames[j][t].resize((510,50),Image.Resampling.NEAREST),(x,y+25))
  sheets.append(sheet)
 sheets[0].save(OUT/'suga-names-preview.png');sheets[0].save(OUT/'suga-names-preview.gif',save_all=True,append_images=sheets[1:],duration=DELAY*2,loop=0,optimize=True)
 (ROOT/'test-results/suga-names-validation.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
 print('10 name animations generated and decoded exactly; 240 presets total.');print(json.dumps(metrics))

if __name__=='__main__':main()
