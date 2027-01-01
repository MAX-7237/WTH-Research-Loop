names=['', '科研总控与审稿-Agent', '文献调研与创新-Agent', '实验设计与工程-Agent', '论文写作与绘图-Agent']
from pathlib import Path
import csv,json,re,hashlib
D=Path(__file__).resolve().parent
P=D.parent/'Paper-Skill'
rows=list(csv.DictReader((P/'目录.csv').open(encoding='utf-8-sig')))
parts=(P/'四Agent启动Prompt.md').read_text(encoding='utf-8-sig').split('## ')
assert len(parts)==7 and all(parts[i+1].startswith(f'Agent {i}｜') for i in range(1,5))
core=['pipeline-orchestrator project-scaffolder idea-reviewer paper-reviewer integrity-auditor submission-checker skill-forger','literature-searcher literature-monitor idea-optimizer idea-reviewer experiment-designer','experiment-designer research-engineer integrity-auditor','paper-to-exemplar paper-writer visual-composer submission-checker rebuttal-writer']
core=[['ccf-'+x for x in ('humanization common '+a).split()] for a in core]
owners={n:i for i in [1,4,3,2] for n in core[i-1]}
owners.update({'ccf-idea-reviewer':1,'ccf-experiment-designer':3,'ccf-integrity-auditor':1,'ccf-submission-checker':1})
extra={'academic-research-suite':'241','aihc-train22-monitor':'13','aihc-dashboard':'13','research-loop':'1234','nature-shared':'1234','imbo':'1234','citation-audit':'421','citation-crosscheck':'421','experiment-audit':'31','analyze-results':'34','story-and-experiments':'243','result-to-claim':'413','claims-drafting':'42','visualize':'43','lark-doc':'124','lark-wiki':'124','lark-sheets':'134','lark-drive':'1234','lark-markdown':'124','lark-whiteboard':'42','beautiful-feishu-whiteboard':'42','lark-slides':'4','lark-note':'2','review':'31','overleaf-workflow':'41','proof-checker':'21','nature-data':'32','nature-statistics':'32','nature-ref-verifier':'42','nature-citation':'42','cigarball-anti-defensive':'41','cigarball-writing':'41','paper-claim-audit':'14','paper-plan':'42','nature-reviewer':'1','nature-experiment-log':'3','nature-downloader':'2','follow-builders':'2','link-browser':'24','nature-rockmech':'2','nature-social-science':'2','nature-reader':'24','nature-paper-card':'24','nature-paper-xray':'24','nature-paper-trans':'24','web-debug-search':'3','research-wiki':'21','nature-literature-pipeline':'2','research-refine':'21','research-refine-pipeline':'12','aihc-queue-submit':'3'}
def roles(n):
 if n.startswith('ccf-'):
  a=owners[n];return str(a)+''.join(str(i) for i in range(1,5) if i!=a and n in core[i-1])
 if n in extra:return extra[n]
 for r,pat in [('1','review|audit|integrity|orchestrator|research-pipeline|auto-paper|resubmit|patent-pipeline'),('2','search|arxiv|alphaxiv|deepxiv|openalex|semantic-scholar|idea-|novelty|research-lit|lit-review|exploration|prior-art|formula|proof|lean-|invention|advisors|kill-argument|wiki-enrich|embodiment'),('3','aihc|ssh-|vpn|experiment|training|ablation|serverless|gpu|implement|dse-|github|new-repo|sdk|shell|split-to|system-profile|jiankong|openai-docs'),('4','nature-|paper-|figure|imagegen|slides|poster|writing|humanizer|rebuttal|overleaf|presentation|render-|pixel-art|scientific-colors|mermaid|canvas|specification|jurisdiction|grant-|course')]:
  if re.search(pat,n,re.I):return r
 return '1'
def write(p,s):
 if p.name=='任务.md':
  code=['lead','lit','exp','paper'][names.index(p.parent.name)-1]
  s+='\n## 共享工作区\n\n本角色标识为 '+code+'。先读 [工作区协作](../工作区协作.md)，运行 status，读取已发布的上游文件。在指定工作区的 '+p.parent.name+'/当前轮次/ 下写入成果，按对应步骤 publish 后通知总控。不得在技能目录中写项目产物。\n'
  s+='\n## 持续职责\n\n每次取得实质进展、交付或复审时，先更新本人本轮目录的 进展摘要.md，再运行 workspace.py WORKSPACE dashboard。遵循并行循环中的看板格式。遵循 [并行循环](../并行循环.md)。进入、恢复、交付后均查 status 与 inbox --role '+code+'。主动跨角色派单，检查答复并反馈。正式交付后继续以下工作。\n\n'+{
   'lead':'用 ccf-pipeline-orchestrator 跟踪全队未结任务、资源和下一检查点。遇到新证据、退回或失联时联系责任人，唤回空闲角色。用 ccf-paper-reviewer 复审修改后的主张。',
   'lit':'用 ccf-literature-monitor 跟进新工作。读取失败案例与论文主张，用 ccf-literature-searcher 核查原文、代码、训练规模与基线，用 ccf-idea-optimizer 提出可区分解释的实验。直接把建议发给实验和写作，追踪采纳结果。',
   'exp':'用 ccf-research-engineer 检查作业、日志和检查点。等待时整理逐例失败、核查数据与评测，向文献请求解释。用 ccf-experiment-designer 据反馈调整实验，向论文同步可用结果和限制。',
   'paper':'用 ccf-paper-writer 维护主张与证据对应关系，用 ccf-visual-composer 更新图表。缺引用找文献，缺对照找实验。每次结果变化重新检查摘要、正文与图表，撤回失效结论。'
  }[code]+'\n'
 if p.name in ('任务.md','共同规则.md'):
  link='../' if p.name=='任务.md' else ''
  if p.name=='任务.md' and code=='exp':
   s=s.replace('小实验用于调试，主结论由正常规模的训练与评测支持。','主结论由代表性模型和正式协议下的训练或评测支持。').replace('科研总控与审稿-Agent 和 4','科研总控与审稿-Agent 和 论文写作与绘图-Agent')
   s=s.replace('第一轮并行', (D/'主实验优先.md').read_text(encoding='utf8')+'\n\n第一轮并行')
  if p.name=='共同规则.md' or code=='lead':
   s+='\n## 主实验优先\n\n总控在启动、换轮、阶段或结论改变时维护本人本轮的 研究概览.md，按并行循环规定的字段更新首页，随后重建看板。按 [主实验优先]('+link+'主实验优先.md) 派发和审查。首轮明确科学问题、代表性模型、正式数据、关键对照与指标。条件具备直接开展主实验。总控优先复核真实样例和评测协议，避免将合成枚举或 smoke 设为前置步骤或反复追加。看板区分主实验、诊断与待启动。\n'

  s='先读 [算力选项]('+link+'算力选项.md)，以 status 的 RESOURCES 为准。默认只用 CPU，不追问队列信息。以下 AIHC 操作仅在 aihc 模式适用。\n\n'+s
  for k in range(1,5):s=s.replace(f'Agent {k}',names[k]).replace(f'Agent-{k}',names[k])
 s=s.replace(str(Path.home()),'~')
 p.write_text(s,encoding='utf8')
def table(p,rr):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rr[0]);w.writeheader();w.writerows(rr)
for r in rows:
 p=Path(r['path']);assert p.is_file(),p
 a=roles(r['name']);r.update(owner='全员' if r['name'] in ('ccf-common','ccf-humanization') else names[int(a[0])],agents=','.join(names[int(x)] for x in a),current_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
table(D/'分工总表.csv',rows)
tasks=['负责项目状态、优先级和验收。先复核现有证据和未完作业。接收 文献调研与创新-Agent 的方案、实验设计与工程-Agent 的结果和 论文写作与绘图-Agent 的稿件，独立审查并给出下一轮决定。只有维护技能本身时使用 skill-forger。','负责文献库、最近工作对照和方法设计。先读 [文献调研指南](../../Paper-Skill/00%20文献调研/README.md)。将论文来源、训练设置、候选机制与反例交给 科研总控与审稿-Agent、实验设计与工程-Agent、论文写作与绘图-Agent。辅助评审和实验设计，最终由 科研总控与审稿-Agent 审查、实验设计与工程-Agent 制定方案。','唯一负责代码、调度、实验记录和结果表。先核对资源与已有作业。将配置、日志、指标分母和失败案例交给 科研总控与审稿-Agent、文献调研与创新-Agent、论文写作与绘图-Agent。自查结果后由 科研总控与审稿-Agent 独立审核。','唯一负责论文源文件、图片和编译。先检查论点与缺失证据，向 文献调研与创新-Agent 核实引用，向 实验设计与工程-Agent 核实数字。交给 科研总控与审稿-Agent 独立审稿并做投稿检查。正式收到评审意见后才处理 rebuttal。']
links={}
for i in range(1,5):
 d=D/names[i];rr=[r for r in rows if names[i] in r['agents'].split(',')]
 cc=core[i-1];rr.sort(key=lambda r:(cc.index(r['name']) if r['name'] in cc else 99,r['name'],r['source']))
 table(d/'技能清单.csv',rr)
 body=parts[i+1].replace(f'Agent {i}｜',names[i]+'｜').split('\n',1)
 write(d/'任务.md','# '+body[0]+'\n\n'+tasks[i-1]+'\n\n先按 [共同规则](../共同规则.md) 执行，再读 [技能导航](技能导航.md) 中本角色的主用技能。仅执行本角色分工，不再派生团队。\n\n'+body[1])
 lines=['# '+body[0],'','先依次读取前两项，再按任务调用对应的 CCF-A 专项。辅助工具不接管流程。同名版本择一，优先使用适合当前宿主的版本。','','## CCF-A 主流程']
 for j,r in enumerate(rr):
  p=Path(r['path']);n=r['name']
  if j==len(cc):lines+=['','## 按需辅助','']
  lines.append(f"- [{n}]({p.as_uri()}) · {r['owner']} · {r['source']}")
  if n in cc:links[f'{names[i]}/CCF-A/{j+1:02} {n}']=str(p)
 write(d/'技能导航.md','\n'.join(lines)+'\n')
 print(i,len(rr),len(cc))
write(D/'共同规则.md','## '+parts[1]+'## '+parts[6]+'\n以上执行节奏适用于总控。子 Agent 只执行所派角色，向总控回传证据。暂停状态下不自行恢复任务。\n')
for key,val in json.loads((P/'links.json').read_text(encoding='utf8')).items():
 target=Path(val)
 if key.startswith('10 '):continue
 if key.startswith('00 '):agents={2}
 elif 'AIHC 提交指南' in key:agents={1,3}
 elif 'CCF 全套' in key:agents={1,2,3,4}
 else:agents={i for r in rows if Path(r['path']).is_relative_to(target) for i in range(1,5) if names[i] in r['agents']}
 if not agents:agents={1}
 for i in agents:links[f'{names[i]}/资源/'+key.replace('/',' - ')]=val
for i in [1,2,3,4]:links[f'{names[i]}/Paper-Skill 原始资料']=str(P)
write(D/'资源映射.json',json.dumps(links,ensure_ascii=False,indent=1))
assert all(Path(v).exists() for v in links.values())
print(len(rows),len(links),sum(r['sha256']!=r['current_sha256'] for r in rows))
