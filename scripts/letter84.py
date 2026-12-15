"""Hand-drawn stroke alphabet for RA-85663. Coordinates in panel design units.
No installed fonts required. Outputs are paths grouped by physical control."""
from pathlib import Path
import math,sys,html
import numpy as np, cv2
from functools import lru_cache
from svgpathtools import parse_path
out=Path('outputs')
# Supersampled round-cap strokes in isotropic design space, then scale to UV.
S=10
ink=np.zeros((1152*S,840*S),np.uint8)
@lru_cache(None)
def lines(d):
 paths=[]
 for p in parse_path(d).continuous_subpaths():
  pts=[p[0].start]
  for seg in p:
   n=1 if seg.__class__.__name__=='Line' else max(12,int(seg.length()*.95))
   pts.extend(seg.point(j/n) for j in range(1,n+1))
  paths.append(np.array([(z.real,z.imag) for z in pts]))
 return paths
def rot(a):
 return np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
def paint(pts,w):
 cv2.polylines(ink,[np.rint(S*pts).astype('i')],False,255,max(1,round(w*S)-1),cv2.LINE_AA)

trial='trial' in sys.argv
glyphs={
'А':'M0 10L3 0H4L7 10M1 7H6',
'Б':'M6.5 0H0V10H4C8 10 8 4.7 4 4.7H0',
'В':'M0 0H3.7C7.2 0 7.2 4.8 3.7 4.8H0M3.7 4.8C7.6 4.8 7.6 10 3.7 10H0V0',
'Г':'M0 10V0H6',
'Д':'M0 10L1.7 7.5L2.5 0H6.5V10M-.4 11.6V10H8V11.6',
'Е':'M6 0H0V10H6M0 4.8H5',
'Ж':'M0 0L3 4.8L0 10M9 0L6 4.8L9 10M4.5 0V10M3 4.8H6',
'З':'M.3 1Q1.5 0 3 0C7.4 0 7.3 4.7 3.4 4.7H2.1M3.4 4.7C7.7 4.7 7.6 10 3 10Q1 10 0 8.8',
'И':'M0 0V10L6.6 0V10',
'Й':'M0 0V10L6.6 0V10M1.3 -2.7Q3.3 -1.2 5.3 -2.7',
'К':'M0 0V10M6.4 0L2.6 4.7L6.5 10M0 4.7H2.6',
'Л':'M0 10Q1.2 10 1.5 7.6L2.2 0H6.7V10',
'М':'M0 10V0L4 7L8 0V10',
'Н':'M0 0V10M6.5 0V10M0 4.8H6.5',
'О':'M0 3.3C0 -1.2 6.7 -1.2 6.7 3.3V6.7C6.7 11.2 0 11.2 0 6.7Z',
'П':'M0 10V0H6.5V10',
'Р':'M0 10V0H3.5C7.4 0 7.4 5.7 3.5 5.7H0',
'С':'M6.3 1.6C5 -1 0 -.5 0 3.2V6.8C0 10.5 5 11 6.3 8.3',
'Т':'M0 0H7M3.5 0V10',
'У':'M0 0L3.5 6.4M6.8 0L2.7 8.5Q2.1 10 0.6 10',
'Ф':'M4 -0.5V10.5M4 1.2C-1.6 1.2 -1.6 8.8 4 8.8C9.6 8.8 9.6 1.2 4 1.2Z',
'Х':'M0 0L6.5 10M6.5 0L0 10',
'Ч':'M0 0V3.3Q0 6.2 3.4 5.7L6.3 5.2M6.3 0V10',
'Ш':'M0 0V10H9V0M4.5 0V10',
'Ь':'M0 0V10H3.1C7.2 10 7.2 4.6 3.1 4.6H0',
'Ы':'M0 0V10H3.1C7 10 7 4.6 3.1 4.6H0M8.6 0V10',
'Э':'M0 1.2C2 -1 6.5 -.2 6.5 3.7V6.3C6.5 10.2 2 11 0 8.7M2.4 4.9H6.4',
'Ю':'M0 0V10M0 5H3M3 3.2C3 -1.1 9.4 -1.1 9.4 3.2V6.8C9.4 11.1 3 11.1 3 6.8Z',
'Я':'M6.4 10V0H3.2C-.9 0 -.9 5.6 3.2 5.6H6.4M3.2 5.6L0 10',
'1':'M.4 2.4L3.2 0V10',
'2':'M0 2.3C.6 -1.3 6.4 -.7 6.2 2.5C6 5.3 1 7 0 10H6.5',
'3':'M.4 0H6L2.4 4.1C8 3.6 7 10 3.3 10Q1 10 0 8.3',
'4':'M5 10V0L0 7H6.7',
'5':'M6 0H.7L.3 4.4C7.9 1.9 7.9 10 3.2 10Q1 10 .2 8.6',
'6':'M5.7 .6C2.5 -1 0 1.5 0 6.4C0 11.6 6.3 10.8 6.3 6.9C6.3 3.5 2 2.8 0 6',
'7':'M0 0H6.5L1.6 10',
'V':'M0 0L3.4 10L6.8 0','I':'M0 0V10','N':'M0 10V0L6.5 10V0',
'№':'M0 10V0L6.5 10V0M9 2C9 0 12 0 12 2C12 4 9 4 9 2M9 5H12',
'.':'M0 9.7V10','-':'M0 5H5.5','–':'M0 5H9','/':'M0 10L6.4 0',
'~':'M0 5Q2.2 2.6 4.6 5T9.2 5','=':'M0 3.2H7M0 6.8H7',' ':''
}
glyphs['0']=glyphs['О']
widths={'М':8,'Л':6.7,'Т':7,'А':7,'Е':6,'Ф':8,'Ш':9,'Ж':9,'Ы':8.6,'Ю':9.4,'1':4,'I':.6,'№':12,'.':.7,'–':9,'~':9.2,' ':4.3}
late='v088' in sys.argv
prefix=('FE_panel_v088' if late else 'FE_panel_v087' if 'v087' in sys.argv else 'FE_panel_v086' if 'v086' in sys.argv else 'FE_panel_v085' if 'v085' in sys.argv else 'FE_panel_v084')+('_trial' if trial else '')
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="840" height="1152" viewBox="0 0 840 1152">','<title>Ту-154М · Электрооборудование · RA-85663 / RC-39</title>','<g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">']
def group(name):
 svg.append(f'<g id="{name}">')
def end():svg.append('</g>')
def path(d,w=2.6):
 for pp in lines(d):paint(pp,w)
 svg.append(f'<path d="{d}" stroke-width="{w}"/>')
def dot(x,y,r=2.5):
 cv2.circle(ink,(round(x*S),round(y*S)),round(r*S),255,-1,cv2.LINE_AA)
 svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="white" stroke="none"/>')
def label(x,y,t,h=10,w=None,track=4.2,sw=1.95,angle=0,arc=None):
 # stroke centre height, advance in design units. Even strokes and independent spacing.
 widths0=[widths.get(c,6.5) for c in t]
 natural=sum(widths0)+track*(len(t)-1)
 sy=h/10
 sx=sy*.95
 if w and len(t)>1:
  if w>natural*sx:track+=(w/sx-natural)/(len(t)-1)
  elif w<natural*sx:
   track=max(3.35,track+(w/sx-natural)/(len(t)-1))
   sx=w/(sum(widths0)+track*(len(t)-1))
 span=(sum(widths0)+track*(len(t)-1))*sx
 cur=-span/2
 svg.append(f'<g aria-label="{html.escape(t)}" transform="translate({x} {y}) rotate({angle})" stroke-width="{sw:.2f}"><title>{t}</title>')
 for c,cw in zip(t,widths0):
  a=(cur+cw*sx/2)/arc if arc else 0
  dx=arc*math.sin(a) if arc else cur+cw*sx/2
  dy=arc*(1-math.cos(a)) if arc else 0
  if c!=' ':
   for pp in lines(glyphs[c]):
    p=((pp-[cw/2,5])*[sx,sy])@rot(a)
    paint((p+[dx,dy])@rot(math.radians(angle))+[x,y],sw*sy)
   svg.append(f'<path transform="translate({dx:.3f} {dy:.3f}) rotate({math.degrees(a):.3f}) scale({sx:.5f} {sy:.5f}) translate({-cw/2} -5)" d="{glyphs[c]}"/>')
  cur+=sx*(cw+track)
 end()
L=label
group('generators')
L(541,395,'ЛАМПА ГОРИТ – ГЕНЕРАТОР НЕ РАБОТАЕТ',10.2,388)
L(539,475,'ВКЛЮЧЕНО',9,161)
for x,t in [(384,'1'),(539,'2'),(698,'3')]:L(x,490,t,9.5)
for x in [447,605]:L(x,496,'ВЫКЛ.',8.6,43)
svg.append('<g aria-label="ПРОВЕРКА">')
for x,c in zip([479,493,507,521,555,569,583,597],'ПРОВЕРКА'):L(x,541,c,8.7)
end()
path('M269 565H832',3.3)
L(359,583,'СЕТИ = 27 V',13.5,145,sw=1.85)
end()

group('ac-network')
L(398,33,'СЕТИ ~ 115/200 V',15.3,209,sw=1.94)
for x,t in [(534,'РАП'),(615,'ВСУ')]:L(x,100,t,9.3,31)
L(575,175,'ВЫКЛЮЧЕНО',9.5,102)
L(725,58,'ПОДКЛ. ШИН НПК',9.4,143)
path('M724 70V107',2.2)
for x,t,u in [(685,'ЛЕВАЯ','НА СЕТЬ III'),(764,'ПРАВАЯ','НА СЕТЬ I')]:
 L(x,78,t,8.5,53)
 L(x,97,u,8,63)
end()
group('voltage-selector')
L(194,216,'НАПРЯЖЕНИЕ',11.1,130)
L(108,250,'РАП',9.6,29)
L(71,265,'ВСУ',8.9,27)
L(146,245,'ЛЕВ.',9.1,32)
L(192,249,'АВТ.Ш',9,42)
L(188,266,'ПРАВ.',9.1,40)
for x,y in [(111,264),(82,279),(146,261),(176,278)]:dot(x,y,2.4)
path('M89 244Q80 240 69 249M53 264Q50 267 47 272 M56 374Q75 395 88 381M134 234Q154 229 166 237M201 233Q220 235 220 252')
L(34,326,'ГЕНЕРАТОРЫ',9.5,101,angle=-90,arc=98)
for x,y,m,n,t in [(76,366,84,363,'1'),(56,337,67,337,'2'),(56,302,67,307,'3')]:
 L(x,y,t,9.8);dot(m,n)
L(226,325,'СЕТИ',10,44,angle=90,arc=98)
path('M205 280Q215 271 224 296 M224 354Q212 388 193 379')
for x,y,t in [(201,292,'I'),(207,327,'II'),(196,363,'III')]:
 L(x,y,t,9);dot(x-12,y,2.2)
end()
group('ac-current')
for x in [320,702]:
 L(x,218,'ФАЗЫ',10,47)
 for z,y,t in [(-37,261,'А'),(0,248,'В'),(37,261,'С')]:
  L(x+z,y-4,t,10);dot(x+z,y+9)
L(608,210,'ТОК',11.6,42)
L(514,219,'ГЕНЕРАТОРЫ',9.2,116,arc=124)
for x,y,xx,yy,t in [(420,281,454,288,'РАП'),(482,250,486,264,'1'),(521,244,521,261,'2'),(558,260,556,274,'3'),(588,297,577,313,'ВСУ')]:
 L(x,y,t,10);dot(xx,yy)
end()
group('network-36')
path('M9 391H200V582H269V565',3.3)
L(127,401,'СЕТЬ ~36 V',10.7,99)
L(251 if late else 258,375,'АВАРИЙН.',8.8,61 if late else 69)
L(258,389,'ПРЕОБРАЗ. ~115 В',8.2,103)
L(289,467,'ВЫКЛ.',8.6,40)
L(128,565,'СЕТИ',11.6,59)
L(52,608,'ПРАВАЯ',9.2,61,angle=-46,arc=99)
L(186,594,'ПТС-250',9.2,71,angle=33,arc=104)
L(57,742,'ЛЕВАЯ',9.5,60,angle=-135,arc=100)
path('M81 589Q118 572 118 591 M33 641Q21 654 34 658 M136 592Q136 581 145 582 M213 623Q226 671 206 671 M34 666Q19 673 32 704 M82 762Q116 781 115 763')
for x,y,t,dx,dy in [(109,601,'АС',0,12),(69,621,'ВС',0,12),(53,651,'АВ',7,11),(55,682,'АС',9,9),(73,720,'ВС',8,-9),(99,736,'АВ',12,9),(151,605,'АВ',-5,8),(182,621,'ВС',0,12),(201,649,'АС',-6,10)]:
 L(x,y,t,9.4,18);dot(x+dx,y+dy)
L(111,781,'ПТС-250',9.3,64)
L(87,797,'№ 2',8.4,23)
L(81,848,'№ 1',8.8,24)
end()
group('dc-meters')
L(481,584,'ЛЕВАЯ',10.2,58);L(630,584,'ПРАВАЯ',10.2,70)
path('M238 582V730H168V876H310V1141 M550 895V1141',3.1)
L(735,667,'СЕТИ',9.3,41);L(735,683,'СОЕДИНЕНЫ',9.2,87)
L(731,749,'РУЧНОЕ',9.1,60);L(799,850,'ВЫКЛ.',8.7,42)
# Actual RC-39 positions. Dot centres retained around each rotary switch.
for x,y,t,m,n,w in [(244,761,'ЛЕВ.СЕТЬ',277,772,68),(308,745,'ПРАВ.СЕТЬ',310,765,78),(244,780,'АКК',257,793,28),(235,828,'АКК',255,828,28),(355,758,'АКК',342,773,28),(382,787,'АКК',363,792,28)]:
 L(x,y,t,8.8,w);dot(m,n)
for x,y,t in [(243,793,'3'),(238,842,'1'),(356,772,'2'),(383,801,'4')]:L(x,y,t,9.1)
for x,t,u in [(444,'1','3'),(580,'2','4')]:
 for dx,y,a,w,dd in [(-42,759,'АКК '+t,39,-33),(0,748,'АКК '+u,39,0),(44,759,'ВУ №'+t,44,31)]:
  L(x+dx,y,a,8.9,w);dot(x+dd,y+12)
 L(x+65,789,'ВУ',8.7,17);L(x+66,802,'РЕЗ.',8.7,31);dot(x+51,792)
end()
group('dc-lower')
for x,t,b in [(61,'ЛЕВ. СЕТЬ','НА ТР. №2'),(131,'ПРАВ. СЕТЬ','НА ТР. №1')]:
 L(x,891,t,7.6,56);L(x,904,b,7.6,55)
path('M96 889V915M229 900V929',1.8)
L(229,891,'ПТС-250',8.6,60)
for x,t,b,w in [(194,'№ 1','НЕ РАБОТ.',60),(265,'№ 2','НА СЕТЬ',56)]:
 L(x,906,t,8.1,26);L(x,920,b,8.2,w)
L(98,996,'ПОДКЛЮЧЕНИЕ',8.6,101)
L(98,1010,'СЕТЕЙ НА ТР-РЫ',8.4,114)
L(98,1024,'РУЧНОЕ',8.2,54)
L(95,1115,'АВТОМАТ',9.2,67)
if late:
 L(192,994,'ПТС-250',8.2,57)
 L(261,996,'РУЧНОЕ',8.1,51)
else:
 L(218,994,'ПТС-250',8.5,62)
 L(261,1007,'РУЧНОЕ',8.1,51)
L(202,1136,'ВЫКЛ.',7.3,36);L(271,1136,'АВТОМАТ',7.1,56)
for shift,t,side in [(0,'1','ЛЕВАЯ СЕТЬ'),(245,'2','ПРАВАЯ СЕТЬ')]:
 cx=402 if not shift else 619
 L(cx,887,side,9.3,103)
 path(f'M{cx-59} 896H{cx+59}',2.2)
 L(346+shift,916,'ВУ №'+t,9,47)
 L(387+shift,953,'ВЫКЛ.',7.9,35)
 L(368+shift,993,'ВУ',8.6,16);L(354+shift,1007,'РЕЗЕРВ.',8.6,57)
 L(517+shift+(12 if shift else 0),911,'ОТ',8.1,17);L(518+shift+(12 if shift else 0),925,'АККУМ.',8.2,44)
for x,number in [(467,'13'),(713,'24')]:
 L(x,1001,'ОТКЛЮЧИ',8,62)
 L(x,1015,'АККУМУЛЯТОРЫ',8.7,109)
 for j,dx in enumerate([-41,41]):L(x+dx,1031,'№ '+number[j],8.9,26)
 L(x,1125,'ВЫКЛЮЧЕНО',9,98)
end()


end()
svg.append('</svg>')
source='\n'.join(svg)
(out/(prefix+'.svg')).write_text(source,encoding='utf-8')
if late:
 # Separate editable cover legends. Raster layout reuses empty gauge cutouts.
 svg=[svg[0],'<title>Ту-154М · Крышки · RC-39</title>',svg[2]]
 for i,x,y in [(1700,129,471),(1716,329,655),(1718,477,655),(1734,633,655)]:
  group('cover-'+str(i))
  path(f'M{x-15} {y-29}V{y+34}H{x+15}V{y-29}',2.85)
  if i==1734:
   for dx,t in [(-8,'СОЕДИН'),(8,'СЕТЕЙ')]:
    for j,c in enumerate(t):L(x+dx,y+2+(j-(len(t)-1)/2)*8.4,c,5.55,sw=1.83)
  end()
 end()
 svg.append('</svg>')
 (out/(prefix+'_covers.svg')).write_text('\n'.join(svg),encoding='utf-8')
canvas=np.zeros((4096,4096),'uint8')
canvas[23:4073,23:3943]=cv2.resize(ink,(3920,4050),interpolation=cv2.INTER_AREA)
cv2.imwrite('work/'+prefix+'_mask.png',canvas)
print(prefix,source.count('aria-label'))

