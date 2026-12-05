import json, glob, collections, sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from lxml import etree
root = "/home/sandbox/tf2/"
C = lambda h: RGBColor.from_string(h)
BG, INK, INK2, LINE = "F6F3EE", "1B2030", "5A6072", "DAD5CC"
BLUE, TEAL, RED, AMB, NAVY, WHITE = "2F5BFF", "1F9D8A", "D94452", "E8A317", "151B2E", "FFFFFF"
F, FM = "Arial", "Courier New"
prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]
tasks = []
blind = json.load(open(root + "out_click/blind_solver.json"))
for t in sorted(glob.glob(root + "out_click/click-feat-*")):
    m = json.load(open(t + "/task_meta.json")); n = t.split("/")[-1]
    tasks.append(dict(name=n, f2p=len(m["f2p"]) if isinstance(m["f2p"], list) else m["f2p"], mu=m["mutation"], lines=m["added_lines"], blind=float(blind[n]["reward"]), title=m["title"]))
att = [json.loads(l) for l in open(root + "out_click/attempts.jsonl") if l.strip()]
cnt = collections.Counter(x for a in att if not a["ok"] for x in a["reasons"])
NSPEC = len({a["task_index"] for a in att}); NATT = len(att); NOK = sum(a["ok"] for a in att)

def bg(s, color=BG):
    f = s.background.fill; f.solid(); f.fore_color.rgb = C(color)

def box(s, x, y, w, h, fill=WHITE, line=LINE, shape=MSO_SHAPE.RECTANGLE, lw=1.0, radius=None):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None: sh.fill.background()
    else: sh.fill.solid(); sh.fill.fore_color.rgb = C(fill)
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb = C(line); sh.line.width = Pt(lw)
    sh.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE: sh.adjustments[0] = radius
    return sh

def text(s, x, y, w, h, runs, size=16, color=INK, bold=False, align=PP_ALIGN.LEFT, font=F, anchor=MSO_ANCHOR.TOP, spacing=None, shape=None):
    tb = shape or s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.08); tf.margin_top = tf.margin_bottom = Inches(0.04)
    paras = runs if isinstance(runs, list) else [runs]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); para.alignment = align
        if spacing: para.space_after = Pt(spacing)
        segs = p if isinstance(p, list) else [p]
        for sg in segs:
            if isinstance(sg, str): sg = dict(t=sg)
            r = para.add_run(); r.text = sg["t"]; r.font.name = sg.get("font", font); r.font.size = Pt(sg.get("size", size))
            r.font.bold = sg.get("bold", bold); r.font.color.rgb = C(sg.get("color", color))
    return tb

def arrow(s, x1, y1, x2, y2, color=INK2, w=2.0, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = C(color); c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    te = etree.SubElement(ln, qn("a:tailEnd")); te.set("type", "triangle"); te.set("w", "med"); te.set("len", "med")
    if dash:
        pd = etree.SubElement(ln, qn("a:prstDash")); pd.set("val", "dash"); ln.remove(pd); ln.insert(1, pd)
    return c

def header(s, n, title, kicker):
    bg(s); box(s, 0, 0, 0.18, 7.5, BLUE, None)
    text(s, 0.55, 0.28, 9, 0.3, kicker.upper(), 13, BLUE, True)
    text(s, 0.55, 0.55, 12.2, 0.8, title, 34, INK, True)
    text(s, 0.55, 7.08, 9, 0.3, "FeatureForge  |  Team Vanquishers  |  Innodata AI Hackathon, Challenge 1", 11, INK2)
    text(s, 12.1, 7.08, 0.8, 0.3, str(n), 11, INK2, align=PP_ALIGN.RIGHT)

# ---------------- 1 cover
s = prs.slides.add_slide(blank); bg(s, NAVY)
box(s, 0, 0, 0.35, 7.5, BLUE, None)
text(s, 0.9, 0.7, 9, 0.4, "INNODATA AI HACKATHON  |  CHALLENGE 1  |  CODING TASK FACTORY", 14, "9DB2FF", True)
text(s, 0.9, 1.5, 11, 1.4, "FeatureForge", 80, WHITE, True)
text(s, 0.9, 2.95, 11.2, 1.2, "A pipeline that turns a pinned open-source repo into validated Harbor feature-development tasks. The model proposes, code decides.", 26, "D5DBF0")
stats = [("8", "Harbor feature tasks"), ("0.0 / 1.0", "nop / oracle on every task"), ("2,434", "baseline tests, all green"), ("cf19179", "pallets/click 8.5.1 commit")]
for i, (a, b) in enumerate(stats):
    x = 0.9 + i * 3.0; box(s, x, 4.65, 2.8, 1.35, "1F2742", "34406A", MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    text(s, x + 0.1, 4.72, 2.6, 0.7, a, 32, "FFFFFF", True); text(s, x + 0.1, 5.4, 2.6, 0.6, b, 15, "AFB9DC")
text(s, 0.9, 6.45, 12, 0.5, "Team Vanquishers:  Adith K P  |  Pradyodh P Nambiar  |  Akash Rajeev  |  Abindas P", 18, WHITE, True)

# ---------------- 2 problem + approach
s = prs.slides.add_slide(blank); header(s, 2, "Real commit, real tests, real feature work", "Problem and approach")
box(s, 0.55, 1.5, 5.7, 5.3, WHITE, LINE)
text(s, 0.75, 1.6, 5.3, 0.5, "What the challenge asks", 22, INK, True)
req = ["New-feature tasks only, never bug fixes", "Start from a real, unmodified commit where every test passes", "One allowed repo: pallets/click, colinhacks/zod or jsoncpp", "Harbor 0.25 package: instruction, solution, tests, Dockerfile, task.toml with a 40-char base_commit", "nop must score 0.0, oracle 1.0 in Docker", "5 distinct tasks from one repo, with evidence, technical doc and a pipeline video"]
text(s, 0.75, 2.2, 5.35, 4.5, [[dict(t="\u25A0  ", color=BLUE, size=12), dict(t=r)] for r in req], 17, INK, spacing=9)
cards = [("LLM proposes, code decides", "Gemini designs the feature, patch and hidden tests. Every accept or reject decision is made by deterministic checks.", BLUE),
         ("Real baseline", "pallets/click 8.5.1 at cf19179e8e2f. The repo is never edited; 2,434 tests are verified green first.", TEAL),
         ("Tests that bite", "New tests must fail on the base commit and pass with the patch, and must kill the mutants of that patch.", AMB),
         ("Instructions without leaks", "Checks reject an instruction that copies implementation lines or omits a name or message the tests assert.", RED)]
for i, (t, d, c) in enumerate(cards):
    y = 1.5 + i * 1.33; box(s, 6.55, y, 6.25, 1.2, WHITE, LINE); box(s, 6.55, y, 0.12, 1.2, c, None)
    text(s, 6.8, y + 0.05, 5.9, 0.4, t, 19, INK, True); text(s, 6.8, y + 0.45, 5.9, 0.75, d, 15, INK2)

# ---------------- 3 architecture
s = prs.slides.add_slide(blank); header(s, 3, "Six stages: the model proposes, code gates decide", "System design")
stages = [("pallets/click", "8.5.1 @ cf19179\n2,434 tests", NAVY, WHITE), ("1  Baseline", "clone, verify hash,\nrun suite, API\ninventory", WHITE, INK), ("2  Propose", "LLM: feature spec,\nexact new names,\n4-8 behaviours", "E3EAFF", INK),
          ("3  Implement", "LLM: patch in\nsrc/click + hidden\ntests", "E3EAFF", INK), ("4  Validate", "code only: oracle,\nflaky, nop, novelty,\nmutation", "DDF3EE", INK), ("5  Instruction", "LLM drafts, code\nchecks for leaks and\nmissing literals", "E3EAFF", INK), ("6  Export", "Harbor layout,\nf2p / p2p lists,\nDockerfile, toml", WHITE, INK)]
x0, bw, gap = 0.45, 1.62, 0.2
for i, (t, d, fill, fc) in enumerate(stages):
    x = x0 + i * (bw + gap); sh = box(s, x, 1.8, bw, 2.1, fill, "9AA3BC" if fill == WHITE else None, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.07)
    text(s, x, 1.82, bw, 0.55, t, 16, fc, True, PP_ALIGN.CENTER)
    text(s, x, 2.4, bw, 1.45, d.split("\n"), 13, fc if fc == WHITE else INK2, align=PP_ALIGN.CENTER)
    if i < len(stages) - 1: arrow(s, x + bw + 0.01, 2.82, x + bw + gap - 0.01, 2.82, INK, 2.2)
box(s, 0.55, 1.5, 0.18, 0.18, "E3EAFF", None); text(s, 0.75, 1.43, 2, 0.3, "LLM stage", 12, BLUE, True); box(s, 2.0, 1.5, 0.18, 0.18, "DDF3EE", None); text(s, 2.2, 1.43, 3, 0.3, "deterministic code gate", 12, TEAL, True)
# feedback loop 4 -> 3
fx3 = x0 + 3 * (bw + gap) + bw / 2; fx4 = x0 + 4 * (bw + gap) + bw / 2
arrow(s, fx4, 3.9, fx4, 4.3, RED, 2.0); arrow(s, fx4, 4.3, fx3, 4.3, RED, 2.0); arrow(s, fx3, 4.3, fx3, 3.92, RED, 2.0)
text(s, fx3 - 0.3, 4.4, 6.5, 0.6, [[dict(t="rejected: reason + test log go back to the model", bold=True, color=RED)], "up to 5 refinement rounds, then a new spec"], 13, INK2)
# bottom panels
panels = [("Validate gates (stage 4)", ["Oracle: full suite green, 0 regressions", "Flaky: two runs give identical results", "Nop: >= 4 new tests fail on base commit", "Novelty: new names absent upstream", "Mutation: >= 50% of mutants killed"], TEAL),
          ("Models and tools", ["Gemini free tier, no billing:", "gemini-3.5-flash-lite, then", "gemini-flash-lite-latest, 3.1-flash-lite", "Python 3.12, pytest 8.4.1, git", "Harbor 0.25.0 lint and run"], BLUE),
          ("Judge-side validation", ["scripts/run_validation.sh:", "harbor run -a nop  ->  0.0", "harbor run -a oracle  ->  1.0", "in Docker, per task, with lint", "No-Docker replay also included"], AMB)]
for i, (t, ls, c) in enumerate(panels):
    x = 0.45 + i * 4.2; box(s, x, 5.0, 4.0, 1.95, WHITE, LINE); box(s, x, 5.0, 4.0, 0.08, c, None)
    text(s, x + 0.1, 5.1, 3.8, 0.4, t, 16, INK, True); text(s, x + 0.1, 5.48, 3.85, 1.5, ls, 13, INK2)

# ---------------- 4 funnel
s = prs.slides.add_slide(blank); header(s, 4, f"The gates are real: {NATT} attempts in, {NOK} tasks out", "Validation funnel")
fun = [(f"{NSPEC}", "feature specs proposed", "DDE4FF", 6.3), (f"{NATT}", "implementation attempts", "C6D3FF", 5.0), (f"{NOK}", "accepted tasks", TEAL, 3.4)]
for i, (a, b, c, w) in enumerate(fun):
    y = 1.55 + i * 1.5; x = 0.55 + (6.3 - w) / 2
    box(s, x, y, w, 1.3, c, None, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    text(s, x, y + 0.08, w, 0.7, a, 38, WHITE if c == TEAL else INK, True, PP_ALIGN.CENTER); text(s, x, y + 0.78, w, 0.45, b, 16, WHITE if c == TEAL else INK2, align=PP_ALIGN.CENTER)
text(s, 0.55, 6.1, 6.3, 0.9, "A spec is retried until it passes or its refinement budget runs out. Every attempt, with its reject reason, is logged in out_click/attempts.jsonl.", 14, INK2)
names = {"oracle_fails_own_tests": "Oracle fails own tests", "no_new_tests_collected": "No new tests collected", "edit_failed": "Edits did not apply", "weak_tests": "Weak tests (mutation)", "too_small": "Patch too small", "name_exists_upstream": "Name already in click", "tests_syntax": "Test syntax error", "regression": "Regression in suite", "exception": "Exception"}
cd = CategoryChartData(); items = cnt.most_common(); cd.categories = [names.get(k, k) for k, _ in items][::-1]; cd.add_series("Rejected attempts", [v for _, v in items][::-1])
box(s, 7.1, 1.5, 5.75, 5.4, WHITE, LINE)
text(s, 7.25, 1.55, 5.4, 0.4, f"Why attempts were rejected ({NATT - NOK} rejects)", 18, INK, True)
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(7.2), Inches(2.0), Inches(5.55), Inches(4.8), cd); ch = gf.chart
ch.has_legend = False; ch.has_title = False; pl = ch.plots[0]; pl.gap_width = 45; pl.has_data_labels = True
pl.data_labels.font.size = Pt(14); pl.data_labels.font.bold = True; pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
ser = pl.series[0]; ser.format.fill.solid(); ser.format.fill.fore_color.rgb = C(BLUE)
ch.category_axis.tick_labels.font.size = Pt(13); ch.value_axis.visible = False; ch.value_axis.has_major_gridlines = False
ch.category_axis.format.line.color.rgb = C(LINE)

# ---------------- 5 package structure
s = prs.slides.add_slide(blank); header(s, 5, "Every task is a self-contained Harbor 0.25 package", "Deliverable format")
box(s, 0.55, 1.5, 6.2, 5.35, NAVY, None)
tree = ["click-feat-07-restricted-choice/", "  instruction.md", "  task.toml", "  environment/", "    Dockerfile", "  solution/", "    solve.sh", "    solution.patch", "  tests/", "    test.sh", "    test_tf_restricted_choice.py", "    fail_to_pass.json", "    pass_to_pass.json", "    grade.py, tf_plugin.py", "  task_meta.json"]
text(s, 0.75, 1.62, 5.9, 5.1, [[dict(t=l, color="9DE2C8" if l.endswith("/") else "E6EAF7")] for l in tree], 17, font=FM, spacing=3)
notes = [("instruction.md", "What the agent sees: exact names, signatures, messages. No implementation code.", BLUE), ("task.toml", 'schema 1.4, base_commit = "cf19179e8e2f...b6fb1" (40 chars), repository, authors.', TEAL),
         ("environment/Dockerfile", "python:3.12, clones click, checks out the commit and asserts the hash.", AMB), ("solution/", "solve.sh applies solution.patch: the oracle, edits src/click only.", RED),
         ("tests/", "Hidden tests, 6 fail_to_pass and 2,434 pass_to_pass for this task. Reward is 1.0 only if all f2p pass and no p2p breaks.", BLUE)]
for i, (t, d, c) in enumerate(notes):
    y = 1.5 + i * 1.08; box(s, 7.0, y, 5.85, 0.98, WHITE, LINE); box(s, 7.0, y, 0.1, 0.98, c, None)
    text(s, 7.2, y + 0.03, 5.6, 0.35, t, 16, INK, True, font=FM); text(s, 7.2, y + 0.38, 5.6, 0.6, d, 13.5, INK2)

# ---------------- 6 results table
s = prs.slides.add_slide(blank); header(s, 6, "Validation: nop 0.0 and oracle 1.0 on all eight tasks", "Evidence")
rows = [["Task", "f2p", "p2p", "Patch lines", "Mutants killed", "nop", "oracle", "Blind solver"]]
for t in tasks:
    mu = t["mu"]; rows.append([t["name"].replace("click-feat-", ""), str(t["f2p"]), "2434", str(t["lines"]), f"{mu['killed']} / {mu['tried']}", "0.0", "1.0", f"{t['blind']:.2f}"])
tb = s.shapes.add_table(len(rows), 8, Inches(0.55), Inches(1.45), Inches(12.3), Inches(4.4)).table
cw = [4.3, 0.8, 0.9, 1.4, 1.7, 0.8, 0.9, 1.5]
for j, w in enumerate(cw): tb.columns[j].width = Inches(w)
for i, r in enumerate(rows):
    tb.rows[i].height = Inches(0.48)
    for j, v in enumerate(r):
        c = tb.cell(i, j); c.text = ""; p = c.text_frame.paragraphs[0]; run = p.add_run(); run.text = v; run.font.name = FM if j == 0 and i else F
        run.font.size = Pt(15 if i else 14); run.font.bold = (i == 0); c.vertical_anchor = MSO_ANCHOR.MIDDLE; p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
        c.fill.solid(); c.fill.fore_color.rgb = C(NAVY if i == 0 else ("FFFFFF" if i % 2 else "F0EDE7"))
        run.font.color.rgb = C(WHITE if i == 0 else (TEAL if j in (5, 6) else INK))
        if i and j in (5, 6): run.font.bold = True
text(s, 0.55, 6.0, 12.3, 1.0, [[dict(t="f2p / p2p: ", bold=True), dict(t="tests that must flip from fail to pass / keep passing. "), dict(t="nop, oracle: ", bold=True), dict(t="local replay of the Harbor contract with each task's own test.sh and solve.sh on a fresh checkout (scripts/replay_validation.sh). "), dict(t="Blind solver: ", bold=True), dict(t="one-shot Gemini flash-lite from the instruction only, as a difficulty signal. harbor lint 0.25.0: no errors, one shared-verifier warning per task.")]], 13.5, INK2)

# ---------------- 7 worked example
s = prs.slides.add_slide(blank); header(s, 7, "Worked example: RestrictedChoice parameter type", "Task click-feat-07")
box(s, 0.55, 1.5, 4.0, 5.35, WHITE, LINE); text(s, 0.7, 1.55, 3.7, 0.4, "1  Spec (from the model)", 18, BLUE, True)
text(s, 0.7, 2.0, 3.75, 4.8, ["New ParamType in src/click/types.py", "Case-sensitive by default; case_sensitive=False matches any case and returns the canonical choice", "Close-match suggestion in the error message", "Choices may be a callable, evaluated at runtime", "Metavar and help list the choices"], 15, INK, spacing=8)
arrow(s, 4.6, 4.1, 4.85, 4.1, INK, 2.2)
box(s, 4.9, 1.5, 3.9, 5.35, WHITE, LINE); text(s, 5.05, 1.55, 3.6, 0.4, "2  Hidden tests (fail first)", 18, TEAL, True)
tn = ["case_insensitive", "cli_validation", "default_case_sensitive", "dynamic", "metavar_and_help", "suggestion"]
text(s, 5.05, 2.0, 3.65, 3.0, [[dict(t="\u2717 ", color=RED, bold=True), dict(t=n, font=FM, size=13)] for n in tn], 12, INK, spacing=4)
text(s, 5.05, 4.4, 3.65, 2.4, ["6 of 6 fail on the base commit, so 6 fail_to_pass.", "2,434 existing tests stay green.", "Mutation check: 6 of 8 mutants of the patch killed."], 15, INK2, spacing=6)
arrow(s, 8.85, 4.1, 9.1, 4.1, INK, 2.2)
box(s, 9.15, 1.5, 3.7, 5.35, WHITE, LINE); text(s, 9.3, 1.55, 3.4, 0.4, "3  Reference patch", 18, AMB, True)
text(s, 9.3, 2.0, 3.45, 2.2, [[dict(t="+106", size=40, bold=True, color=TEAL), dict(t="  lines", size=18, color=INK2)], [dict(t="src/click/types.py", font=FM, size=14)], [dict(t="src/click/__init__.py", font=FM, size=14)]], 15, INK, spacing=4)
text(s, 9.3, 4.1, 3.45, 2.7, [[dict(t="nop  ", bold=True), dict(t="0.0", bold=True, color=RED), dict(t="   (0 of 6 f2p)")], [dict(t="oracle  ", bold=True), dict(t="1.0", bold=True, color=TEAL), dict(t="   (6 of 6 f2p, 0 p2p broken)")], "Blind solver reward: 1.00"], 15, INK, spacing=8)

# ---------------- 8 limits / run it / thanks
s = prs.slides.add_slide(blank); header(s, 8, "Run it yourself, and our honest limits", "Reproduce and honest gaps")
box(s, 0.55, 1.5, 6.2, 3.1, NAVY, None); text(s, 0.75, 1.55, 5.8, 0.4, "Judges: validate in Docker", 18, "9DB2FF", True)
text(s, 0.75, 2.0, 5.9, 2.6, [[dict(t="pip install 'harbor==0.25.*'", font=FM, color="9DE2C8")], [dict(t="scripts/run_validation.sh out_click", font=FM, color="9DE2C8")], [dict(t="# lint, then harbor run -a nop / -a oracle for each task", font=FM, color="AFB9DC", size=12.5)], [dict(t="No Docker? scripts/replay_validation.sh out_click click", font=FM, color="E6EAF7", size=13.5)]], 15, WHITE, spacing=9)
box(s, 0.55, 4.8, 6.2, 2.05, WHITE, LINE); text(s, 0.75, 4.85, 5.8, 0.4, "Where everything is", 18, INK, True)
text(s, 0.75, 5.3, 5.9, 1.55, ["Repo: github.com/Adithkp03/taskforge", "Tasks: out_click/   Evidence: evidence/", "Technical doc: docs/TECHNICAL.md", "Walkthrough video: submitted with the package"], 14.5, INK2, spacing=4)
lims = [("Docker was not run by us", "Our sandbox had none. nop/oracle numbers come from the local replay of the same scripts. Please run run_validation.sh."), ("No human review of instructions", "Checked by code for names, literals and copied lines. Blind-solver 0.0 on tasks 04 and 06 may mean hard or under-specified."), ("Organizer task.toml template unseen", "task.toml follows Harbor 0.25 schema 1.4 and lints; author_email is a placeholder."), ("Weaker tests on 01, 02, 07", "Mutation kill ratio 0.5 to 0.75, above the 0.5 gate but below the others."), ("Free-tier model, nondeterministic", "A rerun produces different features. Models are declared in the technical doc.")]
for i, (t, d) in enumerate(lims):
    y = 1.5 + i * 1.08; box(s, 7.0, y, 5.85, 0.98, WHITE, LINE); box(s, 7.0, y, 0.1, 0.98, RED if i < 2 else AMB, None)
    text(s, 7.2, y + 0.02, 5.6, 0.35, t, 15.5, INK, True); text(s, 7.2, y + 0.36, 5.6, 0.62, d, 12.5, INK2)
prs.save(sys.argv[1]); print("saved")
