from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(2400,1500),'#f2f6fa')
d=ImageDraw.Draw(im)
navy='#142c48';muted='#506781';teal='#08796e'
def t(x,y,s,size,color=navy,b=True):
 d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',size),fill=color,anchor='mm')
def box(x,y,w,h,c):d.rounded_rectangle((x-w,y-h,x+w,y+h),28,c)
def link(x,y,z):
 d.line((x,y,x,z),muted,6)
 for a,k in [(y,1),(z,-1)]:d.polygon([(x,a),(x-13,a+17*k),(x+13,a+17*k)],muted)
t(1200,82,'WTH Research Loop  /  四角色科研协作',63)
t(1200,169,'CCF-A Skills     •     指定工作区     /     可选研究主题     /     可选算力配置',34,muted,False)
for i,(title,one,two,c) in enumerate([('科研总控与审稿','确定问题  ·  分配任务','复核结论  →  下一轮',navy),('文献调研与创新','精读论文  ·  对比方法','跟踪新作  →  更新假设',teal),('实验设计与工程','训练评测  ·  分析失败','调整方法  →  再实验','#2959ac'),('论文写作与绘图','整理证据  ·  绘制图表','发现缺口  →  请求补查','#73529b')]):
 x=360+560*i
 box(x,400,258,162,'white')
 t(x,300,'0'+str(i+1)+'   '+title,40,c)
 t(x,405,one,33,navy,False);t(x,490,two,32,muted,False)
 link(x,565,660)
box(1200,765,1098,103,navy)
t(1200,728,'共享工作区    /    WORKSPACE',44,'white')
t(1200,811,'成果文件     •     协作收件箱     •     版本记录     •     派发 → 认领 → 交付 → 复核或退回',34,'#d4e8fc',False)
for x,c,title,one,two in [(640,'#dcefe9','自动生成  /  科研进展看板','按轮次汇总四个角色的成果','论文与发现   ·   实验结果   ·   Idea 变化'),(1760,'#dfeafa','算力选择  /  每次启动独立配置','默认仅 CPU    ·    可指定开发机','AIHC 需明确队列、卡数和时长')]:
 link(x,872,963);box(x,1093,538,128,c)
 t(x,1023,title,40);t(x,1105,one,35,navy,False);t(x,1175,two,33,muted,False)
t(1200,1310,'正式交付顺序    /    四个角色全程并行',36,teal)
t(1200,1408,'研究任务    →    文献与 Idea    →    方案决定    →    实验与失败案例    →    论文与图表    →    审稿与下一轮',38)
im.save('WTH-Research-Loop.png')
im.resize((800,500)).save('preview-temp.png')
