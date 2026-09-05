#!/usr/bin/env python3
"""Generate the Kubernetes for Beginners Lesson Plan (LP) DOCX in the Tertiary house format.

Cover page + Document Version Control Record + auto TOC + Arial 11pt body +
colour-coded 3-day schedule tables (9:00am-6:00pm, 8 training hours/day, 1h
lunch, tea within, final assessment Day 3 4:00pm). Topics/labs come from
course_data + the domain data files so the LP stays aligned with the deck,
guide and labs.
"""
import os, sys
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import course_data as C
from data_domain1 import DOMAIN1; from data_domain2 import DOMAIN2
from data_domain3 import DOMAIN3; from data_domain4 import DOMAIN4
from data_domain5 import DOMAIN5
ACT=DOMAIN1+DOMAIN2+DOMAIN3+DOMAIN4+DOMAIN5
import prodoc
def _find_repo(start):
    env=os.environ.get("COURSE_REPO")
    if env and os.path.isdir(env): return env
    d=start
    for _ in range(8):
        d=os.path.dirname(d)
        if os.path.isdir(os.path.join(d,"courseware")) and os.path.isdir(os.path.join(d,"labs")): return d
    return os.path.dirname(os.path.dirname(HERE))
REPO=_find_repo(HERE); ASSETS=os.path.join(os.path.dirname(HERE),"assets")

BRAND=RGBColor(0x1F,0x6F,0xEB); DARK=RGBColor(0x11,0x18,0x27); GREY=RGBColor(0x55,0x5B,0x66)
HEADER_FILL="1F6FEB"; TOPIC_FILL="E8F0FE"; BREAK_FILL="FFF4E5"; LUNCH_FILL="FDE9D9"; ASSESS_FILL="E8F7EE"

def lab_titles(nums):
    return "; ".join(f"Lab {a['num']}: {a['title']}" for a in ACT if a['num'] in nums)

# ------------------------------------------------ schedule (single source of truth for timing)
# (start, end, minutes, kind, activity_text)  kind: admin/topic/lab/break/lunch/assess/recap
SCHEDULE = {
 1: (C.DAY_THEMES[1], [
    ("9:30","10:00",30,"admin","Welcome, course introduction, ground rules, learning outcomes and mandatory digital attendance (AM)"),
    ("10:00","11:00",60,"topic","Topic 1 — Kubernetes Fundamentals and Architecture: why Kubernetes, VMs vs containers, the reconciliation loop, declarative vs imperative, control-plane and node components (concepts + demo)"),
    ("11:00","11:15",15,"break","Tea break"),
    ("11:15","13:30",135,"lab","Hands-on: "+lab_titles([1,2])),
    ("13:30","14:30",60,"lunch","Lunch break"),
    ("14:30","16:00",90,"topic","Topic 1 continued — workload resources (Pod, ReplicaSet, Deployment, StatefulSet, DaemonSet, Job/CronJob), labels and selectors, multi-container Pod patterns (concepts + demo)"),
    ("16:00","16:15",15,"break","Tea break"),
    ("16:15","18:15",120,"lab","Hands-on: "+lab_titles([3,4])),
    ("18:15","18:30",15,"recap","Day 1 recap, Q&A and PM digital attendance"),
 ]),
 2: (C.DAY_THEMES[2], [
    ("9:30","9:45",15,"recap","Day 1 recap and mandatory digital attendance (AM)"),
    ("9:45","11:00",75,"topic","Topic 2 — Container Orchestration and Kubernetes Operations: containers and the OCI standard, CRI runtimes, the Kubernetes network model, Services and Ingress (concepts + demo)"),
    ("11:00","11:15",15,"break","Tea break"),
    ("11:15","13:30",135,"lab","Hands-on: "+lab_titles([5,6])),
    ("13:30","14:30",60,"lunch","Lunch break"),
    ("14:30","16:00",90,"topic","Topic 2 continued — the 4C security model, RBAC, ServiceAccounts, Secrets, NetworkPolicy, securityContext, storage (PV/PVC/StorageClass/CSI) and service mesh (concepts + demo)"),
    ("16:00","16:15",15,"break","Tea break"),
    ("16:15","18:15",120,"lab","Hands-on: "+lab_titles([7,8,9])),
    ("18:15","18:30",15,"recap","Day 2 recap, Q&A and PM digital attendance"),
 ]),
 3: (C.DAY_THEMES[3], [
    ("9:30","9:45",15,"recap","Day 2 recap and mandatory digital attendance (AM)"),
    ("9:45","11:00",75,"topic","Topic 3 — Cloud Native Architecture and Scalability: autoscaling (HPA/VPA/Cluster Autoscaler), resilience patterns, serverless, open standards and CNCF governance (concepts). Hands-on: "+lab_titles([10])),
    ("11:00","11:15",15,"break","Tea break"),
    ("11:15","12:30",75,"lab","Hands-on: "+lab_titles([11])),
    ("12:30","13:30",60,"topic","Topic 4 — Kubernetes Monitoring and Observability: the three pillars, Prometheus and PromQL, the four golden signals, symptom-based alerting and cost management (concepts + demo)"),
    ("13:30","14:30",60,"lunch","Lunch break"),
    ("14:30","15:30",60,"lab","Hands-on: "+lab_titles([12,13])),
    ("15:30","15:45",15,"break","Tea break"),
    ("15:45","16:15",30,"lab","Topic 5 — Kubernetes Application Deployment and Management: rollouts and progressive delivery, Helm and Kustomize, GitOps and CI/CD (concepts). Hands-on: "+lab_titles([14,15,16])),
    ("16:15","16:30",15,"assess","Course recap and Briefing for Assessment"),
    ("16:30","17:30",60,"assess","Written Assessment (WA) — Short-Answer Questions (SAQ), 1 hour, open book"),
    ("17:30","18:30",60,"assess","Practical Performance (PP) — hands-on Kubernetes tasks, 1 hour, open book. Assessment digital attendance"),
 ]),
}

# ------------------------------------------------ build document
doc=Document()
normal=doc.styles["Normal"]; normal.font.name="Arial"; normal.font.size=Pt(11)
prodoc.style_headings(doc)

prodoc.add_cover_page(doc,"LESSON PLAN",C.TITLE,C.VERSION.lstrip("v"),
                      org_logo=os.path.join(ASSETS,"tertiary-infotech-logo.png"),
                      course_logo=None, course_code=C.COURSE_CODE)
prodoc.add_version_control(doc,[
 ("1.0","5 September 2026",
  f"Initial release — {C.TITLE} ({C.COURSE_CODE}) lesson plan covering all {len(ACT)} labs across five topics.",
  C.TRAINER),
 (C.VERSION.lstrip("v"),C.VERSION_DATE,
  "Revision following the courseware-qa audit: corrected the version-control record, replaced the lab troubleshooting guidance with Kubernetes triage, fixed slide and card text overflow, added slide numbers to the lesson plan, restarted step numbering per lab, and added a workflow figure to every lab.",
  C.TRAINER),
])
prodoc.add_toc(doc)

def H(text,level=1):
    h=doc.add_heading(text,level=level); return h

H("Course Information",1)
info=[("Course Title",C.TITLE),("WSQ Course Reference",C.COURSE_CODE),
      ("Training Provider",C.ORG+"  ("+C.UEN.replace('UEN: ','UEN ')+")"),
      ("Duration","3 days · 8 training hours per day (24 hours)"),
      ("Daily Timing","9:30 am – 6:30 pm (1-hour lunch; tea breaks within training time)"),
      ("Mode","Instructor-led, hands-on Kubernetes labs on a local minikube cluster"),
      ("Trainer",C.TRAINER)]
t=doc.add_table(rows=0,cols=2); t.style="Table Grid"
for k,v in info:
    c=t.add_row().cells; c[0].text=""; r=c[0].paragraphs[0].add_run(k); r.bold=True; r.font.size=Pt(10)
    prodoc._shade_cell(c[0],TOPIC_FILL)
    c[1].text=""; c[1].paragraphs[0].add_run(v).font.size=Pt(10)

H("Learning Outcomes",1)
doc.add_paragraph("On completion of this course, learners will be able to:")
for lo in C.LEARNING_OUTCOMES:
    p=doc.add_paragraph(style="List Bullet"); p.add_run(lo).font.size=Pt(10.5)

H("Assessment",1)
for a in [C.ASSESSMENT["written"],C.ASSESSMENT["practical"],
          "Format: Open Book — course slides, Learner Guide and approved materials only.",
          "Final assessment is conducted on Day 3 after the course recap and assessment briefing.",C.ASSESSMENT["note"]]:
    p=doc.add_paragraph(style="List Bullet"); p.add_run(a).font.size=Pt(10.5)

def set_cell(cell,text,bold=False,size=9.5,color=None,fill=None,align=None):
    cell.text=""; p=cell.paragraphs[0]
    if align: p.alignment=align
    r=p.add_run(text); r.bold=bold; r.font.size=Pt(size); r.font.name="Arial"
    if color: r.font.color.rgb=color
    if fill: prodoc._shade_cell(cell,fill)

KIND_FILL={"topic":TOPIC_FILL,"break":BREAK_FILL,"lunch":LUNCH_FILL,"assess":ASSESS_FILL,
           "admin":"F3F5F8","recap":"F3F5F8","lab":None}


# ---------------------------------------------- slide-number index (from the built deck)
def _slide_index():
    """Map each lab number and each topic to its slide range in the generated deck.
    Read from the .pptx itself so the LP can never cite a stale slide number."""
    import glob, re as _re
    idx = {"labs": {}, "topics": {}, "admin": {}}
    decks = sorted(glob.glob(os.path.join(REPO, "courseware", "*.pptx")))
    if not decks:
        return idx
    try:
        from pptx import Presentation as _P
        prs = _P(decks[-1])
    except Exception:
        return idx
    for i, sl in enumerate(prs.slides, 1):
        text = " ".join(sh.text_frame.text for sh in sl.shapes
                        if sh.has_text_frame and sh.text_frame.text.strip())
        m = _re.search(r"LAB (\d+)", text)
        if m:
            n = int(m.group(1)); lo, hi = idx["labs"].get(n, (i, i))
            idx["labs"][n] = (min(lo, i), max(hi, i))
        for t in C.TOPICS:
            if f"TOPIC {t['code']}" in text:
                lo, hi = idx["topics"].get(t["num"], (i, i))
                idx["topics"][t["num"]] = (min(lo, i), max(hi, i))
        for key, needle in (("briefing", "Briefing for Assessment"),
                            ("assessment", "FINAL ASSESSMENT"),
                            ("attendance", "Digital Attendance (Mandatory)")):
            if needle in text:
                idx["admin"].setdefault(key, i)
    return idx

SLIDE_IDX = _slide_index()

def _fmt_range(rng):
    lo, hi = rng
    return str(lo) if lo == hi else f"{lo}-{hi}"

def slides_for(text, kind):
    """Best-effort slide range for one schedule row, from the labs/topics it names."""
    import re as _re
    nums = sorted({int(n) for n in _re.findall(r"Lab (\d+)", text)})
    spans = [SLIDE_IDX["labs"][n] for n in nums if n in SLIDE_IDX["labs"]]
    if spans:
        return _fmt_range((min(s[0] for s in spans), max(s[1] for s in spans)))
    for t in C.TOPICS:
        if f"Topic {t['num']} " in text or t["title"] in text:
            if t["num"] in SLIDE_IDX["topics"]:
                return _fmt_range(SLIDE_IDX["topics"][t["num"]])
    if kind == "assess":
        if "Briefing" in text and "briefing" in SLIDE_IDX["admin"]:
            return str(SLIDE_IDX["admin"]["briefing"])
        if "assessment" in SLIDE_IDX["admin"]:
            return str(SLIDE_IDX["admin"]["assessment"])
    if kind == "admin":
        return "1-18"
    return "—"

H("Course Schedule",1)
for day,(theme,rows) in SCHEDULE.items():
    H(f"Day {day} — {theme}",2)
    tbl=doc.add_table(rows=0,cols=4); tbl.style="Table Grid"; tbl.alignment=WD_TABLE_ALIGNMENT.CENTER
    hdr=tbl.add_row().cells
    for i,htext in enumerate(["Time","Duration","Topic / Activity","Slides"]):
        set_cell(hdr[i],htext,bold=True,size=10,color=RGBColor(0xFF,0xFF,0xFF),fill=HEADER_FILL)
    training=0
    for start,end,mins,kind,text in rows:
        cells=tbl.add_row().cells; fill=KIND_FILL.get(kind)
        set_cell(cells[0],f"{start}–{end}",bold=(kind in ("topic","assess")),size=9.5,fill=fill)
        set_cell(cells[1],f"{mins} min",size=9.5,fill=fill)
        set_cell(cells[2],text,bold=(kind in ("topic","assess")),size=9.5,fill=fill)
        set_cell(cells[3],("—" if kind in ("break","lunch") else slides_for(text,kind)),size=9.5,fill=fill)
        if kind!="lunch": training+=mins
    # widths
    for row in tbl.rows:
        row.cells[0].width=Inches(1.05); row.cells[1].width=Inches(0.8)
        row.cells[2].width=Inches(4.15); row.cells[3].width=Inches(0.8)
    p=doc.add_paragraph(); r=p.add_run(f"Total training time: {training} minutes ({training//60} hours)."); r.italic=True; r.font.size=Pt(9.5); r.font.color.rgb=GREY
    assert training==480, f"Day {day} training minutes = {training}, expected 480"

H("Lab Reference (aligned to exam skill areas)",1)
tt=doc.add_table(rows=0,cols=3); tt.style="Table Grid"
hdr=tt.add_row().cells
for i,htext in enumerate(["Topic / Exam skill area","Weighting","Labs"]):
    set_cell(hdr[i],htext,bold=True,size=10,color=RGBColor(0xFF,0xFF,0xFF),fill=HEADER_FILL)
for tp in C.TOPICS:
    acts=[a for a in ACT if a["topic"]==tp["num"]]
    cells=tt.add_row().cells
    set_cell(cells[0],f"Topic {tp['code']}: {tp['title']}",bold=True,size=9.5,fill=TOPIC_FILL)
    set_cell(cells[1],tp["weighting"],size=9.5,fill=TOPIC_FILL)
    set_cell(cells[2],", ".join(f"Lab {a['num']}" for a in acts),size=9.5)

prodoc.add_page_numbers(doc)
prodoc.enable_update_fields(doc)
OUT=os.path.join(REPO,"courseware",f"LP-{C.SHORT_TITLE}.docx")
doc.save(OUT)
print("Saved",OUT)
