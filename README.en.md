# WTH Research Loop

[中文版](README.md) · [MIT](LICENSE)

Coordinate a research lead, literature reviewer, experimenter and paper author through a shared directory. Each round preserves its decisions and evidence. A local HTML dashboard summarizes the research question, progress and results.

![WTH Research Loop](WTH-Research-Loop.png)

## Try it locally

Use Python 3.10+ on a filesystem with hard links. No external packages or accounts are required for the demo.

    git clone https://github.com/MAX-7237/WTH-Research-Loop.git
    cd WTH-Research-Loop
    python -X utf8 demo.py
    python -X utf8 test_workspace.py

Open the printed HTML path. Each demo creates a fresh folder with synthetic records. The workflow documents and dashboard are in Chinese.

For live use, install the repository under ~/.codex/skills/WTH-Research-Loop and give your agent the [launch prompt](Instruction) with a separate absolute workspace path. Your host runs the agents. The CLI records handoffs and reviews. It does not start a background service or submit cloud jobs. External CCF-A skills are optional for basic use and are distributed separately under their own licenses.

Use trusted workspaces only. Role names are not authentication. Keep credentials, private datasets and run outputs outside the repository.
