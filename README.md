# WTH-Research-Loop

四个 Agent 共用一个研究工作区，按轮次记录文献、实验、论文和独立复核。默认只用 CPU。

## 安装与测试

将仓库克隆到 ~/.codex/skills/WTH-Research-Loop。工作区脚本仅依赖 Python 3.10+ 标准库。执行 python -X utf8 test_workspace.py 可在临时目录测试，无需 GPU 或云账号。

完整科研流程需另行安装 ccf-skill。导航中 Codex/ 表示 ~/.codex/skills/，其他工具按需配置。仓库包含技能索引，不含第三方技能本体、个人资源和凭证。仅从本机 Paper-Skill 重建索引时才需要相邻 Paper-Skill 目录和 Windows 快捷方式。重建产物含本地路径，提交前检查差异。


[共享工作区与交接流程](工作区协作.md)

直接复制 [Instruction](Instruction) 即可启动。

## 启动模板

只需填工作区。TOPIC 可填写领域、具体问题或研究假设，也可留空或删除。留空时优先延续已有研究，新项目先调研再选题。

```text
使用 $wth-research-loop 开启 Goal 模式。
WORKSPACE = 【工作区绝对路径】
TOPIC =
DEV_HOST =
AIHC_QUEUE =
AIHC_GPUS =
AIHC_HOURS =
AIHC_PROFILE =

调用四个 Agent 共同研究一篇论文，以 CCF-A 为核心，文献调研为 P0。
共用工作区，按角色任务书和交接记录持续迭代。算力留空默认只用 CPU，不询问队列。
围绕指定主题探索有价值的问题和新方法，以有竞争力的真实结果为目标。
现在开始执行。
```

例如 `TOPIC = 世界动作模型能否识别自己生成的动作无法实现的未来？`

[算力选项与示例](算力选项.md) · [四角色并行循环](并行循环.md)

## 自动科研看板

打开 WORKSPACE 下的 科研进展.html，按时间倒序查看所有轮次，可搜索论文、实验、Idea 和结论，点击文件名查看证据。初始化、交付、协作任务变化和换轮时自动生成。打开页面空闲时每分钟刷新。旧项目用 python workspace.py WORKSPACE dashboard 重建，无需 init。仅在本机或工作区生成，不上传。远端看板可通过远程编辑器预览。

## 科研架构

![四角色架构](WTH-Research-Loop.png)


```mermaid
flowchart TB
  U["启动指令 · WORKSPACE 必填 · TOPIC 和算力可选"] --> L
  subgraph A["CCF-A · 四个角色持续协作"]
    L["科研总控与审稿<br/>选题 · 派发 · 复审"] <--> W[("共享 Workspace<br/>成果 · 收件箱 · 版本记录")]
    W <--> B["文献调研与创新 · P0<br/>追踪论文 · 提出假设"]
    W <--> E["实验设计与工程<br/>训练评测 · 失败分析"]
    W <--> P["论文写作与绘图<br/>检查主张 · 更新图表"]
    B <-->|方案与失败案例| E
    E <-->|结果与补实验| P
  end
  E --> R{"本次算力授权"}
  R -->|默认| C["仅 CPU"]
  R -->|指定主机| D["开发机"]
  R -->|队列、卡数、时长齐全| G["AIHC · 提交前检查"]
  classDef core fill:#153657,color:#fff,stroke:#153657
  classDef work fill:#def6ef,color:#123f38,stroke:#409385
  classDef option fill:#fff3da,color:#64420a,stroke:#cb9435
  class L,W core
  class B,E,P work
  class C,D,G option
```

正式交付按 **任务 → 调研与 Idea → 方案决定 → 实验与失败案例 → 论文与图表 → 审稿与下一轮** 推进。四个角色随时可以发起补查、退回修改和复核。

## 简短启动方式

> 使用 $wth-research-loop，调用四个 Agent 协同推进一篇论文。WORKSPACE = 【本机绝对路径或 SSH 主机及远程绝对路径】。四人共用该工作区，读取上游文件，在自己的目录交付并循环复核。按 CCF-A 流程从文献调研开始，先核查已有工作，再推进方法、实验、写作与独立复核。

只调用一个角色时可用「使用 $wth-research-loop，指定 文献调研与创新-Agent，针对【项目路径】完成文献调研与方法创新。」

若当前会话未发现技能，直接要求读取并执行 ~/.codex/skills/WTH-Research-Loop\SKILL.md，附上同样的任务和路径。

[总控流程](SKILL.md) · [共同规则](共同规则.md) · [分工总表](分工总表.csv) · [原始资料](../Paper-Skill/README.md)

| 角色 | 主责 | 可用技能 |
|---|---|---|
| [科研总控与审稿-Agent](科研总控与审稿-Agent/任务.md) | 总控、决策、独立审查 | [导航](科研总控与审稿-Agent/技能导航.md) |
| [文献调研与创新-Agent](文献调研与创新-Agent/任务.md) | 文献、创新、方法 | [导航](文献调研与创新-Agent/技能导航.md) |
| [实验设计与工程-Agent](实验设计与工程-Agent/任务.md) | 实验、代码、算力 | [导航](实验设计与工程-Agent/技能导航.md) |
| [论文写作与绘图-Agent](论文写作与绘图-Agent/任务.md) | 稿件、图表、编译 | [导航](论文写作与绘图-Agent/技能导航.md) |

每个角色的 CCF-A 文件夹按调用顺序排列。资源目录提供套件级快捷方式，具体分工以技能清单为准。共享工具可由多人调用，交付责任由 owner 指定。原始文件、脚本、快照和 MCP 配置留在原处。更新 Paper-Skill 后运行 刷新目录.ps1 可重新生成角色任务书、清单和链接。编辑角色分工请先修改 refresh.py 或原始四 Agent 模板，以免被刷新覆盖。

## 四角色循环

使用 $wth-research-loop 开启 Goal 模式。WORKSPACE = 【绝对路径】。TOPIC = 【可选研究主题，可省略】。调用四个 Agent，以 CCF-A 为核心，按 [并行循环](并行循环.md) 持续协作，文献调研全程 P0，按授权使用 AIHC。
