"""Original, text-free, pixel-first scenes. Run after the two legacy generators.

No device access. Pillow is only needed to regenerate assets, not to run Studio.
"""
import colorsys
import hashlib
import json
import math
from pathlib import Path
import zipfile
from PIL import Image, ImageDraw, ImageSequence
from generate_presets import preview_font

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'public/presets'
W, H, N, DELAY = 51, 5, 48, 80
BLACK=(0,0,0); WHITE=(255,255,255); GOLD=(255,200,30); RED=(255,40,60)
CYAN=(20,220,255); GREEN=(40,240,100); PURPLE=(180,70,255); PINK=(255,80,170)
PALETTE=[BLACK,WHITE,GOLD,RED,CYAN,GREEN,PURPLE,PINK,(20,35,90),(30,70,190),(255,110,30),(80,40,20)]
SPRITES={
 'stick':['.WWW.','WWWWW','.WWW.','..W..','..W..'],
 'person':['..W..','.WWW.','W.W.W','..W..','.W.W.'],
 'heart':['.WW.WW.','WWWWWWW','WWWWWWW','.WWWWW.','..WWW..'],
 'tower':['..W..','.WWW.','..W..','.WWW.','WWWWW'],
 'panda':['WW...WW','WWWWWWW','W.WWW.W','WW.W.WW','.WWWWW.'],
 'bamboo':['W..W..W','WW.W.WW','W.WW..W','WW.WW.W','W..W.WW'],
 'dragon':['..WW.W..W.','WWWWWWWWW.','W.W..WW.WW','..WWWW.W..','.W..W...W.'],
 'lantern':['..W..','.WWW.','WWWWW','.WWW.','..W..'],
 'boat':['..W...','..WW..','..WWW.','WWWWWW','.WWWW.'],
 'train':['WWWWWWWW.','W.W.W.WWW','WWWWWWWWW','.W.W.W.W.','.........'],
 'tea':['...W....','.WWWWW.W','.W...WWW','.WWWWW..','WWWWWWW.'],
 'chili':['....W','.WWWW','WWWW.','WWW..','W....'],
 'fan':['WWWWWWW','.WWWWW.','..WWW..','...W...','...W...'],
 'bridge':['...WWWWW...','..W.....W..','.W.......W.','WWWWWWWWWWW','W..W...W..W'],
 'dumpling':['...W...','.WWWWW.','WWWWWWW','W.W.W.W','.WWWWW.'],
 'mask':['WWWWWWW','W.WWW.W','WW.W.WW','.W.W.W.','..WWW..'],
 'rocket':['...W...','..WWW..','WWWWWWW','.WWWWW.','W.W.W.W'],
 'planet':['..WWW....','.WWWWWWW.','WWWWWWW..','..WWWWW..','...WWW...'],
 'ufo':['..WWW..','.WWWWW.','WWWWWWW','.W.W.W.','..W.W..'],
 'star':['..W..','W.W.W','.WWW.','WWWWW','.W.W.'],
 'satellite':['WW...WW','WW.W.WW','..WWW..','WW.W.WW','WW...WW'],
 'astronaut':['.WWW.','W.W.W','.WWW.','WWWWW','W...W'],
 'fish':['..WWW...','WWWWWW.W','WWWWWWWW','WWWWWW.W','..WWW...'],
 'whale':['..WWWWW..','.WWWWWWW.','WWWWWWWWW','WWWWWWWW.','..WWWW...'],
 'jelly':['..WWW..','.WWWWW.','WWWWWWW','.W.W.W.','W.W.W.W'],
 'crab':['W.....W','W.WWW.W','.WWWWW.','WWWWWWW','W.W.W.W'],
 'turtle':['...WWW...','.WWWWWWW.','WWWWWWWWW','.WWWWWWW.','..W...W..'],
 'shark':['....W....','...WW....','WWWWWWWWW','.WWWWWWW.','..W...W..'],
 'octopus':['..WWW..','.WWWWW.','.W.W.W.','WWWWWWW','W.W.W.W'],
 'seahorse':['.WWW.','WW.W.','.WW..','..WW.','.WW..'],
 'shell':['W.W.W.W','WWWWWWW','.WWWWW.','..WWW..','...W...'],
 'coral':['W.W.W.W','WWW.WWW','.WWWWW.','..WWW..','...W...'],
 'cat':['W...W','WWWWW','W.W.W','.WWW.','W.W.W'],
 'dog':['W...WW','WWWWW.','W.W.W.','.WWWW.','W..W.W'],
 'rabbit':['W.W..','W.W..','WWWWW','W.W.W','.WWW.'],
 'fox':['W.....W','WW...WW','WWWWWWW','.W.W.W.','..WWW..'],
 'bird':['W.....W','.W...W.','..WWW..','...WW..','....W..'],
 'butterfly':['WW.W.WW','WWWWWWW','.WWWWW.','WWWWWWW','WW.W.WW'],
 'frog':['.W...W.','WWWWWWW','W.WWW.W','.WWWWW.','WW...WW'],
 'snake':['..WW...WW','.W..W.W..','W....W...','.........','.........'],
 'elephant':['..WWWWW.','.WWWWWWW','WWWWWWWW','W.WWWWW.','W.W..W..'],
 'horse':['...W.W..','..WWWWW.','WWWWWWW.','.WWWWW..','W.W.W.W.'],
 'owl':['W...W','WWWWW','W.W.W','WWWWW','.W.W.'],
 'bee':['..W.W..','.WWWWW.','WWWWWWW','.WWWWW.','..W.W..'],
 'snail':['..WWW..','.W.W.W.','.WWWWW.','WWWWWWW','WWWWWWW'],
 'bat':['W.....W','WW.W.WW','WWWWWWW','.WWWWW.','..W.W..'],
 'penguin':['.WWW.','WWWWW','W.W.W','W.W.W','WWWWW'],
 'duck':['...WWW.','...W.WW','WWWWWW.','.WWWWW.','..WWW..'],
 'spider':['W.W.W.W','.WWWWW.','WWWWWWW','.WWWWW.','W.W.W.W'],
 'alien':['.W...W.','..WWW..','.W.W.W.','WWWWWWW','W.W.W.W'],
 'ship':['...W...','...W...','W.WWW.W','WWWWWWW','.W.W.W.'],
 'ghost':['.WWWWW.','WWWWWWW','W.W.W.W','WWWWWWW','W.W.W.W'],
 'gem':['.WWWWW.','WWWWWWW','.WWWWW.','..WWW..','...W...'],
 'cherry':['..WW.WW','..W.W..','.WW.WW.','WWW.WWW','.W...W.'],
 'key':['.WWW....','W.WWWWWW','.WWW.W.W','........','........'],
 'sword':['....W','...WW','W.WW.','.WW..','W.W..'],
 'chest':['.WWWWW.','WWWWWWW','WWW.WWW','WWWWWWW','.WWWWW.'],
 'flame':['...W...','.W.W.W.','.WWWWW.','WWWWWWW','.WWWWW.'],
 'cloud':['..WWW....','.WWWWWWW.','WWWWWWWWW','.WWWWWWW.','.........'],
}
# Labels in English / Russian / Malay / Simplified Chinese.
NAMES={
'bts':[
 'ARMY lightstick wave|Волна лайтстиков ARMY|Gelombang lightstick ARMY|ARMY 应援棒波浪',
 'Seven on stage|Семеро на сцене|Tujuh di pentas|七人舞台','Purple ocean|Фиолетовый океан|Lautan ungu|紫色海洋','Concert laser sweep|Концертные лазеры|Laser konsert|演唱会激光','Confetti storm|Вихрь конфетти|Ribut konfeti|彩纸风暴','Seven dancing silhouettes|Семь танцующих силуэтов|Tujuh siluet menari|七人舞动剪影','Encore hearts|Сердца на бис|Hati encore|安可爱心','Stadium spotlights|Прожекторы стадиона|Lampu stadium|体育场聚光灯','KL towers in purple|Башни КЛ в фиолетовом|Menara KL ungu|吉隆坡紫色双塔','Malaysia concert flag|Флаг Малайзии на концерте|Bendera konsert Malaysia|马来西亚演唱会旗帜','Lightstick relay|Эстафета лайтстиков|Geganti lightstick|应援棒接力','Seven star orbit|Орбита семи звёзд|Orbit tujuh bintang|七星轨道','Purple butterfly flight|Фиолетовые бабочки|Rama-rama ungu|紫蝶飞舞','Drum pulse|Пульс барабана|Denyut dram|鼓点脉冲','Stage fireworks|Сценический фейерверк|Bunga api pentas|舞台烟花','Ribbon dance|Танец лент|Tarian reben|彩带之舞','Heart lightsticks|Лайтстики-сердца|Lightstick hati|爱心应援棒','Moving stage platforms|Движущаяся сцена|Pelantar pentas bergerak|移动舞台','Audience wave|Волна зрителей|Gelombang penonton|观众人浪','ARIRANG finale sparks|Искры финала ARIRANG|Percikan akhir ARIRANG|ARIRANG 终场火花'],
'china':[
 'Chengdu panda parade|Парад панд Чэнду|Perarakan panda Chengdu|成都熊猫巡游','Panda in bamboo|Панда в бамбуке|Panda dalam buluh|竹林熊猫','Shanghai skyline|Огни Шанхая|Latar langit Shanghai|上海天际线','Oriental Pearl lights|Огни Восточной жемчужины|Cahaya Oriental Pearl|东方明珠灯光','Huangpu river boats|Лодки на Хуанпу|Bot Sungai Huangpu|黄浦江游船','Lantern festival|Праздник фонарей|Pesta tanglung|灯会','Dragon dance|Танец дракона|Tarian naga|舞龙','Sichuan hotpot|Сычуаньский хот-пот|Hotpot Sichuan|四川火锅','Chengdu tea steam|Чай в Чэнду|Wap teh Chengdu|成都茶香','Shanghai maglev|Шанхайский маглев|Maglev Shanghai|上海磁悬浮','Sichuan face changing|Сычуаньская смена масок|Pertukaran wajah Sichuan|川剧变脸','Red fan dance|Танец красных вееров|Tarian kipas merah|红扇舞','Bamboo breeze|Бамбуковый ветер|Bayu buluh|竹林微风','Shanghai bridge traffic|Мосты Шанхая|Trafik jambatan Shanghai|上海桥上车流','Xiaolongbao steam|Пар сяолунбао|Wap xiaolongbao|小笼包热气','Koi pond|Пруд с карпами|Kolam koi|锦鲤池','Chengdu rain umbrellas|Зонтики Чэнду|Payung hujan Chengdu|成都雨伞','Shanghai neon reflections|Неоновые отражения Шанхая|Pantulan neon Shanghai|上海霓虹倒影','Dragon boat race|Гонки драконьих лодок|Lumba bot naga|龙舟竞渡','Panda and lanterns|Панда и фонари|Panda dan tanglung|熊猫与灯笼'],
'space':[
 'Rocket launch|Старт ракеты|Pelancaran roket|火箭发射','Ringed planet|Планета с кольцами|Planet bergelang|环形行星','UFO patrol|Патруль НЛО|Rondaan UFO|飞碟巡航','Meteor shower|Метеорный дождь|Hujan meteor|流星雨','Satellite flyby|Пролёт спутника|Lintasan satelit|卫星掠过','Spacewalk|Выход в космос|Berjalan di angkasa|太空漫步','Comet tail|Хвост кометы|Ekor komet|彗星尾迹','Binary stars|Двойная звезда|Bintang kembar|双星','Lunar rover|Луноход|Rover bulan|月球车','Solar flare|Солнечная вспышка|Suar suria|太阳耀斑','Warp tunnel|Гипертуннель|Terowong warp|曲速隧道','Galaxy spiral|Спираль галактики|Lingkaran galaksi|银河旋臂','Asteroid belt|Пояс астероидов|Jalur asteroid|小行星带','Alien signal|Сигнал пришельцев|Isyarat makhluk asing|外星信号','Moon phases|Фазы Луны|Fasa bulan|月相','Orbital docking|Стыковка на орбите|Dok orbit|轨道对接','Aurora curtains|Полярное сияние|Tirai aurora|极光帷幕','Supernova bloom|Вспышка сверхновой|Letusan supernova|超新星绽放','Starship fleet|Флот звездолётов|Armada kapal angkasa|星舰编队','Black hole lens|Линза чёрной дыры|Kanta lohong hitam|黑洞引力透镜'],
'ocean':[
 'Tropical fish school|Стайка тропических рыб|Kumpulan ikan tropika|热带鱼群','Whale migration|Миграция китов|Migrasi paus|鲸群迁徙','Jellyfish pulse|Пульс медуз|Denyut obor-obor|水母脉动','Crab shuffle|Танец крабов|Tarian ketam|螃蟹横行','Sea turtle swim|Морские черепахи|Penyu berenang|海龟游泳','Shark patrol|Патруль акул|Rondaan jerung|鲨鱼巡游','Octopus dance|Танец осьминогов|Tarian sotong kurita|章鱼舞蹈','Seahorse drift|Дрейф морских коньков|Hanyutan kuda laut|海马漂游','Pearl shells|Жемчужные раковины|Cangkerang mutiara|珍珠贝壳','Coral garden|Коралловый сад|Taman karang|珊瑚花园','Breaking surf|Морской прибой|Ombak pecah|碎浪','Deep bubbles|Глубинные пузыри|Buih laut dalam|深海气泡','Sailing regatta|Парусная регата|Regata layar|帆船赛','Submarine passage|Проход субмарины|Lintasan kapal selam|潜艇航行','Bioluminescent tide|Светящийся прилив|Pasang biopendar|荧光潮汐','Flying fish|Летучие рыбы|Ikan terbang|飞鱼','Kelp forest|Лес водорослей|Hutan kelp|海藻森林','Stingray glide|Полёт скатов|Luncuran pari|鳐鱼滑翔','Storm at sea|Шторм в море|Ribut di laut|海上风暴','Treasure reef|Риф сокровищ|Terumbu harta|宝藏珊瑚礁'],
'animals':[
 'Cat prowl|Кошачья прогулка|Kucing meronda|猫咪漫步','Dog chase|Собачьи догонялки|Anjing mengejar|小狗追逐','Rabbit hops|Прыжки кроликов|Arnab melompat|兔子跳跃','Fox trot|Лисья рысь|Musang berlari|狐狸小跑','Bird flock|Птичья стая|Kawanan burung|鸟群','Butterfly meadow|Луг бабочек|Padang rama-rama|蝴蝶草地','Frog jumps|Прыжки лягушек|Katak melompat|青蛙跳跃','Snake slither|Змеиные изгибы|Ular menjalar|蛇行','Elephant herd|Стадо слонов|Kawanan gajah|象群','Horse gallop|Галоп лошадей|Kuda berderap|骏马奔驰','Owl night flight|Ночной полёт сов|Penerbangan burung hantu|猫头鹰夜飞','Bee swarm|Пчелиный рой|Kawanan lebah|蜂群','Snail race|Гонки улиток|Lumba siput|蜗牛赛跑','Bat cave|Пещера летучих мышей|Gua kelawar|蝙蝠洞','Penguin march|Марш пингвинов|Perarakan penguin|企鹅行军','Duck pond|Утиный пруд|Kolam itik|鸭子池塘','Spider crawl|Паучьи шаги|Labah-labah merayap|蜘蛛爬行','Panda tumble|Кувырки панд|Panda berguling|熊猫翻滚','Turtle trail|Черепашья тропа|Jejak kura-kura|龟行小径','Firefly evening|Вечер светлячков|Senja kelip-kelip|萤火之夜'],
'arcade':[
 'Alien formation|Строй пришельцев|Formasi makhluk asing|外星方阵','Starfighter run|Рейд истребителей|Serangan pejuang bintang|星际战机','Ghost corridor|Коридор призраков|Koridor hantu|幽灵走廊','Gem rush|Погоня за кристаллами|Larian permata|宝石冲刺','Cherry bonus|Вишнёвый бонус|Bonus ceri|樱桃奖励','Key quest|Поиск ключа|Pencarian kunci|寻钥之旅','Sword clash|Скрещённые мечи|Pertembungan pedang|刀剑交锋','Treasure chest|Сундук сокровищ|Peti harta|宝箱','Pixel fireball|Огненный шар|Bola api piksel|像素火球','Cloud runner|Бег по облакам|Pelari awan|云端跑酷','Bouncing ball|Прыгающий мяч|Bola melantun|弹跳球','Brick breaker|Разрушитель кирпичей|Pemecah bata|打砖块','Falling blocks|Падающие блоки|Blok jatuh|方块下落','Racing road|Гоночная трасса|Jalan lumba|赛车道','Pixel maze|Пиксельный лабиринт|Maze piksel|像素迷宫','Coin cascade|Каскад монет|Lata syiling|金币瀑布','Dungeon torches|Факелы подземелья|Obor penjara bawah tanah|地牢火把','Portal jump|Прыжок в портал|Lompatan portal|传送门跳跃','Boss shield|Щит босса|Perisai bos|首领护盾','Victory fireworks|Победный фейерверк|Bunga api kemenangan|胜利烟花'],
'abstract':[
 'Rainbow sine|Радужная синусоида|Sinus pelangi|彩虹正弦','Double helix|Двойная спираль|Heliks berganda|双螺旋','Diamond conveyor|Алмазный конвейер|Penghantar berlian|菱形传送带','Plasma flow|Плазменный поток|Aliran plasma|等离子流','Checker waves|Шахматные волны|Gelombang dam|棋盘波浪','Neon rain|Неоновый дождь|Hujan neon|霓虹雨','Expanding ripples|Расходящиеся круги|Riak mengembang|扩散涟漪','Zigzag ribbons|Зигзаги лент|Reben zigzag|锯齿彩带','Equalizer bounce|Прыжки эквалайзера|Lantunan penyama|均衡器跳动','Rotating spokes|Вращающиеся лучи|Jejari berputar|旋转光芒','Interlaced weave|Движущееся плетение|Anyaman bersilang|交织纹理','Color shutters|Цветные шторки|Pengatup warna|彩色百叶窗','Lava stream|Поток лавы|Aliran lava|熔岩流','Prism sweep|Проход призмы|Sapuan prisma|棱镜扫光','Pulse rings|Пульсирующие кольца|Gelang denyut|脉冲环','Kaleidoscope|Калейдоскоп|Kaleidoskop|万花筒','Ribbon braid|Коса из лент|Jalinan reben|彩带编织','Pixel whirlpool|Пиксельный водоворот|Pusaran piksel|像素漩涡','Spark cascade|Каскад искр|Lata percikan|火花瀑布','Chromatic tide|Цветной прилив|Pasang kromatik|色彩潮汐']}

def sprite(im,kind,x,y=0,color=WHITE,flip=False,pose=0):
 rows=SPRITES[kind]
 for yy,row in enumerate(rows):
  if flip:row=row[::-1]
  for xx,c in enumerate(row):
   # Alternate the extremities without destroying the recognizable body.
   dx=(pose if yy==4 else 0)
   px,py=int(x+xx+dx),int(y+yy)
   if c=='W' and 0<=px<W and 0<=py<H:im.putpixel((px,py),color)

def parade(im,kind,k,t,color=WHITE,spacing=15,speed=1,bob=False):
 period=spacing; shift=t*period/N*speed
 for x in range(-period,W+period,period):
  y=round(math.sin(2*math.pi*t/N+x)*1) if bob else 0
  sprite(im,kind,x+shift%period,y,color,pose=(t//6)%2 if k%2 else 0)

def particles(im,t,color=WHITE,seed=0,count=20):
 for j in range(count):
  x=(j*17+seed*3+t*(1+j%3))%W;y=(j*3+t//3+seed)%H
  im.putpixel((x,y),color)

def render(cat,k,t):
 im=Image.new('RGB',(W,H),BLACK);d=ImageDraw.Draw(im);p=2*math.pi*t/N
 if cat=='abstract':
  for y in range(H):
   for x in range(W):
    a=x/5; b=y-2
    forms=[math.sin(a-p*2)-b/2, math.sin(a-p*2)*math.cos(b+p), (abs((x-t)%10-5)+abs(b))%5-2,
     math.sin(a+p)+math.cos(b-p*2), ((x+t)//3+(y+t//6))%2*2-1, ((x*7+y*13+t)%17)/8-1,
     math.sin(math.hypot((x-25)/3,b)-p*3), abs((x+t)%12-6)/3-abs(b), math.sin(a*2+p*3)-y/4,
     math.sin(math.atan2(b,(x-25)/5)*5-p*2), math.sin(a+p*2)*math.sin(y-p*2), (x+t+y*3)%10/5-1,
     math.sin(a+p)*math.cos(a/3-b+p), (x+t*2+y*2)%16/8-1, math.cos(abs(x-25)/4+abs(b)-p*3),
     math.sin(abs(x-25)/3+p)*math.cos(abs(b)+p), math.cos(a-p)*math.sin(b+p*2),
     math.sin(math.atan2(b,(x-25)/4)*3+math.hypot(x/6,b)-p*2), (x*11+y*7+t*3)%23/11-1,
     math.sin(a/2+p*2)+math.sin(b+p)]
    v=forms[k]; hue=((x/(20+k)+t/N+y/9+k/20)%1)
    color=tuple(round(c*255) for c in colorsys.hsv_to_rgb(hue,.85,1 if v>.2 else .12))
    # Quantize to a fixed 6x6x6 RGB cube: GIF and JSON remain identical.
    im.putpixel((x,y),tuple(round(c/51)*51 for c in color))
 elif cat=='bts':
  if k in (0,10,16,18):
   for j,x in enumerate(range(0,W,7)):
    y=round(math.sin(p*2+j*.8));sprite(im,'heart' if k==16 else 'person' if k==18 else 'stick',x,y,PINK if (j+t//4)%3==0 else PURPLE)
   if k==10:d.line((t*W//N,0,t*W//N,4),fill=WHITE)
  elif k in (1,5,17):
   for j in range(7):
    x=j*7+1; y=-int((t//4+j)%3==0);sprite(im,'person',x,y,WHITE if j==t//7 else PURPLE,pose=(t//4+j)%2)
    if k==5:d.point((x+(t//3+j)%5,0),fill=PINK)
    if k==17:d.line((x,4,x+4,4),fill=[GOLD,PINK,CYAN][(j+t//8)%3])
  elif k in (2,3,7,13,15):
   for x in range(W):
    height=1+int((math.sin(x*(.2+k*.03)+p*2)+1)*1.5)
    d.line((x,5-height,x,4),fill=PURPLE if x%3 else PINK)
    if k==3 and (x+t)%12<2:d.line((x,0,x+2,4),fill=WHITE)
    if k==7 and (x-t)%16<3:d.line((x,0,x-3,4),fill=CYAN)
    if k==15:d.point((x,round(2+2*math.sin(x*.3-p*2))),fill=GOLD)
  elif k==8:
   for base in (1,19,37):
    sprite(im,'tower',base,0,PURPLE);sprite(im,'tower',base+6,0,PINK);d.line((base+3,2,base+8,2),fill=WHITE)
   particles(im,t,GOLD,8,10)
  elif k==9:
   for x in range(W):
    off=round(2*math.sin(x*.22-p*2))
    for y in range(H):im.putpixel((x,y),RED if (y+off)%2==0 else WHITE)
   d.rectangle((0,0,15,2),fill=(20,35,90));d.arc((2,-1,6,3),45,315,fill=GOLD);d.point((10,1),fill=GOLD)
  elif k in (6,11,12):parade(im,{6:'heart',11:'star',12:'butterfly'}[k],k,t,PINK,12,2,True)
  else:
   particles(im,t,PURPLE,k,45);particles(im,t,GOLD,k+9,20)
   for j in range(4):
    r=(t+j*7)%16/3;cx=j*13+6
    d.ellipse((cx-r,2-r,cx+r,2+r),outline=PINK if k==4 else WHITE)
 elif cat=='china':
  motifs=['panda','panda','tower','tower','boat','lantern','dragon','chili','tea','train','mask','fan','bamboo','bridge','dumpling','fish','fan','tower','boat','panda']
  kind=motifs[k];color=[WHITE,WHITE,CYAN,PINK,GOLD,RED,RED,RED,GOLD,WHITE,RED,RED,GREEN,CYAN,WHITE,GOLD,CYAN,PURPLE,RED,WHITE][k]
  if k in (2,3,17):
   for j in range(9):
    h=2+j%4;x=j*6;d.rectangle((x,5-h,x+3,4),fill=(20,35,90));d.point((x+1,(j+t//3)%4+1),fill=color)
   for x in (4,21,38):sprite(im,'tower',x,0,color)
   d.line((0,4,t*W//N,4),fill=GOLD if k==3 else CYAN)
  elif k==13:
   for x in (0,20,40):sprite(im,'bridge',x,0,CYAN)
   for x in range(-8,60,8):d.point(((x+t)%W,3),fill=GOLD)
  elif k==1:
   parade(im,'bamboo',0,t,GREEN,10);sprite(im,'panda',20+round(10*math.sin(p)),0,WHITE)
  elif k==12:
   for x in range(-5,W,7):sprite(im,'bamboo',x+round(2*math.sin(p+x)),0,GREEN)
  else:
   parade(im,kind,k,t,color,18 if kind=='dragon' else 16,2 if k in (9,18) else 1,k in (5,11,16))
   if k in (7,8,14):
    for x in range(3,W,8):d.point(((x+t//3)%W,(4-t//4)%5),fill=WHITE)
   if k==10:
    for x in range(0,W,16):sprite(im,'mask',x+t*16//N,0,[RED,CYAN,GOLD][t//8%3])
   if k==19:sprite(im,'lantern',22+round(8*math.sin(p)),0,RED)
 elif cat=='animals':
  kinds=['cat','dog','rabbit','fox','bird','butterfly','frog','snake','elephant','horse','owl','bee','snail','bat','penguin','duck','spider','panda','turtle','bee']
  color=[GOLD,WHITE,WHITE,RED,CYAN,PINK,GREEN,GREEN,WHITE,GOLD,PURPLE,GOLD,GREEN,PURPLE,WHITE,GOLD,RED,WHITE,GREEN,GOLD][k]
  parade(im,kinds[k],k,t,color,13+k%4,1 if k!=12 else .5,k in (2,4,5,6,10,11,13,19))
  # Ground, water or stars provide directional context without lettering.
  for x in range(W):
   if (x+t//2)%(5+k%3)==0:d.point((x,4 if k not in (4,10,13,19) else 0),fill=(20,35,90))
  if k==19:particles(im,t,GOLD,k,25)
 elif cat=='ocean':
  kinds=['fish','whale','jelly','crab','turtle','shark','octopus','seahorse','shell','coral','boat','jelly','boat','whale','fish','fish','coral','bird','boat','chest']
  for x in range(W):
   d.point((x,round(2+2*math.sin(x*.3-p*2))),fill=(20,35,90))
  if k==10:
   for x in range(W):d.line((x,round(2+2*math.sin(x*.4-p*2)),x,4),fill=CYAN if x%5 else WHITE)
  elif k==11:
   for j in range(12):
    x=(j*13+round(2*math.sin(p+j)))%W;y=(j-t//3)%7-1;d.ellipse((x,y,x+2,y+2),outline=CYAN)
  elif k==16:
   for x in range(0,W,5):d.line((x,4,x+round(3*math.sin(p+x)),0),fill=GREEN)
  else:
   parade(im,kinds[k],k,t,[CYAN,WHITE,PINK,RED,GREEN,GOLD,PURPLE][k%7],14+k%5,1,k in (2,6,7,15,17,18))
   if k in (9,14,19):particles(im,t,GOLD,k,10)
   if k==18:d.line(((t*3)%W,0,(t*3+4)%W,4),fill=WHITE)
 elif cat=='space':
  particles(im,t,(20,35,90),k,20)
  if k in (3,6,10,12,16,17,19):
   for j in range(7):
    x=(j*9+t*(1+k%3))%60-5;y=j%5
    if k in (3,6,12):d.line((x,y,x+4,y),fill=GOLD if k==6 else WHITE)
    elif k==16:
     d.line((x,0,x+round(3*math.sin(p)),4),fill=[GREEN,CYAN,PURPLE][j%3])
    else:
     r=(t+j*5)%24/3;cx=25 if k==19 else j*8
     d.ellipse((cx-r*2,2-r,cx+r*2,2+r),outline=PURPLE if k==19 else CYAN)
  elif k==14:
   for x in range(1,W,10):
    d.ellipse((x,0,x+4,4),fill=WHITE);off=round(4*math.sin(p));d.ellipse((x+off,0,x+off+4,4),fill=BLACK)
  elif k==7:
   for cx in (10,26,42):
    sprite(im,'star',cx+round(4*math.sin(p)),round(math.cos(p))-1,GOLD)
    sprite(im,'star',cx-round(4*math.sin(p)),round(-math.cos(p)),CYAN)
  elif k==9:
   for x in range(W):d.line((x,4,x,round(2+2*math.sin(x*.4+p*2))),fill=RED if x%3 else GOLD)
  elif k==11:
   for x in range(W):d.point((x,round(2+2*math.sin(x*.23+p*2))),fill=PURPLE);d.point((x,round(2-2*math.sin(x*.23+p*2))),fill=CYAN)
  else:
   kind={0:'rocket',1:'planet',2:'ufo',4:'satellite',5:'astronaut',8:'train',13:'alien',15:'satellite',18:'ship'}[k]
   parade(im,kind,k,t,[WHITE,GOLD,CYAN,PURPLE][k%4],17,1,k in (0,2,5,13))
   if k==15:sprite(im,'rocket',25-round(8*math.sin(p)),0,WHITE,True)
 elif cat=='arcade':
  kinds=['alien','ship','ghost','gem','cherry','key','sword','chest','flame','cloud']
  if k<10:parade(im,kinds[k],k,t,[GREEN,CYAN,PINK,GOLD,RED][k%5],12+k%4,1,k in (0,1,2,3,8,9))
  elif k==10:
   x=round(24+22*math.sin(p));y=round(2+2*math.sin(p*3));d.rectangle((0,0,1,4),fill=CYAN);d.rectangle((49,0,50,4),fill=PINK);d.point((x,y),fill=WHITE)
   for trail in range(1,13):
    q=2*math.pi*(t-trail)/N;tx=round(24+22*math.sin(q));ty=round(2+2*math.sin(q*3))
    d.line((tx,max(0,ty-1),tx,min(4,ty+1)),fill=CYAN if trail<5 else (20,35,90))
   d.rectangle((x-1,max(0,y-1),x+1,min(4,y+1)),fill=WHITE)
  elif k==11:
   for x in range(0,W,4):
    if (x//4+t//4)%5:d.rectangle((x,0,x+2,1),fill=[RED,GOLD,GREEN][x%3])
   d.line((t*W//N,4,min(50,t*W//N+6),4),fill=WHITE);d.point(((t*2)%W,2+t%2),fill=CYAN)
  elif k==12:
   for j in range(9):
    x=j*6+(t//8)%2;y=(t//3+j)%8-3;d.rectangle((x,y,x+2,y+1),fill=[CYAN,PINK,GOLD][j%3]);d.point((x+3,y+1),fill=WHITE)
  elif k==13:
   d.line((0,0,50,0),fill=WHITE);d.line((0,4,50,4),fill=WHITE)
   for x in range(0,W,7):d.line(((x+t)%W,2,min(50,(x+t)%W+2),2),fill=GOLD)
   d.rectangle((20,1,25,3),fill=RED);d.point((21,2),fill=CYAN)
  elif k==14:
   for x in range(W):
    if x%7<4:d.point((x,0),fill=CYAN);d.point((x,4),fill=CYAN)
   for j in range(10):d.point((j*5,2),fill=GOLD)
   sprite(im,'ghost',t*W//N-4,0,PINK)
  elif k==15:
   for j in range(12):
    x=j*5;y=(t//3+j)%8-2;d.ellipse((x,y,x+2,y+2),fill=GOLD)
    d.point((x+1,y+1),fill=WHITE if (t+j)%3==0 else (255,110,30))
  elif k==16:
   for x in range(0,W,12):sprite(im,'flame',x,-int(t//3%2),GOLD if t//4%2 else RED)
   particles(im,t,RED,16,15)
  elif k==17:
   for x in (6,38):d.ellipse((x,0,x+6,4),outline=CYAN if x==6 else PURPLE)
   sprite(im,'person',6+t*32//N,-int(t//6%2),WHITE)
  elif k==18:
   sprite(im,'alien',22,0,RED)
   for x in range(W):
    if (x+t)%6<3:d.point((x,round(2+2*math.sin(x*.15+p))),fill=CYAN)
  else:
   for j in range(5):
    r=(t+j*5)%16/3;cx=j*11+3;d.ellipse((cx-r,2-r,cx+r,2+r),outline=[RED,GOLD,CYAN,PINK,GREEN][j])
 return im

def pack(name,entries):
 with zipfile.ZipFile(OUT/name,'w',zipfile.ZIP_DEFLATED) as z:
  for e in entries:
   for field in ('gif','project','poster'):z.write(OUT/e[field],e[field])
  z.writestr('index.json',json.dumps(entries,ensure_ascii=False,indent=2))
  z.writestr('README.txt','ATMOS Pixel Studio presets: 51 x 5 RGB. Open JSON for exact frames or import GIF. Not AETHER preset files or firmware. Keyboard upload is a separate explicit action. New 140 scenes are original, text-free pixel illustrations. BTS/ARIRANG pack is unofficial fan art, not concert footage. Details are stylized for five rows.\n')

def main():
 entries=[];metrics=[];hashes=set();font=preview_font(16)
 for cat,labels in NAMES.items():
  assert len(labels)==20
  group=[];previews=[]
  for k,label in enumerate(labels):
   names=dict(zip(('en','ru','ms','zh'),label.split('|')));slug=f'{cat}-{k+1:02}'
   frames=[render(cat,k,t) for t in range(N)]
   # Enforce an exact global palette shared by every frame.
   colors=sorted(set(c for f in frames for c in f.get_flattened_data()));assert len(colors)<=256,(slug,len(colors))
   palette=Image.new('P',(1,1));flat=[c for color in colors for c in color];palette.putpalette(flat+[0]*(768-len(flat)))
   quant=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
   quant[0].save(OUT/f'{slug}.gif',save_all=True,append_images=quant[1:],duration=DELAY,loop=0,disposal=1,optimize=False)
   frames[0].save(OUT/f'{slug}.png')
   project=dict(format='atmos-pixel-studio/1',name=names['en'],width=W,height=H,delay=DELAY,frames=[list(f.tobytes()) for f in frames])
   (OUT/f'{slug}.json').write_text(json.dumps(project,separators=(',',':')),encoding='utf-8')
   with Image.open(OUT/f'{slug}.gif') as gif:
    assert gif.info['loop']==0
    expanded=[f.convert('RGB').tobytes() for f in ImageSequence.Iterator(gif) for _ in range(f.info['duration']//DELAY)]
   assert expanded==[f.tobytes() for f in frames],slug
   unique=len(set(expanded));assert unique>=12,(slug,unique)
   digest=hashlib.sha256(b''.join(expanded)).hexdigest();assert digest not in hashes,slug;hashes.add(digest)
   change=sum(sum(a!=b for a,b in zip(frames[t].get_flattened_data(),frames[(t+6)%N].get_flattened_data())) for t in range(N))/N
   assert change>=15,(slug,change)
   metrics.append(dict(id=slug,uniqueFrames=unique,meanChangedPixels480ms=round(change,1),sha256=digest))
   e=dict(id=slug,name=names['en'],names=names,category=cat,description='Original text-free animated pixel scene.',frames=N,delay=DELAY,gif=f'{slug}.gif',project=f'{slug}.json',poster=f'{slug}.png')
   group.append(e);entries.append(e);previews.append(frames)
  pack(f'{cat}-20-presets.zip',group)
  for page in range(2):
   sheets=[]
   for t in range(0,N,2):
    sheet=Image.new('RGB',(1120,510),(12,19,30));sd=ImageDraw.Draw(sheet)
    sd.text((22,8),f'{cat.upper()} / {page+1} OF 2 / 51 x 5 / ORIGINAL PIXEL ART',font=font,fill=GOLD)
    for j in range(10):
     i=page*10+j;x=22+(j%2)*550;y=48+(j//2)*90
     sd.text((x,y),f'{i+1:02}  {group[i]["name"]}',font=font,fill=WHITE)
     sheet.paste(previews[i][t].resize((510,50),Image.Resampling.NEAREST),(x,y+25))
    sheets.append(sheet)
   sheets[0].save(OUT/f'{cat}-preview-{page+1}.png')
   sheets[0].save(OUT/f'{cat}-preview-{page+1}.gif',save_all=True,append_images=sheets[1:],duration=DELAY*2,loop=0,optimize=True)
 old=json.loads((OUT/'index.json').read_text(encoding='utf-8'))
 combined=[e for e in old if e['id'] not in {x['id'] for x in entries} and e['category'] not in ('bts-logo','bt21','suga','suga-names')]+entries
 legacy=json.loads((ROOT/'scripts/legacy-names.json').read_text(encoding='utf-8'))
 for e in combined:
  if e['id'] in legacy:
   en,ms,zh=legacy[e['id']];e['names']=dict(en=en,ru=e['name'],ms=ms,zh=zh)
 assert len(combined)==200
 (OUT/'index.json').write_text(json.dumps(combined,ensure_ascii=False,indent=2),encoding='utf-8')
 pack('new-140-presets.zip',entries);pack('atmos-200-presets.zip',combined)
 (ROOT/'test-results').mkdir(exist_ok=True)
 (ROOT/'test-results/expansion140-validation.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
 print(f'Generated and decoded {len(entries)} new animations; {len(combined)} total.')
 print(f'Motion range: {min(m["meanChangedPixels480ms"] for m in metrics)}–{max(m["meanChangedPixels480ms"] for m in metrics)} / 255 pixels changed over 480 ms.')

if __name__=='__main__':main()
