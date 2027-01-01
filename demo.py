"""Run a local, synthetic two-round research handoff with no cloud access."""
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(tempfile.mkdtemp(prefix="research-demo-", dir=Path.cwd()))
tool = Path(__file__).with_name("workspace.py")

def run(*args):
    return subprocess.check_output(
        [sys.executable, "-X", "utf8", str(tool), str(root), *args],
        encoding="utf8",
    )

def overview(folder, stage, summary):
    (folder / "研究概览.md").write_text(
        f"主题：示例 · 视频里的物体被挡住后还能找回吗？\n"
        f"问题：怎样减少跟踪器把别的物体认成原目标的次数？\n"
        f"阶段：{stage}\n进展：{summary}\n简报：{summary}\n"
        "Benchmark：演示用虚构数据，无真实评测。\n"
        "Baseline：固定模板｜只用首帧；更新模板｜随观测改变\n",
        encoding="utf8",
    )

def target():
    step, role, filename = run("status").split("下一步 ")[-1].strip().split(" ", 2)
    return step, role, Path(filename)

run("init", "--topic", "示例 · 视频目标跟踪")
overview(target()[2].parent, "已复核", "第一轮发现两组视频的遮挡时长不同。")
notes = ["比较两种跟踪方法。", "调研目标重现时的识别方法。", "保持测试视频一致。",
         "发现两组视频的遮挡时长不同。", "暂不写入优劣结论。", "下一轮使用配对视频。"]
for note in notes:
    step, role, path = target()
    path.write_text(note, encoding="utf8")
    if role == "exp":
        task = run("send", "--role", "lead", "--to", "exp", "--round", "1",
                   "--text", "两组视频是否可比？").split()[0]
        args = ["--round", "1", "--task", task]
        run("claim", "--role", "exp", *args)
        run("done", "--role", "exp", *args, "--file", str(path))
        run("accept", "--role", "lead", *args, "--text", "确认需要配对。")
    run("publish", "--round", "1", "--role", role, "--step", step, "--file", str(path))
run("next", "--round", "1", "--role", "lead")
overview(target()[2].parent, "设计配对实验", "第二轮将对同一批视频比较两种方法。")
print(run("dashboard").strip())
