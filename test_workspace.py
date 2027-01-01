import subprocess as sp,sys,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
 base=[sys.executable,'-X','utf8',str(Path(__file__).with_name('workspace.py')),d]
 def run(*args,bad=False):
  p=sp.run(base+list(args),capture_output=True,encoding='utf8')
  assert (p.returncode==0)!=bad,(args,p.stderr)
  if bad:assert 'Traceback' not in p.stderr,p.stderr
  return p.stdout
 run('init','--topic','测试')
 for i in range(1,7):
  if i==4:
   c=run('inbox','--role','lit').split()[1]
   w=sp.Popen(base+['watch','--role','lit','--cursor',c,'--timeout','6'],stdout=sp.PIPE,encoding='utf8')
   msg='send --round 1 --role exp --to lit --text 补查'.split()
   k=run(*msg).split()[0]
   assert k in w.communicate(timeout=10)[0]
   run(*msg,bad=True)
   def act(a,r,*args,bad=False):run(a,'--round','1','--role',r,'--task',k,*args,bad=bad)
   act('claim','paper',bad=True)
   act('claim','lit')
   for v in (1,2):
    f=Path(d)/'文献调研与创新-Agent'/'R001'/f'{v}.md'
    f.write_text('ok')
    act('done','lit','--file',str(f))
    f.write_text('changed')
    act('accept','exp','--text','ok',bad=True)
    f.write_text('ok')
    act('revise' if v==1 else 'accept','exp','--text','核查')
   assert k not in run('inbox')
   pending=run('send','--round','1','--role','paper','--to','exp','--text','补图').split()[0]
  j,r,path=run('status').split('下一步 ')[1].strip().split(' ',2)
  assert int(j)==i
  Path(path).write_text('ok')
  run('publish','--step',j,'--role',r,'--round','1','--file',path)
 run('next','--round','1','--role','lead')
 run('init')
 assert pending in run('inbox','--role','exp')
 print('PASS')
 q='--queue test --gpus 8 --hours 24'.split()
 def job(*args,bad=False):run('check-job','--role','exp',*args,bad=bad)
 assert '"cpu"' in run('init','--queue','test')
 job(*q,bad=True)
 assert '"dev"' in run('init','--dev-host','dev1','--gpus','8')
 assert '"aihc"' in run('init',*q)
 job(*q)
 for flag,value in [('--queue','other'),('--gpus','9'),('--hours','25')]:
  spec=q.copy()
  spec[spec.index(flag)+1]=value
  job(*spec,bad=True)
 assert '"cpu"' in run('init')
 job(*q,bad=True)
 print('RESOURCES PASS')
 page=Path(d)/'科研进展.html'
 assert 'R001' in page.read_text('utf8') and 'R002' in page.read_text('utf8')
 (Path(d)/'文献调研与创新-Agent'/'R002'/'进展摘要.md').write_text('<test> idea',encoding='utf8')
 run('dashboard')
 assert '&lt;test&gt; idea' in page.read_text('utf8')
 print('DASHBOARD PASS')
