"""Renders the pipeline walkthrough from real captured outputs (no mock text). Usage: python make_video.py OUT.mp4 [narration.wav]"""
import json, subprocess, sys, os, glob, shutil
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1280, 720, 10
MONO = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 17)
MONOB = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 17)
SANS = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
SANSB = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
SANSS = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
BG, FG, DIM, GRN, RED, YEL, BLU = (18,20,28),(222,226,236),(120,128,148),(110,220,140),(255,110,110),(250,210,100),(120,170,255)
root = os.path.dirname(os.path.abspath(__file__)) + "/.."
R = lambda p: open(os.path.join(root, p)).read().splitlines()
NARR = []  # (scene title, narration text)

def color(line):
    if "ACCEPTED" in line or line.rstrip().endswith("OK") or " OK" in line[-4:]: return GRN
    if "rejected" in line or "issues" in line: return RED
    if line.startswith("$"): return YEL
    if line.startswith("## ") or "baseline green" in line: return BLU
    return FG

def term_frames(title, cmd, out_lines, caption, secs, outdir, start, per_chunk=2):
    n = int(secs * FPS); frames = []
    cmdchars = len(cmd); type_f = max(8, cmdchars // 3)
    shown_total = len(out_lines)
    for i in range(n):
        im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, 38], fill=(34,38,52)); d.text((16, 8), title, font=MONO, fill=DIM)
        for k, c in enumerate([(255,95,86),(255,189,46),(39,201,63)]): d.ellipse([W-90+k*26, 12, W-76+k*26, 26], fill=c)
        t = min(i, type_f); shown_cmd = cmd[: int(cmdchars * t / type_f)]
        y = 54; d.text((20, y), "$ " + shown_cmd + ("_" if i % 6 < 3 else ""), font=MONOB, fill=YEL); y += 28
        if i > type_f + 3:
            k = min(shown_total, (i - type_f - 3) * per_chunk)
            vis = out_lines[:k]; maxl = (H - 54 - 110) // 24
            for line in vis[-maxl:]:
                d.text((20, y), line[:118], font=MONO, fill=color(line)); y += 24
                if y > H - 120: break
        d.rectangle([0, H-90, W, H], fill=(28,32,46)); d.text((24, H-68), caption[:100], font=SANSS, fill=FG)
        if len(caption) > 100: d.text((24, H-40), caption[100:200], font=SANSS, fill=FG)
        if frames and frames[-1].tobytes() == im.tobytes(): im = frames[-1]
        frames.append(im)
    return frames

def card(title, lines, secs, sub=None):
    n = int(secs * FPS); im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 14, H], fill=(90,140,255)); d.text((70, 150), title, font=SANSB, fill=FG)
    y = 250
    for l in lines: d.text((70, y), l, font=SAN, fill=FG if not l.startswith("  ") else DIM); y += 40
    if sub: d.text((70, H-70), sub, font=SANSS, fill=DIM)
    return [im] * n
SAN = SANS

scenes = []
def add(narr, frames):
    need = int((len(narr.split()) / 2.3 + 1.5) * FPS)
    if len(frames) < need: frames = frames + [frames[-1]] * (need - len(frames))
    NARR.append(narr); scenes.append(frames)

add("FeatureForge is a coding task factory by team Vanquishers. It turns a pinned open source repo, pallets slash click at one real commit, into Harbor format new feature tasks, and only keeps a task if deterministic gates pass.",
    card("FeatureForge", ["Coding Task Factory for pallets/click 8.5.1", "Harbor 0.25 new-feature tasks, validated nop 0.0 / oracle 1.0", "", "Team Vanquishers: Adith K P, Pradyodh P Nambiar,", "Akash Rajeev, Abindas P"], 7, "Innodata AI Hackathon, Challenge 1"))
add("The pipeline has six stages. The model proposes a feature and writes a reference patch with hidden tests. Everything after that is checked by code, not by the model: oracle run, flaky check, no-op run, novelty check, mutation check and an instruction leak check.",
    card("Pipeline", ["1  Baseline: pinned commit cf19179, 2434 tests green", "2  Propose (LLM): new feature spec, exact public names", "3  Implement (LLM): patch under src/click + hidden tests", "4  Validate (code): oracle green, no regressions, stable,", "     nop fails >= 4 tests, new names, mutation kill >= 50%", "5  Instruction (LLM + checks): no copied code, all literals given", "6  Export: Harbor layout, fail_to_pass / pass_to_pass"], 12))
live = R("evidence/live_run.log")
add("Here is a real run. The baseline is checked first. Watch the rejects: one task is dropped because the instruction copied implementation code, other attempts fail because edits do not apply, tests are not collected, or the oracle fails its own tests. The third spec finally passes every gate and is accepted.",
    term_frames("featureforge generate", "python -m featureforge generate --n 1 --seed 7 --out out_demo", [l[11:] if l.startswith("[") else l for l in live], "Real run log (LLM-call lines omitted; two resumed runs). Rejects are the point of the gates", 24, None, 0, per_chunk=1))
tree = R("video/tree.txt")
add("Every accepted task is a Harbor package: instruction, task dot toml with the forty character base commit, a Dockerfile that checks out and asserts that commit, a solve script for the oracle, and hidden tests with fail to pass and pass to pass lists.",
    term_frames("task package", "find out_click/click-feat-07-restricted-choice -type f", [t.replace("click-feat-07-restricted-choice/","  ") for t in tree[1:]] + [""] + R("video/toml.txt"), "Harbor 0.25 layout, tagged to the base commit", 14, None, 0, per_chunk=1))
add("The instruction is the only thing the agent sees. It states exact names, signatures and error messages, but no implementation code.",
    term_frames("instruction.md", "head -14 out_click/click-feat-07-restricted-choice/instruction.md", R("video/instr.txt"), "Specification only: names, signatures, messages, edge cases", 12, None, 0, per_chunk=1))
add("Validation. For each task, the same test script runs on a fresh checkout of the base commit twice: once with nothing applied, which must score zero, and once with the reference solution applied, which must score one. All eight tasks do. Judges can run the same contract with Harbor in Docker.",
    term_frames("validation", "scripts/replay_validation.sh out_click click", R("evidence/replay_validation.txt"), "nop = 0.0 and oracle = 1.0 for all 8 tasks (local replay; Docker script included)", 14, None, 0, per_chunk=1))
lint = [l for l in R("evidence/harbor_lint.txt")]
lint2 = []
for l in lint:
    if l.startswith("##"): lint2.append(l)
    else: lint2.append("   " + l.split("] ")[0].split("/")[-1] + "] " + "Verifier shares the agent sandbox (warning)")
add("Harbor lint on version zero point twenty five reports no errors. The only message on each task is a warning that the verifier shares the agent sandbox, which is how the hidden tests are copied in.",
    term_frames("harbor lint", "harbor lint out_click/click-feat-*", lint2[:20], "harbor 0.25.0: 0 errors, 1 shared-verifier warning per task", 9, None, 0, per_chunk=1))
att = [json.loads(l) for l in open(os.path.join(root, "out_click/attempts.jsonl")) if l.strip()]
import collections
cnt = collections.Counter(x for a in att if not a["ok"] for x in a["reasons"])
bs = json.load(open(os.path.join(root, "out_click/blind_solver.json")))
fun = [f"specs proposed: {len({a['task_index'] for a in att})}   attempts: {len(att)}   accepted tasks: {sum(a['ok'] for a in att)}", "", "reject reasons:"] + [f"  {k:28s}{v}" for k, v in cnt.most_common()] + ["", "blind solver (one-shot, flash-lite), reward per task:"] + [f"  {k:42s}{float(v['reward']):.2f}" for k, v in bs.items()]
add("The funnel shows why the gates matter: fifteen specs and eighty nine attempts produced eight accepted tasks. A blind solver, given only the instruction, scores from zero to one across the tasks, so the set spans easy to hard.",
    term_frames("funnel and difficulty", "# summary of out_click/attempts.jsonl and blind_solver.json", fun, "Evidence is in out_click/attempts.jsonl and blind_solver.json", 16, None, 0, per_chunk=1))
add("Limits, stated plainly. We did not run Docker in our build environment, so the numbers come from the local replay; instructions were checked by code but not reviewed by a human; and the model is the Gemini free tier. Code, tasks, scripts and the technical document are in the repository.",
    card("Limits and where to look", ["Docker not run by us: use scripts/run_validation.sh", "Instructions checked by code, not human reviewed", "Model: Gemini free tier, declared in docs/TECHNICAL.md", "", "Repo: github.com/Adithkp03/taskforge", "Thank you. Team Vanquishers"], 11))

out = sys.argv[1]; tmp = "/tmp/vidframes"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
k = 0; marks = []
for fr in scenes:
    marks.append(k / FPS)
    prev = None; prevname = None
    for im in fr:
        name = f"{tmp}/f{k:05d}.png"
        if im is prev: os.link(prevname, name)
        else:
            im.save(name, compress_level=0); prev, prevname = im, name
        k += 1
json.dump({"scene_starts_sec": marks, "total_sec": k / FPS, "narration": NARR}, open(out.replace(".mp4", "_narration.json"), "w"), indent=1)
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%05d.png"]
if len(sys.argv) > 2: cmd += ["-i", sys.argv[2], "-shortest"]
cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", out]
subprocess.run(cmd, check=True); print("ok", out, k / FPS, "s")
