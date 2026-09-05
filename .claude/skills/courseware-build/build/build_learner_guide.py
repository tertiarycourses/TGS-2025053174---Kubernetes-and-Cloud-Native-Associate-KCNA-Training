#!/usr/bin/env python3
"""Generate the Kubernetes for Beginners Learner Guide as BOTH a Markdown mirror (LG-*.md at repo
root) and a DOCX (courseware/LG-*.docx) from one source, so they never diverge.

House format: cover page, Document Version Control Record, auto TOC, Arial 11pt
body, one section per lab (Objective · Goal · What you'll build · Step-by-step
with commands · Test it), plus setup, exam-prep and glossary. All content is
driven by course_data + the domain data files, keeping the LG 100% aligned with
the slide deck, Lesson Plan and labs.
"""
import os, sys
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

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

# ---------------- block DSL (single content stream → MD + DOCX) ----------------
B=[]
def h1(t): B.append(("h1",t))
def h2(t): B.append(("h2",t))
def h3(t): B.append(("h3",t))
def p(t):  B.append(("p",t))
def bullets(xs): B.append(("bullets",xs))
def steps(xs): B.append(("steps",xs))
def code(t): B.append(("code",t))
def note(t): B.append(("note",t))
def rule(): B.append(("rule",))
def figure(path,caption): B.append(("figure",path,caption))

# ---------------- content ----------------
h1("Introduction")
p(f"This Learner Guide accompanies the WSQ course {C.TITLE} ({C.COURSE_CODE}), conducted by {C.ORG}. "
  f"It provides step-by-step instructions for all {len(ACT)} hands-on labs, organised by the five course "
  "topics. Every topic maps to an accredited Learning Outcome and to one of the five CNCF Kubernetes and "
  "Cloud Native Associate (KCNA) exam domains, so the course prepares you both for the WSQ assessment and "
  "for the KCNA certification.")
p("Use this guide alongside the course slides and the lab folders in the labs/ directory of the course "
  "repository. Each lab has its own folder containing every YAML manifest, mock data file and helper script "
  "it needs, so you can run each lab end to end without writing manifests from scratch. All labs run on a "
  "local single-node minikube cluster, so nothing you do here affects a production system.")

h1("Course Learning Outcomes")
bullets(C.LEARNING_OUTCOMES)

h1("Before You Start — Environment Setup")
h3("What you need")
bullets([
 "Docker Desktop (macOS/Windows) or Docker Engine (Linux) — used to build container images in Topic 2.",
 "minikube — runs the local single-node Kubernetes cluster used by every lab.",
 "kubectl — the command-line client you use to talk to the Kubernetes API throughout the course.",
 "Helm 3 — used for the packaging lab in Topic 5.",
 "A code editor such as VS Code, ideally with the YAML and Kubernetes extensions.",
 "At least 4 GB of free RAM and 2 CPU cores available to minikube.",
])
h3("Start and verify your cluster")
p("Every lab assumes a running minikube cluster and a working kubectl context. Start the cluster once at the "
  "beginning of the course and verify it before each topic. If a lab misbehaves, verifying the cluster is "
  "always the first troubleshooting step.")
code("$ minikube start --nodes=1 --cpus=2 --memory=4096 --kubernetes-version=v1.31.0\n"
     "$ kubectl version --client        # client is installed\n"
     "$ kubectl get nodes               # node should report STATUS=Ready\n"
     "$ kubectl get pods -n kube-system # control-plane components should be Running\n"
     "$ kubectl apply -f labs/lab-02-kubernetes-api/namespace.yaml   # the shared kcna-lab namespace")
h3("Conventions used in every lab")
bullets([
 "Every lab has its own folder: labs/lab-NN-<slug>/ containing its YAML manifests, mock data and README.",
 "Run the commands from inside that lab folder, so relative paths such as -f deployment.yaml resolve.",
 "Unless a lab says otherwise, all objects are created in the kcna-lab namespace created in Lab 2.",
 "Manifests are applied declaratively with kubectl apply -f; imperative commands are used only to illustrate a contrast.",
 "Each lab ends with a 'Test it' check — do not move on until that check passes.",
 "Clean up with kubectl delete -f . at the end of a lab if you are short of cluster resources.",
])

# ---------------- per-topic, per-lab ----------------
TOPICS_BY_NUM={t["num"]:t for t in C.TOPICS}
for t in C.TOPICS:
    h1(f"Topic {t['code']} — {t['title']}  ({t['weighting']})")
    p(t["subtitle"])
    h3("Key concepts")
    bullets(t["concepts"])
    for a in [x for x in ACT if x["topic"]==t["num"]]:
        h2(f"Lab {a['num']} — {a['title']}")
        p(f"Objective: {a['objective']}")
        p(f"Goal: {a['desc']}")
        h3("What you'll build")
        p(a["build"]+f"   (Tools: {a['services']}.)")
        _fig=os.path.join(REPO,"courseware","assets",f"lab-{a['num']:02d}-workflow.png")
        if os.path.exists(_fig):
            figure(_fig, f"Figure {a['num']}: the {a['title']} workflow — the first five stages and the verification criterion.")
        h3("Step-by-step")
        st=[]
        for i,(instr,cmd) in enumerate(a["steps"],1):
            st.append((instr,cmd))
        steps(st)
        h3("Test it")
        p(a["test"])
        note(f"All manifests, mock data and the full command list for this lab are in labs/lab-{a['num']:02d}-*/ . "
             f"Run the commands from inside that folder.")
        rule()

h1("Exam Focus — Cross-Cutting Topics")
p("These topics are examined across the five KCNA domains and appear in the Written Assessment, but do not "
  "each have a dedicated hands-on lab. Study this section alongside the labs.")
h3("Cloud native roles and personas")
bullets([
 "Platform engineer — builds and runs the internal platform other teams deploy onto; owns the cluster, not the applications.",
 "Site Reliability Engineer (SRE) — owns reliability through SLIs, SLOs and error budgets; decides when to stop shipping and fix.",
 "DevOps engineer — automates the path from commit to production, and the feedback loop back to developers.",
 "Security engineer — owns the 4C model in practice: cloud posture, cluster hardening, container supply chain and code.",
 "Application developer — packages the workload, declares its resources and health checks, and reads its own telemetry.",
])
h3("Community, governance and the CNCF")
bullets([
 "The CNCF hosts Kubernetes and hundreds of related projects under vendor-neutral governance.",
 "Project maturity runs Sandbox (early, experimental) → Incubating (proven production adopters) → Graduated (mature, widely deployed).",
 "Graduated projects include Kubernetes, Prometheus, Envoy, containerd, Helm, Argo, Fluentd, etcd, Linkerd and OpenTelemetry.",
 "Kubernetes itself is developed by Special Interest Groups (SIGs); changes go through the Kubernetes Enhancement Proposal (KEP) process.",
 "Contribution is open — the maturity level is a genuine signal to use when justifying a component in a technical blueprint.",
])
h3("Open standards that prevent lock-in")
bullets([
 "OCI (Open Container Initiative) — the image and runtime specifications, so an image built with Docker runs under containerd.",
 "CRI (Container Runtime Interface) — lets Kubernetes drive containerd or CRI-O interchangeably.",
 "CNI (Container Network Interface) — the plugin contract for Pod networking (Calico, Cilium, Flannel).",
 "CSI (Container Storage Interface) — the plugin contract for storage, so a PVC works the same on any backend.",
 "OpenTelemetry — vendor-neutral generation and export of metrics, logs and traces, so instrumentation outlives your backend choice.",
 "SMI (Service Mesh Interface) — a common surface across service-mesh implementations.",
])
h3("Serverless and event-driven scaling")
bullets([
 "Serverless removes server management from the developer's concern and bills only for what runs.",
 "Knative brings request-driven, scale-to-zero serving onto Kubernetes itself.",
 "KEDA scales workloads on event sources — queue depth, topic lag, a cron schedule — not just CPU.",
 "The trade-off is cold-start latency: scaling to zero saves cost, but the first request after idle pays to start a Pod.",
])
rule()

h1("Assessment Preparation")
bullets([
 "First pass: complete every lab in order, reading the README in each lab folder.",
 "Second pass: redo each lab from an empty folder, writing the manifests yourself until it is automatic.",
 "Review the 'Test it' check for every lab — the Practical Performance assessment is drawn from these.",
 "Re-read the Key Concepts for each topic; the Written Assessment tests exactly this underpinning knowledge.",
 "Weight your revision by exam weighting: Topic 1 is 46% of the KCNA exam, Topic 2 is 22%.",
 "Sharpen exam readiness with the Tertiary Infotech practice exam: https://exams.tertiaryinfotech.com",
 "Remember the assessment is open book — bring these materials, but know where things are in them.",
])

h1("Glossary")
gl=[
 ("Pod","The smallest deployable unit in Kubernetes — one or more containers sharing a network namespace, IP address and volumes."),
 ("Node","A worker machine (virtual or physical) that runs Pods, managed by the kubelet."),
 ("Control plane","The components that decide what should run: kube-apiserver, etcd, kube-scheduler and kube-controller-manager."),
 ("etcd","The consistent, highly available key-value store holding the entire cluster state."),
 ("kubelet","The agent on each node that watches the API server and drives the container runtime to start Pods."),
 ("kube-proxy","The component that programmes iptables/IPVS rules so a Service virtual IP reaches a healthy Pod."),
 ("Deployment","The controller that manages ReplicaSets to provide scaling, rolling updates and rollback for stateless apps."),
 ("ReplicaSet","The controller that keeps exactly N identical Pods running; managed for you by a Deployment."),
 ("StatefulSet","The controller giving each replica a stable network identity and its own persistent volume."),
 ("DaemonSet","The controller that runs exactly one Pod on every matching node — used for agents."),
 ("Service","A stable virtual IP and DNS name in front of an ephemeral, label-selected set of Pods."),
 ("Ingress","An L7 HTTP(S) entry point that routes by host and path to Services, and terminates TLS."),
 ("NetworkPolicy","A Pod-level firewall; selecting a Pod with a policy switches it from default-allow to default-deny."),
 ("ConfigMap / Secret","Objects holding configuration data — Secrets are base64-encoded and access-controlled, but not encrypted by default."),
 ("RBAC","Role-Based Access Control — binds a subject to a Role (namespaced) or ClusterRole (cluster-wide)."),
 ("ServiceAccount","The identity a Pod runs as when it talks to the Kubernetes API."),
 ("PersistentVolumeClaim (PVC)","A request for storage; a StorageClass provisions the PersistentVolume that satisfies it."),
 ("StorageClass","An object describing a class of storage and the provisioner that creates it dynamically."),
 ("HPA","Horizontal Pod Autoscaler — adds or removes Pod replicas based on observed metrics."),
 ("Probe","A health check: liveness restarts a hung container, readiness gates traffic, startup protects slow boots."),
 ("PodDisruptionBudget","A policy limiting how many Pods of an application may be voluntarily evicted at once."),
 ("Observability","The ability to ask new questions of a running system from its metrics, logs and traces."),
 ("Prometheus","The CNCF metrics system that scrapes /metrics endpoints and stores labelled time series."),
 ("PromQL","Prometheus' query language — rate() over counters, histogram_quantile() over buckets."),
 ("Golden signals","Latency, traffic, errors and saturation — the minimum viable dashboard for any service."),
 ("Helm","A package manager for Kubernetes; a chart is templated with values to produce a release."),
 ("Kustomize","Template-free customisation — patches overlaid onto a plain base, built into kubectl."),
 ("GitOps","An operating model where Git holds the desired state and an in-cluster agent continuously reconciles to it."),
 ("Reconciliation loop","The continuous compare-and-correct cycle that makes actual state match desired state."),
 ("CNCF","The Cloud Native Computing Foundation — the vendor-neutral home of Kubernetes and the wider ecosystem."),
]
B.append(("dl",gl))

# ---------------- render Markdown ----------------
def _anchor(txt):
    return "".join(ch.lower() if ch.isalnum() else ("-" if ch in " -" else "") for ch in txt)

def render_md():
    out=[f"# {C.TITLE} — Learner Guide",""]
    out.append(f"**WSQ Course Code:** {C.COURSE_CODE}  |  **Conducted by:** {C.ORG} ({C.UEN.replace('UEN: ','UEN ')})  |  **Version {C.VERSION} · {C.VERSION_DATE}**")
    out.append("")
    # TOC (h1 + h2)
    out.append("## Contents"); out.append("")
    for kind,*rest in B:
        if kind=="h1": out.append(f"- [{rest[0]}](#{_anchor(rest[0])})")
        elif kind=="h2": out.append(f"  - [{rest[0]}](#{_anchor(rest[0])})")
    out.append("")
    for kind,*rest in B:
        if kind=="h1": out+=["",f"## {rest[0]}",""]
        elif kind=="h2": out+=["",f"### {rest[0]}",""]
        elif kind=="h3": out+=[f"**{rest[0]}**",""]
        elif kind=="p": out+=[rest[0],""]
        elif kind=="bullets": out+=[f"- {x}" for x in rest[0]]+[""]
        elif kind=="figure":
            out.append(f"![{rest[1]}](courseware/assets/{os.path.basename(rest[0])})\n")
            out.append(f"*{rest[1]}*\n")
        elif kind=="steps":
            for i,(instr,cmd) in enumerate(rest[0],1):
                out.append(f"{i}. {instr}")
                if cmd: out+=["",f"   ```bash",f"   {cmd}","   ```",""]
            out.append("")
        elif kind=="code": out+=["```bash",rest[0],"```",""]
        elif kind=="note": out+=[f"> **Note:** {rest[0]}",""]
        elif kind=="rule": out+=["---",""]
        elif kind=="dl":
            for term,defn in rest[0]: out.append(f"- **{term}** — {defn}")
            out.append("")
    return "\n".join(out)

MD_OUT=os.path.join(REPO,f"LG-{C.SHORT_TITLE}.md")
with open(MD_OUT,"w") as f: f.write(render_md())
print("Saved",MD_OUT)

# ---------------- render DOCX ----------------
BRAND=RGBColor(0x1F,0x6F,0xEB); DARK=RGBColor(0x11,0x18,0x27); GREY=RGBColor(0x55,0x5B,0x66)
INKCODE=RGBColor(0x0B,0x30,0x60)
doc=Document()
normal=doc.styles["Normal"]; normal.font.name="Arial"; normal.font.size=Pt(11)
prodoc.style_headings(doc)
prodoc.add_cover_page(doc,"LEARNER GUIDE",C.TITLE,C.VERSION.lstrip("v"),
                      org_logo=os.path.join(ASSETS,"tertiary-infotech-logo.png"),
                      course_logo=None, course_code=C.COURSE_CODE)
prodoc.add_version_control(doc,[
 ("1.0","5 September 2026",
  f"Initial release — {C.TITLE} ({C.COURSE_CODE}) Learner Guide covering all {len(ACT)} labs across five topics.",
  C.TRAINER),
 (C.VERSION.lstrip("v"),C.VERSION_DATE,
  "Revision following the courseware-qa audit: corrected the version-control record, replaced the lab troubleshooting guidance with Kubernetes triage, fixed slide and card text overflow, added slide numbers to the lesson plan, restarted step numbering per lab, and added a workflow figure to every lab.",
  C.TRAINER),
])
prodoc.add_toc(doc)

def code_para(text):
    for line in text.split("\n"):
        para=doc.add_paragraph(); prodoc._shade_para(para) if hasattr(prodoc,"_shade_para") else None
        # Hanging indent so a wrapped command continues under itself rather than
        # resuming at column 0, which read as a separate command.
        para.paragraph_format.left_indent=Pt(30)
        para.paragraph_format.first_line_indent=Pt(-12)
        para.paragraph_format.space_after=Pt(0)
        r=para.add_run(line); r.font.name="Consolas"; r.font.size=Pt(9.5); r.font.color.rgb=INKCODE

for kind,*rest in B:
    if kind=="h1": doc.add_heading(rest[0],level=1)
    elif kind=="h2": doc.add_heading(rest[0],level=2)
    elif kind=="h3":
        para=doc.add_paragraph(); r=para.add_run(rest[0]); r.bold=True; r.font.size=Pt(11); r.font.color.rgb=BRAND
    elif kind=="p": doc.add_paragraph(rest[0])
    elif kind=="bullets":
        for x in rest[0]: doc.add_paragraph(x,style="List Bullet")
    elif kind=="steps":
        # Explicit numbering (NOT the "List Number" style, which continues across the
        # whole document) so the steps restart at 1 for every lab.
        for i,(instr,cmd) in enumerate(rest[0],1):
            para=doc.add_paragraph()
            para.paragraph_format.left_indent=Pt(18)
            para.paragraph_format.first_line_indent=Pt(-18)
            r=para.add_run(f"{i}.  "); r.bold=True
            para.add_run(instr)
            if cmd: code_para(cmd)
    elif kind=="figure":
        try:
            doc.add_picture(rest[0], width=Inches(6.3))
            doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
            cap=doc.add_paragraph(); cap.alignment=WD_ALIGN_PARAGRAPH.CENTER
            cr=cap.add_run(rest[1]); cr.italic=True; cr.font.size=Pt(9); cr.font.color.rgb=GREY
        except Exception:
            pass
    elif kind=="code": code_para(rest[0])
    elif kind=="note":
        para=doc.add_paragraph(); r=para.add_run("Note: "); r.bold=True; r.font.color.rgb=BRAND
        para.add_run(rest[0]).font.size=Pt(10)
    elif kind=="rule": doc.add_paragraph("")
    elif kind=="dl":
        for term,defn in rest[0]:
            para=doc.add_paragraph(style="List Bullet")
            r=para.add_run(term+" — "); r.bold=True; para.add_run(defn)

prodoc.add_page_numbers(doc)
prodoc.enable_update_fields(doc)
DOCX_OUT=os.path.join(REPO,"courseware",f"LG-{C.SHORT_TITLE}.docx")
doc.save(DOCX_OUT)
print("Saved",DOCX_OUT)
