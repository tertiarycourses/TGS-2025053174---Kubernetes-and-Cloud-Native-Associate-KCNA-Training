"""
Topic 4 — Kubernetes Monitoring and Observability (LU4 / LO4, KCNA 8%).
"""

DOMAIN4 = [
    dict(
        num=12, topic=4,
        title="Instrument and Collect Metrics with Prometheus",
        objective="Demonstrate how observability components collect the telemetry needed to address a business problem.",
        desc="The learner deploys Prometheus into the cluster, exposes an application /metrics endpoint carrying mock order and latency data, confirms the scrape targets are healthy, and queries the data with PromQL to answer a stated business question.",
        build="A running Prometheus scraping a custom application exporter, queried with PromQL",
        services="Prometheus, exporters, /metrics endpoint, PromQL, ServiceMonitor concepts, counters/gauges/histograms",
        files=[
            ("prometheus-config.yaml", "ConfigMap with the Prometheus scrape configuration."),
            ("prometheus-deployment.yaml", "Prometheus Deployment + Service."),
            ("prometheus-rbac.yaml", "ServiceAccount and ClusterRole for service discovery."),
            ("metrics-app.yaml", "Sample app exposing counters, gauges and histograms."),
            ("sample-metrics.txt", "Mock /metrics output — orders, errors and latency buckets."),
        ],
        steps=[
            ("Review the mock metrics payload and identify each metric type", "head -25 sample-metrics.txt"),
            ("Grant Prometheus the RBAC it needs for Kubernetes service discovery", "kubectl apply -f prometheus-rbac.yaml"),
            ("Load the Prometheus scrape configuration", "kubectl apply -f prometheus-config.yaml"),
            ("Deploy Prometheus itself", "kubectl apply -f prometheus-deployment.yaml"),
            ("Deploy the instrumented application exposing /metrics", "kubectl apply -f metrics-app.yaml"),
            ("Confirm the application is exposing metrics in the Prometheus text format", "kubectl exec -n kcna-lab deploy/metrics-app -- wget -qO- localhost:8080/metrics | head -15"),
            ("Port-forward the Prometheus UI to your workstation", "kubectl port-forward -n kcna-lab svc/prometheus 9090:9090 &"),
            ("Verify every scrape target is UP before trusting the data", "curl -s 'http://localhost:9090/api/v1/targets' | python3 -c \"import json,sys; [print(t['labels'].get('job'), t['health']) for t in json.load(sys.stdin)['data']['activeTargets']]\""),
            ("Query per-second order throughput with rate() over the counter", "curl -s --data-urlencode 'query=rate(orders_total[5m])' http://localhost:9090/api/v1/query"),
            ("Compute the 95th-percentile latency from the histogram buckets", "curl -s --data-urlencode 'query=histogram_quantile(0.95, rate(request_duration_seconds_bucket[5m]))' http://localhost:9090/api/v1/query"),
        ],
        test="The Prometheus targets API reports health=up for every job, and the PromQL queries return numeric values for order throughput and 95th-percentile latency.",
        troubleshoot=[
            ("Prometheus targets are down","Check the RBAC was applied and the scrape config namespace is kcna-lab."),
            ("Port-forward drops","Re-run kubectl port-forward; it does not survive a Pod restart."),
            ("PromQL returns empty","Give it two scrape intervals (30s) before the rate() window has data."),
        ],
    ),
    dict(
        num=13, topic=4,
        title="Apply the Golden Signals, Alerting and Cost Management",
        objective="Demonstrate how observability and cost data together resolve a specific business problem.",
        desc="The learner builds the four golden signals for the order service, writes an alerting rule that fires on the symptom rather than the cause, then analyses cost data — requests versus actual usage — and recommends right-sizing backed by evidence.",
        build="A golden-signals dashboard specification, a firing alert rule, and a costed right-sizing recommendation",
        services="Prometheus alerting rules, golden signals, kubectl top, resource requests, FinOps right-sizing",
        files=[
            ("alert-rules.yaml", "Alerting rules for error rate, latency and saturation."),
            ("golden-signals.md", "Worksheet: the PromQL query for each golden signal."),
            ("cost-report.csv", "Mock cost report — 6 namespaces, requested vs used vs monthly cost."),
            ("error-burst.yaml", "Job generating an error burst to make the alert fire."),
            ("rightsizing-analysis.md", "Worksheet for the costed recommendation."),
        ],
        steps=[
            ("Write the PromQL for each golden signal into golden-signals.md", "cat golden-signals.md"),
            ("Load the alerting rules into Prometheus", "kubectl apply -f alert-rules.yaml"),
            ("Reload the Prometheus configuration so the rules take effect", "kubectl rollout restart deploy/prometheus -n kcna-lab"),
            ("Confirm the rules were loaded and are evaluating", "curl -s http://localhost:9090/api/v1/rules | python3 -m json.tool | head -25"),
            ("Generate an error burst so the symptom-based alert fires", "kubectl apply -f error-burst.yaml"),
            ("Watch the alert transition from Pending to Firing", "curl -s http://localhost:9090/api/v1/alerts | python3 -m json.tool | head -25"),
            ("Compare requested resources against what the Pods actually use", "kubectl top pods -n kcna-lab --sort-by=cpu"),
            ("Read the mock cost report and identify the two worst-value namespaces", "column -s, -t cost-report.csv"),
            ("Calculate the waste from over-requested CPU and memory", "python3 -c \"import csv;r=list(csv.DictReader(open('cost-report.csv')));[print(x['namespace'], round(1-float(x['cpu_used'])/float(x['cpu_requested']),2)) for x in r]\""),
            ("Record your costed right-sizing recommendation with the evidence", "cat rightsizing-analysis.md"),
        ],
        test="The HighErrorRate alert reaches state=firing in the Prometheus alerts API after the error burst, and your rightsizing-analysis.md names the two most over-provisioned namespaces with the monthly saving each change would deliver.",
        troubleshoot=[
            ("Alert never fires","Rules load on restart: kubectl rollout restart deploy/prometheus -n kcna-lab."),
            ("kubectl top has no data","metrics-server again — enable it and wait for the first scrape."),
            ("Alert fires immediately","Check the for: duration; it must stay true for the whole window."),
        ],
    ),
]
