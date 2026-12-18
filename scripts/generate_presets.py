"""Deterministic, original 51x5 pixel animations. Requires Pillow; no network."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageSequence
import math, json, colorsys, zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'public' / 'presets'
OUT.mkdir(parents=True, exist_ok=True)
W, H = 51, 5
TAU = math.tau
WHITE, BLUE, RED = (240,245,255), (20,65,215), (230,30,55)
GOLD, NAVY, CYAN, GREEN = (255,205,45), (8,28,95), (40,210,255), (40,230,110)
FONT = {
 '0':['111','101','101','101','111'],'1':['010','110','010','010','111'],
 'A':['010','101','111','101','101'],'B':['110','101','110','101','110'],
 'C':['111','100','100','100','111'],'D':['110','101','101','101','110'],
 'E':['111','100','110','100','111'],'F':['111','100','110','100','100'],
 'G':['111','100','101','101','111'],'H':['101','101','111','101','101'],
 'I':['111','010','010','010','111'],'J':['001','001','001','101','111'],
 'K':['101','101','110','101','101'],'L':['100','100','100','100','111'],
 'M':['10001','11011','10101','10001','10001'],'N':['1001','1101','1011','1001','1001'],
 'O':['111','101','101','101','111'],'P':['110','101','110','100','100'],
 'R':['110','101','110','101','101'],'S':['111','100','111','001','111'],
 'T':['111','010','010','010','010'],'U':['101','101','101','101','111'],
 'V':['101','101','101','101','010'],'W':['10001','10001','10101','11011','10001'],
 'Y':['101','101','010','010','010'],'X':['101','101','010','101','101'],
 '>':['100','010','001','010','100'],'_':['000','000','000','000','111'],
 '/':['001','001','010','100','100'],'<':['001','010','100','010','001'],
 '{':['011','010','110','010','011'],'}':['110','010','011','010','110'],
 ' ':['00']*5,
}

def preview_font(size):
    for candidate in ('C:/Windows/Fonts/arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/System/Library/Fonts/Supplemental/Arial.ttf', 'DejaVuSans.ttf'):
        try: return ImageFont.truetype(candidate,size)
        except OSError: pass
    raise RuntimeError('Install Arial or DejaVu Sans to render Cyrillic preview labels.')
def rgb(h,v=1): return tuple(round(c*255*v) for c in colorsys.hsv_to_rgb(h%1, .85, 1))
def shade(c,v): return tuple(max(0,min(255,round(a*v))) for a in c)
def blank(c=(0,0,0)): return Image.new('RGB',(W,H),c)
def put(im,x,y,c):
    if 0<=x<W and 0<=y<H: im.putpixel((int(x),int(y)),c)
def sprite(im,pattern,x,y,c):
    for j,row in enumerate(pattern):
        for i,v in enumerate(row):
            if v!='.': put(im,x+i,y+j,c)
def text(im,s,x,c):
    for char in s:
        glyph=FONT[char]
        for y,row in enumerate(glyph):
            for dx,v in enumerate(row):
                if v=='1': put(im,x+dx,y,c(x+dx,y) if callable(c) else c)
        x+=len(glyph[0])+1
def text_width(s): return sum(len(FONT[c][0])+1 for c in s)-1
def flag_ru(x,y): return [WHITE,WHITE,BLUE,RED,RED][y]
HEART=['.##.##.','#######','#######','.#####.','..###..']
CRESCENT=['.###.','##...','##...','##...','.###.']
STAR=['..#..','#.#.#','.###.','#.#.#','..#..']

def draw(kind,t,n):
    p=t/n; im=blank(); d=ImageDraw.Draw(im)
    if kind=='ru-wave':
        for x in range(W):
            for y in range(H): put(im,x,y,shade(flag_ru(x,y),.72+.28*math.sin(TAU*(x/W-p))**2))
    elif kind=='ru-ribbon':
        for x in range(W):
            y=round(1+math.sin(TAU*(x/W-p)))
            for j,c in enumerate([WHITE,BLUE,RED]): put(im,x,y+j,c)
    elif kind=='ru-hearts':
        for x in [-8,3,14,25,36,47,58]:
            for y,row in enumerate(HEART):
                for j,v in enumerate(row):
                    if v=='#': put(im,x+j-(t%11),y,shade(flag_ru(x,y),.7+.3*math.sin(TAU*p)**2))
    elif kind=='ru-code':
        text(im,'RUSSIA',13,lambda x,y:shade(flag_ru(x,y),.7+.3*math.sin(TAU*(p-x/51))**2))
        for x in range(10):
            for y in range(5):
                put(im,x,y,shade(flag_ru(x,y),.5+.5*((x-t)%10)/9))
                put(im,50-x,y,shade(flag_ru(x,y),.5+.5*((x-t)%10)/9))
    elif kind=='my-flag':
        # A visible travelling bend, rather than only subtle brightness modulation.
        # Two-pixel bands survive the five-row display better than thin stripes.
        for x in range(17,W):
            phase=TAU*((x-17)/24-p)
            displacement=1.35*math.sin(phase)
            light=.55+.45*(.5+.5*math.cos(phase-.6))
            for y in range(H):
                stripe=(y-displacement)%4
                put(im,x,y,shade(RED if stripe<2 else WHITE,light))
        d.rectangle((0,0,16,4),fill=NAVY);sprite(im,CRESCENT,1,0,GOLD);sprite(im,STAR,9,0,GOLD)
    elif kind=='my-moon':
        im=blank(NAVY)
        sprite(im,CRESCENT,2,0,GOLD);sprite(im,STAR,10,0,GOLD)
        text(im,'MY',22,WHITE)
        for k in range(8):
            x=35+k*2;y=(k*3)%5;put(im,x,y,shade(GOLD,.3+.7*math.sin(TAU*(p+k/8))**2))
    elif kind=='my-towers':
        for x in range(W):
            h=[1,2,1,3,2,1,2][x%7]
            d.line((x,5-h,x,4),fill=(14,38,77))
        for x in [20,29]:
            d.rectangle((x,1,x+2,4),fill=(90,120,165));put(im,x+1,0,WHITE)
            for y in range(1,5):put(im,x+1,y,shade(CYAN,.3+.7*((t+y*4)%n)/n))
        d.line((23,2,28,2),fill=GOLD)
        put(im,(t*2)%W,4,WHITE);put(im,(t*2-2)%W,4,RED)
        for x in [2,11,38,46]:put(im,x,0,shade(WHITE,.3+.7*math.sin(TAU*(p+x/51))**2))
    elif kind=='my-batik':
        im=blank((5,45,57))
        for x in range(W):
            for y in range(H):
                q=(x+t)%12;dist=abs(q-6)+abs(y-2)
                if dist in (2,4):put(im,x,y,GOLD if dist==4 else (244,85,110))
                elif q in (0,1,11) and y==2:put(im,x,y,(35,170,155))
    elif kind=='my-hibiscus':
        flower=['..#..','#.#.#','.###.','#.#.#','..#..']
        for j,x in enumerate([2,12,22,32,42]):
            sprite(im,flower,x,0,shade((255,45,80),.45+.55*math.sin(TAU*(p+j/5))**2));put(im,x+2,2,GOLD)
            put(im,x+6,3,(20,130,65));put(im,x+7,4,(30,190,80))
    elif kind=='my-wau':
        im=blank((4,22,48));x=round(20+12*math.sin(TAU*p));
        sprite(im,['....#....','..#####..','#########','..#.#.#..','.##...##.'],x,0,GOLD)
        sprite(im,['.........','....#....','..#.#.#..','.........','.........'],x,0,(240,65,135))
        for k in range(6):put(im,(x-3-k*3)%51,round(2+math.sin(TAU*(p+k/6))),shade(CYAN,1-k/7))
    elif kind=='matrix':
        for x in range(W):
            head=(t+(x*7)%n)%8
            for y in range(H):
                tail=(head-y)%8
                if tail<4:put(im,x,y,(130,255,170) if tail==0 else shade(GREEN,.55**tail))
    elif kind=='binary':
        s='010010110101';width=text_width(s)+4;off=t%width
        for start in [-off,width-off]:text(im,s,start,lambda x,y:shade(CYAN,.45+.55*math.sin(TAU*(p+x/51))**2))
    elif kind=='terminal':
        s='> HELLO WORLD';chars=min(len(s),t//3)
        text(im,s[:chars],0,GREEN)
        x=text_width(s[:chars])+2 if chars else 0
        if t%6<3 and x<51:d.line((x,4,min(50,x+2),4),fill=WHITE)
    elif kind=='pacman':
        x=t%51
        for a in range(0,51,5):put(im,a,2,shade(GOLD,.6))
        pattern=['.###.','#####','#####','#####','.###.'] if t%4<2 else ['.###.','###..','##...','###..','.###.']
        for offset in [x,x-51]:sprite(im,pattern,offset,0,GOLD)
        for off,c in [(14,(255,80,120)),(23,CYAN)]:
            for xx in [(x-off)%51,(x-off)%51-51]:
                sprite(im,['.###.','#####','#.#.#','#####','#.#.#'],xx,0,c);put(im,xx+1,2,WHITE);put(im,xx+3,2,WHITE)
    elif kind=='invaders':
        pattern=['.#...#.','..###..','.#####.','#.#.#.#','.#...#.'] if t%8<4 else ['.#...#.','#.###.#','#######','..#.#..','.#...#.']
        for j in range(5):sprite(im,pattern,j*11+(t//4)%4-2,0,[CYAN,GREEN,GOLD,(220,90,255),RED][j])
    elif kind=='snake':
        path=[(x,0) for x in range(51)]+[(50,y) for y in range(1,5)]+[(x,4) for x in range(49,-1,-1)]+[(0,y) for y in range(3,0,-1)]
        head=t*2
        for k in range(18):x,y=path[(head-k)%len(path)];put(im,x,y,shade(GREEN,1-k/22))
        x,y=path[(head+12)%len(path)];put(im,x,y,RED)
    elif kind=='git':
        d.line((0,2,50,2),fill=(25,60,90));d.line((12,2,15,0,30,0,33,2),fill=(90,40,130))
        for x in [4,12,33,45]:put(im,x,2,CYAN)
        for x in [20,27]:put(im,x,0,(200,110,255))
        x=t%51;put(im,x,2,WHITE)
        if 12<=x<=33:put(im,x,max(0,2-min(x-12,33-x)),GOLD)
    elif kind=='network':
        for y in [0,2,4]:
            d.line((0,y,50,y),fill=(10,45,60));head=(t*(1 if y!=2 else -1)+y*9)%51
            for k in range(6):put(im,(head-k)%51,y,shade([CYAN,GOLD,GREEN][y//2],1-k/7))
        for x in [8,25,42]:
            put(im,x,1,(20,75,95));put(im,x,3,(20,75,95))
    elif kind=='cpu':
        text(im,'CPU',2,CYAN)
        for j in range(9):
            h=1+int(4*(.5+.5*math.sin(TAU*(p+j/9))))
            for y in range(5-h,5):
                for dx in [0,1]:put(im,16+j*4+dx,y,GREEN if y>1 else GOLD if y else RED)
    elif kind=='rgb-code':
        text(im,'< CODE />',6,lambda x,y:rgb(p+x/51))
        for x in range(51):
            if (x-t)%17==0:put(im,x,4,rgb(p+x/51))
    return im

SPECS=[
 ('ru-wave','Триколор · волна','Россия',40,100,'Мягкие переливы белого, синего и красного.'),
 ('ru-ribbon','Триколор · лента','Россия',40,80,'Три цветные линии движутся синусоидой.'),
 ('ru-hearts','Триколор · сердца','Россия',44,100,'Бегущие пиксельные сердца в цветах флага.'),
 ('ru-code','RUSSIA · сияние','Россия',40,100,'Пятистрочная надпись и световые дорожки.'),
 ('my-flag','Малайзия · флаг','Малайзия',40,80,'Выразительная бегущая волна: изгиб полос и контрастные переливы; луна и звезда неподвижны.'),
 ('my-moon','Малайзия · луна и звезда','Малайзия',40,100,'Золотые символы и мерцающее ночное небо.'),
 ('my-towers','Куала-Лумпур · ночь','Малайзия',51,100,'Миниатюрные башни-близнецы, огни и движущийся свет.'),
 ('my-batik','Батик · орнамент','Малайзия',48,120,'Движущийся геометрический узор по мотивам батика.'),
 ('my-hibiscus','Bunga Raya · цветение','Малайзия',40,120,'Стилизованные красные цветы гибискуса с золотой серединой.'),
 ('my-wau','Wau Bulan · полёт','Малайзия',48,100,'Пиксельный воздушный змей с цветным орнаментом.'),
 ('matrix','Матрица · цифровой дождь','Гик',40,100,'Зелёные световые следы падают по столбцам.'),
 ('binary','Двоичный поток','ИТ',51,100,'Бегущие нули и единицы в голубом свечении.'),
 ('terminal','Терминал · Hello world','ИТ',48,100,'Печать команды и мигающий курсор.'),
 ('pacman','Аркада · погоня','Гик',51,100,'Жёлтый герой и два призрака на пиксельной дорожке.'),
 ('invaders','Космические гости','Гик',32,120,'Пять разноцветных пришельцев шагают в такт.'),
 ('snake','Змейка · по контуру','Гик',54,80,'Зелёная змейка обходит экран за красной точкой.'),
 ('git','Git · ветка и слияние','ИТ',51,100,'Свет проходит по основной линии и боковой ветке.'),
 ('network','Сеть · пакеты данных','ИТ',51,80,'Три потока данных движутся по своим дорожкам.'),
 ('cpu','CPU · нагрузка','ИТ',40,100,'Пульсирующие столбики загрузки процессора.'),
 ('rgb-code','Код · RGB','ИТ',48,100,'Надпись с плавно меняющимися цветами.'),
]
def generate():
    manifest=[]; previews=[]
    for slug,name,category,n,delay,description in SPECS:
        images=[draw(slug,t,n) for t in range(n)]
        data=[list(im.tobytes()) for im in images]
        project=dict(format='atmos-pixel-studio/1',name=name,width=W,height=H,delay=delay,frames=data)
        (OUT/f'{slug}.json').write_text(json.dumps(project,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
        # One shared palette per animation avoids quantization flicker between frames.
        atlas=Image.new('RGB',(W,H*n))
        for i,im in enumerate(images):atlas.paste(im,(0,i*H))
        palette=atlas.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
        quant=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in images]
        quant[0].save(OUT/f'{slug}.gif',save_all=True,append_images=quant[1:],duration=delay,loop=0,disposal=1,optimize=False)
        images[n//4].save(OUT/f'{slug}.png')
        manifest.append(dict(id=slug,name=name,category=category,description=description,frames=n,delay=delay,gif=f'{slug}.gif',project=f'{slug}.json',poster=f'{slug}.png'))
        previews.append(images)
    (OUT/'index.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    notes='''ATMOS 87 — 20 анимированных пресетов, 51 × 5 RGB.

    В редакторе откройте «Готовые пресеты» и нажмите «Выбрать».
    JSON — точные RGB-кадры для ATMOS Pixel Studio, без потери цвета.
    GIF — для просмотра и импорта; не более 256 цветов на анимацию.
    PNG — неподвижный кадр для каталога.
    GIF и JSON не являются форматом импорта пресетов AETHER.
    Все анимации зациклены. Длительность кадра 80–120 мс, 32–54 кадра.
    Фактический лимит памяти проверяет редактор после подключения клавиатуры.
    Флаги и культурные мотивы стилизованы для пяти строк. В частности,
    14 полос и 14 лучей звезды флага Малайзии нельзя точно передать в 5 пикселях высоты.
    Запись заменяет пользовательскую анимацию; на физическом устройстве пока не проверена.
    Генератор: scripts/generate_presets.py (Pillow). Все рисунки созданы процедурно.
    '''
    notes='\n'.join(line.strip() for line in notes.splitlines()).strip()+'\n'
    (OUT/'README.txt').write_text(notes,encoding='utf-8')
    with zipfile.ZipFile(OUT/'atmos-20-presets.zip','w',zipfile.ZIP_DEFLATED) as z:
        for item in manifest:
            for key in ['gif','project','poster']:z.write(OUT/item[key],item[key])
        z.write(OUT/'README.txt','README.txt');z.write(OUT/'index.json','index.json')
    # A shareable animated contact sheet; labels are outside the device images.
    font=preview_font(16)
    sheetframes=[]
    for t in range(54):
        sheet=Image.new('RGB',(1120,900),(17,27,43));sd=ImageDraw.Draw(sheet)
        for i,(item,ims) in enumerate(zip(manifest,previews)):
            col,row=i%2,i//2;x=24+col*552;y=12+row*88
            sd.text((x,y),f'{i+1:02}  {item["name"]}',fill=(220,230,247),font=font)
            frame=ims[(t*100//item['delay'])%len(ims)].resize((510,50),Image.Resampling.NEAREST)
            sheet.paste(frame,(x,y+25))
        sheetframes.append(sheet)
    sheetframes[27].save(OUT/'catalog.png')
    sheetframes[0].save(OUT/'catalog.gif',save_all=True,append_images=sheetframes[1:],duration=100,loop=0,optimize=True)
    print(f'Generated {len(manifest)} presets in {OUT}')

if __name__ == "__main__":
    generate()
