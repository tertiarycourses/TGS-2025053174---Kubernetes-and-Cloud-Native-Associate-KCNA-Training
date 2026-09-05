"""
SINGLE SOURCE OF TRUTH for the "Kubernetes for Beginners" (TGS-2025053174) courseware.

Every artifact — the slide deck (PPT), Lesson Plan (LP), Learner Guide (LG + LG.md)
and the labs/ folder — is generated from the data in this module plus
data_domain1.py … data_domain5.py, so titles, topic numbering, activities,
learning outcomes and the schedule can never drift apart.

The five topics map 1:1 onto the accredited Learning Units (LU1–LU5) and Learning
Outcomes (LO1–LO5) in the approved Course Proposal, and onto the five CNCF KCNA
exam domains, so learners who complete this course are prepared for the KCNA exam.
"""

# ------------------------------------------------------------------ metadata
TITLE        = "Kubernetes for Beginners"
SHORT_TITLE  = "Kubernetes for Beginners"          # used in output filenames
COURSE_CODE  = "TGS-2025053174"
COURSE_URL   = "https://www.tertiarycourses.com.sg/wsq-kubernetes-for-beginners.html"
VERSION      = "v1.1"
VERSION_DATE = "5 September 2026"
ORG          = "Tertiary Infotech Academy Pte Ltd"
UEN          = "UEN: 201200696W"
TRAINER      = "Dr. Alfred Ang"
DAYS         = 3

# ------------------------------------------------------------------ skills framework
TSC_TITLE = "Solution Architecture"
TSC_CODE  = "ICT-DIT-4004-1.1"

# ------------------------------------------------------------------ outcomes (= accredited LO1–LO5)
LEARNING_OUTCOMES = [
    "LO1: Develop an architectural proof of concept for Kubernetes architecture and components.",
    "LO2: Develop solution architecture by applying container orchestration tools, techniques, and system modelling methods.",
    "LO3: Identify technical requirements and prepare a technical blueprint for Cloud Native Architecture.",
    "LO4: Demonstrate how Cloud Native Observability solutions and components address a specific business problem effectively.",
    "LO5: Implement system reviews to monitor solution status and adapt according to Cloud Native frameworks.",
]

# ------------------------------------------------------------------ topics (= LUs = KCNA exam domains)
# num, code, title, subtitle, weighting, concept bullets for the section
TOPICS = [
    dict(num=1, code="01",
         title="Kubernetes Fundamentals and Architecture",
         subtitle="Kubernetes Resources · Architecture · The API · Containers · Scheduling",
         weighting="46%",
         concepts=[
            "Kubernetes is a declarative system: you submit the desired state as an object, and controllers work continuously to make the actual state match it.",
            "The control plane (kube-apiserver, etcd, kube-scheduler, kube-controller-manager) decides what should run; the worker nodes (kubelet, kube-proxy, container runtime) actually run it.",
            "The kube-apiserver is the single front door — every component, including kubectl, talks only to the API server, never directly to etcd or to each other.",
            "etcd is the only stateful component: a consistent, highly available key-value store holding the entire cluster state. Losing etcd means losing the cluster.",
            "A Pod is the smallest deployable unit — one or more containers sharing a network namespace, an IP address and storage volumes.",
            "Workload resources build on Pods: a ReplicaSet keeps N replicas alive, a Deployment manages ReplicaSets to give rolling updates and rollback.",
            "DaemonSets run one Pod per node (agents), StatefulSets give stable identity and storage (databases), Jobs and CronJobs run work to completion.",
            "Namespaces partition a cluster logically; labels and selectors are how every controller and Service finds the objects it manages.",
            "The scheduler places a Pod on a node by filtering (which nodes *can* run it) then scoring (which node is *best*), honouring resource requests, taints, tolerations and affinity.",
            "Resource requests drive scheduling and limits drive enforcement — a container exceeding its memory limit is OOM-killed; exceeding its CPU limit is throttled.",
         ]),
    dict(num=2, code="02",
         title="Container Orchestration and Kubernetes Operations",
         subtitle="Orchestration Fundamentals · Runtime · Security · Networking · Service Mesh · Storage",
         weighting="22%",
         concepts=[
            "A container is a process isolated by Linux namespaces and constrained by cgroups — it is not a virtual machine and shares the host kernel.",
            "Orchestration adds what a single container runtime cannot: scheduling across many hosts, self-healing, service discovery, scaling and rolling updates.",
            "The Container Runtime Interface (CRI) lets Kubernetes run containerd or CRI-O interchangeably; the OCI standard defines the image and runtime formats.",
            "The Kubernetes network model requires that every Pod gets its own IP and that all Pods can reach each other without NAT — the CNI plugin implements this.",
            "A Service gives a stable virtual IP and DNS name in front of an ephemeral set of Pods: ClusterIP (internal), NodePort, LoadBalancer, and Ingress for HTTP routing.",
            "NetworkPolicies are the Pod-level firewall — by default all traffic is allowed, and a policy switches the selected Pods to default-deny.",
            "Security is layered as the 4C model: Cloud, Cluster, Container, Code. RBAC, ServiceAccounts, Secrets and Pod Security Standards each cover a different layer.",
            "RBAC binds a subject (user, group or ServiceAccount) to a Role (namespaced) or ClusterRole (cluster-wide) through a RoleBinding or ClusterRoleBinding.",
            "A service mesh (Istio, Linkerd) adds mTLS, retries, traffic splitting and per-request telemetry through sidecar proxies, without changing application code.",
            "Storage is decoupled: a PersistentVolumeClaim requests storage, a StorageClass provisions a PersistentVolume dynamically, and the CSI driver does the work.",
         ]),
    dict(num=3, code="03",
         title="Cloud Native Architecture and Scalability",
         subtitle="Autoscaling · Serverless · Community & Governance · Roles & Personas · Open Standards",
         weighting="16%",
         concepts=[
            "Cloud native means building loosely-coupled, resilient, observable and manageable systems that exploit elastic infrastructure — not simply running old software in containers.",
            "The microservices trade-off: independent deploy and scale, at the cost of network latency, distributed failure modes and far greater operational complexity.",
            "Kubernetes autoscales on three axes: the HPA adds Pod replicas, the VPA right-sizes requests and limits, and the Cluster Autoscaler adds or removes nodes.",
            "The HPA computes desired replicas as ceil(current replicas x current metric / target metric), so target selection directly determines cost and headroom.",
            "Serverless removes server management and scales to zero; Knative and KEDA bring the event-driven, scale-to-zero model onto Kubernetes itself.",
            "Resilience is designed in: liveness probes restart a hung container, readiness probes remove a Pod from the Service, and a PodDisruptionBudget protects availability during maintenance.",
            "The CNCF stewards the ecosystem with a maturity ladder — Sandbox, Incubating, Graduated — that is a genuine signal of production readiness.",
            "Open standards prevent lock-in: OCI for images, CRI for runtimes, CNI for networking, CSI for storage, SMI for meshes and OpenTelemetry for telemetry.",
            "Cloud native roles and personas — platform engineer, SRE, DevOps engineer, security engineer — divide responsibility across the same shared platform.",
            "The technical blueprint records the decisions: chosen components, their interfaces, non-functional requirements, and the rationale behind each trade-off.",
         ]),
    dict(num=4, code="04",
         title="Kubernetes Monitoring and Observability",
         subtitle="Telemetry & Observability · Prometheus · Cost Management",
         weighting="8%",
         concepts=[
            "Monitoring answers questions you already knew to ask; observability lets you ask new questions of a running system without shipping new code.",
            "The three pillars are metrics (cheap, aggregatable numbers), logs (discrete events with detail) and traces (one request's path across services).",
            "Prometheus pulls metrics by scraping an HTTP /metrics endpoint on a schedule, and stores them as a time series identified by a name and a set of labels.",
            "The four Prometheus metric types: counter (only increases), gauge (goes up and down), histogram (bucketed observations) and summary (client-side quantiles).",
            "PromQL selects a series then applies functions — rate() over a counter gives per-second throughput; histogram_quantile() over buckets gives latency percentiles.",
            "The four golden signals — latency, traffic, errors and saturation — are the minimum viable dashboard for any service.",
            "Alert on symptoms that users feel, not on causes: page on the error-rate SLO burning, not on a single Pod restarting.",
            "OpenTelemetry is the vendor-neutral standard for generating and exporting metrics, logs and traces, so instrumentation survives a change of backend.",
            "Cost management is an observability problem: unbounded requests, idle nodes and over-provisioned limits are all visible in the same metrics.",
            "FinOps practices — right-sizing from real usage, cluster autoscaling, spot nodes and namespace-level showback — turn those metrics into savings.",
         ]),
    dict(num=5, code="05",
         title="Kubernetes Application Deployment and Management",
         subtitle="Application Delivery Fundamentals · GitOps · CI/CD",
         weighting="8%",
         concepts=[
            "Application delivery on Kubernetes is the practice of moving a change from a commit to running Pods safely, repeatably and reversibly.",
            "A Deployment's RollingUpdate strategy with maxSurge and maxUnavailable is the primitive behind every zero-downtime release.",
            "Progressive delivery reduces blast radius: blue-green swaps traffic at once, canary shifts a small percentage first and watches the metrics.",
            "kubectl rollout status, history and undo are the operational loop — every rollout must be reversible before it is attempted.",
            "Packaging manifests matters: Helm templates a chart with values, while Kustomize overlays patches onto a plain base with no templating language.",
            "GitOps makes Git the single source of truth: the desired state is declared in a repository and an in-cluster agent continuously reconciles the cluster to it.",
            "Because reconciliation is continuous, GitOps also corrects configuration drift — a manual kubectl edit is reverted automatically.",
            "Argo CD and Flux are the two CNCF-graduated GitOps engines; both watch a repo, diff against the cluster and apply the difference.",
            "A CI/CD pipeline builds and tests the image, then updates the manifest repository — CI produces artifacts, CD reconciles state.",
            "A system review closes the loop: read the observability data against the SLOs, decide what to change, and adapt the architecture accordingly.",
         ]),
]

# ------------------------------------------------------------------ day themes (8 training hours/day)
DAY_THEMES = {
    1: "Kubernetes Fundamentals & Architecture",
    2: "Container Orchestration & Cloud Native Architecture",
    3: "Observability, Application Delivery & Assessment",
}

# ------------------------------------------------------------------ assessment
ASSESSMENT = dict(
    written="Written Assessment (WA) — Short-Answer Questions (SAQ), 1 hour, open book.",
    practical="Practical Performance (PP) — hands-on Kubernetes tasks, 1 hour, open book.",
    note="A minimum of 75% attendance is required to be eligible for assessment and funding.",
)

# ------------------------------------------------------------------ next steps
RECOMMENDED_COURSES = [
    "Docker Container Management — build, ship and run containers with confidence.",
    "Certified Kubernetes Administrator (CKA) — take your cluster operations to production depth.",
    "DevOps with CI/CD Pipelines — automate build, test and deployment end to end.",
    "AWS / Azure Cloud Architect — run cloud native workloads on managed Kubernetes.",
    "Terraform Infrastructure as Code — provision the clusters your applications run on.",
]
