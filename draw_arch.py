"""Render the bilingual research loop diagram with Pillow and Microsoft YaHei."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math

base=Path(__file__).parent
S=3
im=Image.new('RGB',(1200*S,750*S),'#F4F6FA')
d=ImageDraw.Draw(im)
ink='#142641'
slate='#455B74'
green='#047D70'
wire='#7791AD'
def xy(p):return tuple(round(x*S) for x in p)
def line(*points,c=wire,w=2):
 d.line([xy(p) for p in points],fill=c,width=w*S,joint='curve')
def rect(x,y,r,b,fill,rad=16,edge=None):
 d.rounded_rectangle(xy((x,y,r,b)),radius=rad*S,fill=fill,outline=edge,width=S)
def dot(x,y,r,fill=None,edge=None,w=2):
 d.ellipse(xy((x-r,y-r,x+r,y+r)),fill,edge,width=w*S)
def label(x,y,s,size,color=ink,bold=False,left=False):
 f=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc',size*S)
 d.text(xy((x,y)),s,font=f,fill=color,anchor='lm' if left else 'mm')
def arrow(x,y,angle,c=wire):
 a=math.radians(angle)
 d.polygon([xy((x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a))) for u,v in [(0,0),(-10,-5),(-10,5)]],fill=c)
def icon(x,y,k,c):
 if k==0:
  for u,v in [(-5,-3),(3,5)]:rect(x+u-12,y+v-14,x+u+11,y+v+13,'white',3,c)
  for v in [-2,4,10]:line((x-3,y+v),(x+8,y+v),c=c)
 elif k==1:
  line((x-9,y-17),(x+9,y-17),c=c,w=3)
  line((x-5,y-16),(x-5,y-6),(x-16,y+13),(x-14,y+16),(x+14,y+16),(x+16,y+13),(x+5,y-6),(x+5,y-16),c=c,w=3)
  line((x-10,y+4),(x+10,y+4),c=c)
  dot(x-4,y+10,2,c);dot(x+4,y+8,1.6,c)
 else:
  line((x-16,y-16),(x-16,y+15),(x+18,y+15),c=c,w=3)
  pts=[(x-9,y+5),(x-1,y-5),(x+7,y),(x+16,y-13)]
  line(*pts,c=c,w=3)
  for u,v in pts:dot(u,v,3,c)
label(45,48,'WTH Research Loop',35,ink,True,True)
label(988,49,'四角色协作架构',22,slate,True,True)
line((45,86),(1155,86),c='#D8E0EA')
rect(206,116,994,217,ink,20)
dot(261,166,30,'#294562')
for r in [16,8]:dot(261,166,r,edge='#86E7D0')
dot(261,166,3,'#86E7D0')
label(310,166,'科研总控与审稿',28,'white',True,True)
line((549,141),(549,193),c='#466079')
label(766,166,'确定问题   ·   评审结果   ·   决定下一轮',21,'#E1ECF8')
line((600,217),(600,253))
line((236,253),(964,253))
for i,(x,title,kicker,col,tint,a,b) in enumerate([
 (236,'文献调研与创新','LITERATURE',green,'#E1F5EF','精读相关论文，比较已有方法','提出研究假设与关键对照'),
 (600,'实验设计与工程','EXPERIMENTS','#275BC2','#E7EFFF','运行主实验，分析失败样本','记录指标与实验结论'),
 (964,'论文写作与绘图','WRITING','#7643AB','#F0E9FA','用结果支撑论文主张','制作图表，指出证据缺口')]):
 line((x,253),(x,285));arrow(x,285,90)
 rect(x-160,290,x+160,493,'white',19,'#D7E0EB')
 rect(x-136,315,x-78,373,tint,15)
 icon(x-107,344,i,col)
 label(x-60,323,kicker,14,col,True,True)
 label(x-60,357,title,24,ink,True,True)
 line((x-135,394),(x+135,394),c='#E7EDF4',w=1)
 label(x,424,a,19,slate)
 label(x,460,b,19,slate)
 line((x,499),(x,548),c=green)
 arrow(x,499,-90,green);arrow(x,548,90,green)
for x in [418,782]:
 line((x-17,390),(x+17,390))
 arrow(x-17,390,180);arrow(x+17,390,0)
rect(76,554,1124,653,'#DCF2EE',18,'#B7E0D8')
label(225,603,'共享工作区',27,green,True)
for x,t in [(441,'论文与想法'),(641,'数据与结果'),(841,'稿件与图表'),(1028,'进展看板')]:
 line((x-99,584),(x-99,622),c='#A9D6CE')
 label(x,603,t,20,ink,True)
line((1124,603),(1160,603),(1160,166),(1000,166),c=green,w=3)
arrow(1000,166,180,green)
label(1073,142,'反馈与复核',17,green,True)
for i,t in enumerate(['研究任务','文献与假设','方案选择','实验验证','论文与图表','复审与迭代']):
 x=135+i*185
 label(x,702,t,19,slate,True)
 if i<5:line((x+65,702),(x+119,702));arrow(x+119,702,0)
im.resize((2400,1500),Image.Resampling.LANCZOS).save(base/'WTH-Research-Loop.png',optimize=True)
