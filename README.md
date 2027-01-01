# WTH-Research-Loop

[English](README.en.md) · [启动指令](Instruction) · [示例代码](demo.py) · [MIT](LICENSE)

让四个 Agent 围绕同一个研究问题协作。文献组根据失败案例补查论文，实验组比较方法，写作组检查哪些结论有数据支持，总控复核后决定下一轮。研究过程保存在项目目录，换会话也能接着做。

![四角色科研协作架构](WTH-Research-Loop.png)

## 一分钟体验看板

需要 Python 3.10+，使用支持硬链接的本地文件系统。无需 API Key、GPU 或外部技能。

    git clone https://github.com/MAX-7237/WTH-Research-Loop.git
    cd WTH-Research-Loop
    python -X utf8 demo.py

打开终端输出的 HTML 文件。示例用四个角色演示一次完整交接、一次答复核验和第二轮立项。示例数据仅用于展示流程。脚本不调用模型，不会提交云任务。

## 在 Codex 中使用

将仓库放到 ~/.codex/skills/WTH-Research-Loop，打开新的 Codex 会话，复制 [Instruction](Instruction)，填写独立工作区的绝对路径。也可以让宿主直接读取 [SKILL.md](SKILL.md)。总控占一个角色，另需三个子 Agent 并发位。工作区脚本负责记录与校验，调度和持续运行依赖宿主。

项目以 CCF-A 为主流程。完整模式需自行安装对应的 ccf-skill。技能清单中的 Codex/ 指向 ~/.codex/skills/。没有外部技能时可按内置任务书运行基础模式。第三方技能、模型和数据遵循各自许可。

默认只使用 CPU。云队列需要单独配置授权和提交工具，详见 [算力选项](算力选项.md)。不要把工作区、云配置或凭据提交到 Git。共享工作区仅供可信协作者使用，角色校验不提供身份认证。

## 测试与维护

运行 python -X utf8 test_workspace.py 测试交接、退回、资源配置与看板。维护者脚本 refresh.py 和 刷新目录.ps1 依赖另行准备的 Paper-Skill 本地目录，普通使用无需运行。重建索引后请检查本机路径。重绘架构图需要 Pillow 和 Windows 微软雅黑字体。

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

若当前会话未发现技能，直接要求读取并执行 ~/.codex/skills/WTH-Research-Loop/SKILL.md，附上同样的任务和路径。

[总控流程](SKILL.md) · [共同规则](共同规则.md) · [分工总表](分工总表.csv)

| 角色 | 主责 | 可用技能 |
|---|---|---|
| [科研总控与审稿-Agent](科研总控与审稿-Agent/任务.md) | 总控、决策、独立审查 | [导航](科研总控与审稿-Agent/技能导航.md) |
| [文献调研与创新-Agent](文献调研与创新-Agent/任务.md) | 文献、创新、方法 | [导航](文献调研与创新-Agent/技能导航.md) |
| [实验设计与工程-Agent](实验设计与工程-Agent/任务.md) | 实验、代码、算力 | [导航](实验设计与工程-Agent/技能导航.md) |
| [论文写作与绘图-Agent](论文写作与绘图-Agent/任务.md) | 稿件、图表、编译 | [导航](论文写作与绘图-Agent/技能导航.md) |

