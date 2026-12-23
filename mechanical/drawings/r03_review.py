"""A2 review deck using the STEP source previews."""
import pymupdf as pdf,csv
from pathlib import Path
out=Path('mechanical/drawings/R03')
doc=pdf.open()
ink=(.09,.12,.15);accent=(.70,.30,.02)
def txt(x,y,s,h=16,b=False,c=ink):
 p.insert_text((x,y),s,fontname='bold' if b else 'regular',fontfile='C:/Windows/Fonts/arial'+('bd' if b else '')+'.ttf',fontsize=h,color=c)
def page(title):
 global p
 p=doc.new_page(width=1684,height=1191)
 txt(38,59,'KODA   /   MINI',30,True)
 txt(325,59,title,28,True,accent)
 txt(1505,59,f'R03    /    {len(doc):02}',20,True)
 for y in [82,1129]:p.draw_line((38,y),(1646,y),color=ink)
 txt(38,1164,'N8R2     •     ЭСКИЗ ДЛЯ ВЫБОРА АРХИТЕКТУРЫ     /     НЕ ДЛЯ ИЗГОТОВЛЕНИЯ',16,True)
 txt(1260,1164,'22.12.2026    /    A2    /    без масштаба',16)
def img(f,x,y,w,h):
 p.insert_image(pdf.Rect(x,y,x+w,y+h),filename=str(out/(f+'.png')))
data=list(csv.reader(open('calculations/mechanical/R03_compare.csv',encoding='utf-8-sig'),delimiter=';'))[1:]
titles=['Открытая рама','Коробчатая голень','Закрытый силуэт']
risks=['Открытая электроника. Малая жёсткость U-профиля.','Нужны обмер вилки и новая укладка разъёмов O.','Нагрев, масса головы и податливость крышки.']
page('От референса к трём компоновкам')
img('reference',38,99,780,432)
img('../R02/01',845,100,555,400)
txt(1398,180,'R02    /    FL',21,True)
for j,s in enumerate(['306,8 г на лапу','Стальная ось 74 мм','Раздельные щёки','Рама не входила','в контрольную точку']):txt(1398,218+27*j,s)
txt(38,559,'01   /   Исходный образ. Характеристики на коллаже не приняты за ТЗ.',18,True)
txt(847,559,'02   /   Контрольный образец R02',18,True)
for i,k in enumerate('ABC'):
 x=38+541*i
 img(k+'_hero',x,590,522,408)
 txt(x,1034,k+'    /    '+titles[i],22,True)
 txt(x,1068,f'{float(data[i][2]):.0f} г     •     FL {float(data[i][1]):.1f} г     •     B макс. {float(data[i][4]):.3f} Н·м',17)
 txt(x,1100,risks[i],16,False,accent)
for i,k in enumerate('ABC'):
 page(k+'    /    '+titles[i])
 img(k+'_hero',38,102,950,742)
 img(k+'_leg',1020,102,620,527)
 txt(1022,669,'ПРОПОРЦИИ     /     мм',19,True,accent)
 for j,s in enumerate([['341 × 254 × 271','341 × 254 × 278','349 × 254 × 286'][i]+'   •   с ушами и выводами',
 'Корпус   '+['235 × 100 × 36','250 × 110 × 41','262 × 116 × 46'][i]+'     /     голова   '+['76 × 55','82 × 58','94 × 64'][i],
 'Оси 200 × 110    /    бедро 85    /    голень 95',
 'Ширина у колена 74    /    ствол '+['16','18','20'][i]+'    /    стопа Ø26']):txt(1022,707+32*j,s,18)
 for j,(s,t) in enumerate(zip(['Оценка робота','Одна лапа','Голова с TFT','Колено в стойке','Максимум сетки'],[2,1,11,3,4])):
  x=43+320*j
  txt(x,909,s,18)
  val=float(data[i][t]);txt(x,959,f'{val:.1f} г' if j<3 else f'{val:.3f} Н·м',31,True)
 txt(43,1028,risks[i],21,True,accent)
 txt(43,1074,'Бюджет 1500 г и 245 г на лапу превышен. Рабочий момент привода не установлен. Условные оболочки плат требуют обмера.',18)
 for group in range(2):
  page(k+'    /    '+['Ортогональные виды','Расположение узлов'][group])
  for j,(f,t) in enumerate(([('front','Спереди'),('side','Слева'),('top','Сверху'),('rear','Сзади')],[('leg','FL   /   опоры и сменная стопа'),('open','Без облицовки   /   зоны под платы'),('transparent','Полупрозрачный корпус   /   батарея выделена фиолетовым'),('exploded','Разнесение по узлам   /   условная схема')])[group]):
   x=44+810*(j%2);y=99+512*(j//2)
   img(k+'_'+f,x,y,774,456);txt(x+75,y+484,t,17,True)
doc.subset_fonts()
doc.save(str(out/'KODA_R03.pdf'),garbage=4,deflate=True)
for i,page in enumerate(pdf.open(str(out/'KODA_R03.pdf'))):
 if not i:page.get_pixmap(matrix=pdf.Matrix(1.45,1.45)).save(str(out/'compare.png'))


