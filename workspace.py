"""Shared CCFA handoffs. Standard library only."""
from pathlib import Path
import argparse,json,hashlib,uuid,os,datetime
roles=dict(zip(['lead','lit','exp','paper'],['科研总控与审稿-Agent','文献调研与创新-Agent','实验设计与工程-Agent','论文写作与绘图-Agent']))
steps=[('lead','任务'),('lit','调研与Idea'),('lead','方案决定'),('exp','实验与失败案例'),('paper','论文与图表'),('lead','审稿与下一轮')]
p=argparse.ArgumentParser()
p.add_argument('workspace',type=Path)
p.add_argument('action',choices=['init','status','publish','next','send','inbox','claim','done','accept','revise','watch','check-job','dashboard'])
p.add_argument('--role',choices=roles)
p.add_argument('--file',type=Path)
p.add_argument('--round',type=int)
p.add_argument('--step',type=int)
p.add_argument('--topic',default='')
p.add_argument('--to',choices=roles)
p.add_argument('--text',default='')
p.add_argument('--task')
p.add_argument('--timeout',type=int,default=120)
p.add_argument('--cursor',default='')
for flag in ('dev-host','queue','gpus','hours','profile'):
 p.add_argument('--'+flag,default='',type=str.strip)
a=p.parse_args()
if a.action not in ('init','check-job') and any((a.dev_host,a.queue,a.gpus,a.hours,a.profile)):
 p.error('资源参数只用于 init 或 check-job')
topic=a.topic.strip()
if topic and a.action not in ('init','next'):p.error('--topic 仅用于 init 或 next')
def check(ok,msg):
 if not ok:raise SystemExit(msg)
check(a.workspace.is_absolute(),'请使用当前主机的绝对路径')
root=a.workspace.resolve()
check(root!=Path(root.anchor) and root!=Path(__file__).resolve().parent,'请选择独立项目目录')
def safe(path):
 path=path.resolve()
 check(root in path.parents,'路径越出工作区')
 return path
hub=safe(root/'协作记录')
meta=hub/'workspace.json'
def create(path,obj):
 safe(path)
 tmp=path.with_name('.'+uuid.uuid4().hex+'.tmp')
 try:
  tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
  os.link(tmp,path)
 finally:tmp.unlink(missing_ok=True)
if a.action=='init':
 hub.mkdir(parents=True,exist_ok=True)
 if not meta.exists():create(meta,dict(id=uuid.uuid4().hex,roles=roles))
check(meta.is_file(),'请先 init')
cfg=json.loads(safe(meta).read_text(encoding='utf8'))
check(cfg['roles']==roles,'工作区版本不符')
resource=safe(hub/'resources.json')
def limits():
 try:
  cards=int(a.gpus)
  hours=float(a.hours)
  if 1<=cards<=32 and 0<hours<=48:return cards,hours
 except (ValueError,OverflowError):pass
 return 0,0
def valid_label(s):
 return bool(s and s.lower() not in ('none','null','tbd','待填') and not any(c in s for c in '【】<>$[]{}'))
if a.action=='init':
 policy={'mode':'cpu','id':cfg['id']}
 if valid_label(a.dev_host):policy.update(mode='dev',host=a.dev_host)
 cards,hours=limits()
 if valid_label(a.queue) and cards and (not a.profile or valid_label(a.profile)):
  policy.update(mode='aihc',queue=a.queue,gpus=cards,hours=hours,profile=a.profile)
 elif any((a.queue,a.gpus,a.hours,a.profile)):
  print('队列参数不完整或超限，跳过 AIHC')
 tmp=hub/(uuid.uuid4().hex+'.tmp')
 try:
  tmp.write_text(json.dumps(policy,ensure_ascii=False,indent=2),encoding='utf8')
  os.replace(tmp,resource)
 finally:tmp.unlink(missing_ok=True)
if a.action in ('init','status','check-job'):
 policy=json.loads(resource.read_text(encoding='utf8')) if resource.exists() else dict(mode='cpu',id=cfg['id'])
 check(policy['id']==cfg['id'],'资源记录不属于本工作区')
 print('RESOURCES',json.dumps(policy,ensure_ascii=False))
 if a.action=='check-job':
  cards,hours=limits()
  check(a.role=='exp' and policy['mode']=='aihc' and policy['queue']==a.queue and policy['profile']==a.profile and 0<cards<=policy['gpus']<=32 and 0<hours<=policy['hours']<=48,'禁止提交，资源不匹配')
  print('资源符合工作区限制，尚未提交')
  raise SystemExit
def setup(n):
 for name in roles.values():safe(root/name/f'R{n:03}').mkdir(parents=True,exist_ok=True)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def event(n,i):return safe(hub/f'R{n:03}-{i}.json')
n=1
while event(n,0).exists():n+=1
if n==1 and a.action=='init':
 setup(n);create(event(n,0),dict(id=cfg['id'],round=n));n+=1
n-=1
check(n>0,'缺少轮次记录')
def current(j):
 for k in range(j,0,-1):
  f=safe(hub/f'R{k:03}-topic.json')
  if f.exists():return json.loads(f.read_text(encoding='utf8'))['topic']
  val=json.loads(event(k,0).read_text(encoding='utf8')).get('topic')
  if val:return val
 return ''
def show(j):print('TOPIC =',current(j) or '未指定，继承项目方向或先调研再选题')
if a.action=='init':
 setup(n)
 if topic and topic!=current(n):
  check(not current(n) and not event(n,1).exists(),'已有主题或已发布任务。沿用时省略 --topic，改题请在下一轮指定或另建工作区。')
  create(hub/f'R{n:03}-topic.json',dict(topic=topic,round=n,id=cfg['id']))
def scan(n):
 for i,(r,title) in enumerate(steps,1):
  f=event(n,i)
  if not f.is_file():return i
  z=json.loads(f.read_text(encoding='utf8'))
  path=safe(root/z['file'])
  check(z['id']==cfg['id'] and z['round']==n and z['step']==i and z['role']==r and path.is_file() and digest(path)==z['sha256'],f'交付记录或原文件已变化，请核查 {f}')
  print(i,title,z['file'])
 return 7
# Event inbox, independent of the six formal milestones.
import time
queue=safe(hub/'协作任务')
def read(f):return json.loads(safe(f).read_text(encoding='utf8'))

def dashboard():
 from html import escape as h
 from urllib.parse import quote
 import re
 out=safe(root/'科研进展.html')
 cards=[]
 for j in range(n,0,-1):
  rnd=f'R{j:03}'
  records=[read(event(j,k)) for k in range(1,7) if event(j,k).exists()]
  count=len(records)
  body=''
  for r in ('lead','lit','exp','paper'):
   folder=safe(root/roles[r]/rnd)
   paths=[safe(root/o['file']) for o in records if o['role']==r]
   files=list(dict.fromkeys([*paths,*sorted(folder.glob('*.md'))]))
   def link(f):
    return '<a href="'+quote(safe(f).relative_to(root).as_posix())+'">'+h(f.stem)+'</a>'
   brief=folder/'进展摘要.md'
   def lines(f):
    return safe(f).read_text('utf-8-sig',errors='replace').splitlines() if f.is_file() else []
   notes=[v.strip(' -') for v in lines(brief) if v.strip() and not v.startswith('#')][:4]
   label='角色摘要' if notes else '原文摘录'
   if not notes and files:
    raw=lines((paths or files)[-1])
    refs=list(dict.fromkeys(re.findall(r'\[([^\]]+)\]\([^)]*(?:\.pdf|arxiv.org|openreview.net)[^)]*\)','\n'.join(raw))))
    if r=='lit' and refs:notes.append('相关文献 · '+'、'.join(refs[:12]))
    notes.extend([v for v in raw if v.strip() and not v.startswith(('#','|','上游','已读','读取','~~~'))][:2])
   summary=''.join('<p>'+h(v[:160]+('…' if len(v)>160 else ''))+'</p>' for v in notes) or '<p>暂无摘要</p>'
   body+=f'<article class="{r}"><b>{roles[r].split("-")[0]}</b><small>{label if files else "待记录"}</small>{summary}<footer>'+''.join(link(f) for f in files)+'</footer></article>'
  overview=safe(root/roles['lead']/rnd/'研究概览.md')
  info={}
  for line in lines(overview):
   key,sep,val=line.partition('：')
   if sep and val.strip():info[key.strip()]=h(val.strip())
  if j==n and not info.get('主题'):
   for older in range(j-1,0,-1):
    if current(older)!=current(j):break
    for line in lines(safe(root/roles['lead']/f'R{older:03}'/'研究概览.md')):
     key,sep,val=line.partition('：')
     if sep and key in ('主题','问题','动机'):info.setdefault(key,h(val))
    if info.get('主题'):break
  subject=info.get('主题') or h(current(j)) or '研究方向待确定'
  stage=info.get('阶段') or ('本轮已审稿' if count==6 else '已交付 '+str(count)+' 项，研究阶段待更新')
  brief=info.get('简报') or info.get('进展') or '本轮概览待补充'
  facts=''
  for field in ['文献','模型','Benchmark','方法','Baseline','指标','结果']:
   if info.get(field):
    value=info[field]
    if field=='Baseline' and '｜' in value:
     value=''.join('<p><b>'+v.replace('｜','</b>　',1)+'</p>' if '｜' in v else '<p>'+v+'</p>' for v in value.split('；'))
    facts+=f'<div class="row"><strong>{field}</strong><div>{value}</div></div>'
  if j==n:
   def row(label,key):
    return '<div class="row"><strong>'+label+'</strong><div>'+info[key]+'</div></div>' if key in info else ''
   top=f'<header><div class="meta">研究进展　 /　 第 {j} 轮</div><h1>{subject}</h1><h2>{info.get("问题","")}</h2><p>{info.get("动机","")}</p></header>'
   top+=f'<main><div class="phase"><i></i>{stage}</div><p>{info.get("进展","总控尚未填写本轮进展。")}</p>'+row('主要发现','发现')+row('下一步','下一步')+row('当前阻碍','阻碍')+'</main>'
   if facts:top+='<section><h2>本轮研究方案与结果</h2>'+facts+'</section>'
  history='<details><summary>研究方案与结果</summary>'+facts+'</details>' if j<n and facts else ''
  cards.append(f'<section><b>第 {j} 轮　·　{stage}</b><p>{brief}</p>{history}<details id="{rnd}"><summary>查看四个 Agent 的工作与原始材料</summary><small>{rnd}　已交付 {count} / 6 项</small><div class="grid">{body}</div></details></section>')
 page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>研究进展</title>
<style>*{box-sizing:border-box}body{background:#f5f7f9;color:#172e44;font:16px/1.65 system-ui,"Microsoft YaHei";max-width:990px;margin:auto;padding:32px 5vw;overflow-wrap:anywhere}header{margin-bottom:22px}.meta,strong,summary{color:#086d64;font-weight:650;font-size:15px}h1{font-size:clamp(24px,4vw,35px);line-height:1.35;margin:10px 0 14px}h2{font-size:19px;margin:0}p{margin:6px 0;color:#45596d}main,section{background:white;border:1px solid #dae4ea;border-radius:16px;padding:20px 24px}main{margin-bottom:18px;border-top:4px solid #118479}.phase{font-size:21px;font-weight:bold}i{display:inline-block;background:#138577;width:11px;height:11px;border-radius:50%;margin-right:12px}.row{display:grid;grid-template-columns:112px 1fr;padding-top:13px;margin-top:13px;border-top:1px solid #e7edf1}nav{display:flex;align-items:center;justify-content:space-between;margin:28px 0 12px}input{padding:9px;border:1px solid #ccdbe3;border-radius:8px;width:48%;font:inherit;font-size:14px}section{margin-bottom:14px}summary{cursor:pointer;margin-top:10px}small{font-size:13px;color:#607588;margin-left:8px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:12px;margin-top:12px}article{background:#f5f8fa;padding:14px;border-radius:10px;font-size:14px}a{display:inline-block;color:#2166a3;margin:5px 12px 0 0;font-size:13px}@media(max-width:520px){body{padding:18px 14px}main,section{padding:15px}.row{display:block}strong{display:block;margin-bottom:4px}}</style>"""
 page+=top+'<nav><h2>研究历程</h2><input placeholder="搜索轮次、论文或结果" aria-label="搜索"></nav>'+''.join(cards)+f'<small>看板更新于 {datetime.datetime.now():%Y-%m-%d %H:%M}</small>'
 page+="""<script>let q=document.querySelector('input');q.oninput=()=>{for(let s of document.querySelectorAll('section')){s.hidden=!s.textContent.toLowerCase().includes(q.value.toLowerCase());s.querySelector('details').open=!!q.value&&!s.hidden}};setInterval(()=>{if(!q.value&&!document.hidden&&!document.querySelector('details[open]')&&!window.getSelection().toString()&&document.activeElement!==q)location.reload()},60000)</script></html>"""
 tmp=out.with_name('.'+uuid.uuid4().hex+'.tmp')
 try:
  tmp.write_text(page,encoding='utf8')
  os.replace(tmp,out)
 finally:tmp.unlink(missing_ok=True)
def redraw():
 try:dashboard()
 except Exception as exc:print('看板更新失败',exc,file=__import__('sys').stderr)
if a.action=='dashboard':
 dashboard()
 print(root/'科研进展.html')
 raise SystemExit

def snapshot():
 tasks={}
 for f in sorted(queue.glob('*.open.json')):
  x=read(f);key=x['key']
  check(f.name==key+'.open.json' and x['id']==cfg['id'],'任务记录不匹配')
  claim=safe(queue/(key+'.claim.json'))
  x['version']=1
  if claim.exists():
   x['claim']=read(claim)
   while True:
    stem=key if x['version']==1 else key+'.v'+str(x['version'])
    done=safe(queue/(stem+'.done.json'))
    if not done.exists():break
    x['done']=read(done)
    decision=safe(queue/(stem+'.accept.json'))
    if not decision.exists():break
    d=read(decision)
    if d.get('decision')!='revise':
     x['accept']=d
     break
    x['feedback']=d['text']
    x.pop('done')
    x['version']+=1
  x['state']='accepted' if 'accept' in x else 'review' if 'done' in x else 'working' if 'claim' in x else 'open'
  x['owner']=x['sender'] if 'done' in x else x['to']
  tasks[key]=x
 return tasks
def display(tasks,who):
 for k,x in sorted(tasks.items(),key=lambda kv:kv[1]['utc']):
  if 'accept' in x or (who and who not in [x['sender'],x['to']]):continue
  print(k,'R%03d'%x['round'],x['sender']+'->'+x['to'],x['state'],'v'+str(x['version']),x.get('feedback',''),x.get('topic',''),'待办人',x['owner'],x['text'],x.get('done',{}).get('file',''))
def signal(who):
 return hashlib.sha256(json.dumps([sorted(f.name for f in hub.glob('R*.json')),[x for x in snapshot().values() if not who or who in (x['sender'],x['to'])]],sort_keys=True).encode()).hexdigest()
if a.action in ['inbox','watch']:
 if a.action=='watch':
  check(0<=a.timeout<=3600,'等待秒数范围 0–3600')
  end=time.monotonic()+a.timeout
  while a.cursor and signal(a.role)==a.cursor and time.monotonic()<end:
   time.sleep(min(3,max(0,end-time.monotonic())))
 token=signal(a.role)
 print('cursor',token,'changed' if token!=a.cursor else 'timeout')
 display(snapshot(),a.role)
 raise SystemExit
if a.action in ['send','claim','done','accept','revise']:
 check(a.role and a.round==n,'请指定角色与当前轮次')
 queue.mkdir(exist_ok=True)
 data=dict(role=a.role,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 if a.action=='send':
  check(a.to and a.to!=a.role and a.text.strip(),'请指定另一角色和任务要求')
  key=hashlib.sha256(json.dumps([cfg['id'],n,a.role,a.to,a.text.strip()]).encode()).hexdigest()[:20]
  state='open'
  data.update(id=cfg['id'],round=n,sender=a.role,to=a.to,text=a.text.strip(),key=key,topic=current(n))
 else:
  key=a.task;x=snapshot().get(key);state=a.action
  check(x and x['owner']==a.role and x['state']==dict(claim='open',done='working',accept='review',revise='review')[state],'角色、任务或状态不匹配')
  if state in ('done','claim'):check(x.get('topic','')==current(n),'主题已变，请在本轮重新派发相关任务')
  if state=='done':
   check(a.file,'请提供答复文件')
   f=safe(root/a.file)
   check((root/roles[a.role]/f'R{n:03}') in f.parents and f.is_file() and f.suffix.lower()=='.md' and f.read_text(encoding='utf-8-sig').strip(),'请提供本人当前轮次的非空 Markdown 答复')
   data.update(file=f.relative_to(root).as_posix(),sha256=digest(f))
  if state in ('accept','revise'):
   data['decision']=state
   state='accept'
   check(digest(safe(root/x['done']['file']))==x['done']['sha256'],'答复已变化，请先核对版本')
   check(a.text.strip(),'请说明核验结论')
   data.update(text=a.text.strip())
 stem=key if state=='open' or x['version']==1 else key+'.v'+str(x['version'])
 try:create(queue/(stem+'.'+state+'.json'),data)
 except FileExistsError:raise SystemExit('已有相同记录 '+key)
 redraw()
 print(key,a.action)
 raise SystemExit
if a.action in ('status','next'):display(snapshot(),None)

print(root,cfg['id'],f'R{n:03}')
if n>1:print('上一轮审稿',json.loads(event(n-1,6).read_text(encoding='utf8'))['file'])
show(n)
i=scan(n)
if a.action in ('publish','next'):
 check(a.round==n,'请重新读取当前轮次')
 if a.action=='next':
  check(i==7 and a.role=='lead','需总控完成本轮审稿后再开新轮')
  setup(n+1);create(event(n+1,0),dict(id=cfg['id'],round=n+1,topic=topic or current(n)));n+=1;i=1
  print(f'R{n:03}');show(n)
 else:
  check(a.step==i and i<=6 and a.role==steps[i-1][0] and a.file,'交接步骤、负责人或文件不符')
  f=safe(root/a.file)
  folder=safe(root/roles[a.role]/f'R{n:03}')
  check(folder in f.parents and f.is_file() and f.suffix.lower()=='.md' and f.read_text(encoding='utf-8-sig').strip(),'请提交本角色本轮非空 Markdown 文件')
  check(all(json.loads(event(n,j).read_text(encoding='utf8'))['file']!=f.relative_to(root).as_posix() for j in range(1,i)),'请新建独立交付文件')
  create(event(n,i),dict(id=cfg['id'],round=n,step=i,role=a.role,file=f.relative_to(root).as_posix(),sha256=digest(f),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
  print('已交付',f);i+=1
if i<=6:
 r,title=steps[i-1];print('下一步',i,r,root/roles[r]/f'R{n:03}'/(title+'.md'))
else:print('本轮已审稿，总控判断是否进入下一轮')

if a.action in ('init','next','publish'):redraw()
