# Grafana Lab for Kubernetes Monitoring (Beginner)

This lab builds on an existing Prometheus setup. You will install Grafana in the `monitoring` namespace, access it locally, connect Prometheus as a data source, and create a few simple panels with PromQL queries.

## Prerequisites
- A running Kubernetes cluster.
- Prometheus already installed and scraping node and container metrics.
- `kubectl` configured for your cluster.

## Step 1: Install Grafana in the monitoring namespace

1. Ensure the namespace exists:
```bash
kubectl create namespace monitoring
```

2. Install Grafana with Helm (uses the official Grafana chart):
```bash
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update
helm upgrade --install grafana grafana/grafana \
  --namespace monitoring \
  --set adminPassword='admin' \
  --set service.type=ClusterIP
```

3. Wait for the Grafana pod to be ready:
```bash
kubectl -n monitoring get pods
```

Expected observation:
- You see a `grafana-...` pod in `Running` state.

## Step 2: Access Grafana with port-forward

1. Port-forward Grafana to your local machine:
```bash
kubectl -n monitoring port-forward svc/grafana 3000:80
```

2. Open your browser to:
```
http://localhost:3000
```

3. Log in:
- Username: `admin`
- Password: `admin` (or the value you set above)

Expected observation:
- You land on the Grafana home page.

## Step 3: Add Prometheus as a data source

1. In Grafana, go to **Connections** -> **Data sources** -> **Add data source**.
2. Choose **Prometheus**.
3. Set the URL to your Prometheus service:
```
http://prometheus-server.monitoring.svc.cluster.local
```
4. Click **Save & test**.

Expected observation:
- A green message that the data source is working.

## Step 4: Build simple dashboards and panels

Create a new dashboard and add one panel per query. For each panel:
- Set the query type to **Prometheus**.
- Paste the PromQL query.
- Set the unit and title.

### 1) Node CPU Usage (%)
PromQL:
```
100 - (avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)
```
Suggested panel settings:
- Title: `Node CPU Usage (%)`
- Unit: `percent (0-100)`

Expected observation:
- Values should be between 0 and 100.
- Higher values mean more CPU usage.

Screenshot guidance:
- Capture the panel with a few node series visible in the legend.

### 2) Node Memory Usage (%)
PromQL:
```
100 * (1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes))
```
Suggested panel settings:
- Title: `Node Memory Usage (%)`
- Unit: `percent (0-100)`

Expected observation:
- Values should be between 0 and 100.
- If the cluster is idle, values may be low.

Screenshot guidance:
- Capture the panel and show the tooltip on a data point.

### 3) Namespace CPU Usage (cores)
PromQL:
```
sum by (namespace) (rate(container_cpu_usage_seconds_total{namespace!=""}[5m]))
```
Suggested panel settings:
- Title: `Namespace CPU Usage (cores)`
- Unit: `cores`

Expected observation:
- You should see one series per namespace with running workloads.

Screenshot guidance:
- Capture the panel with multiple namespaces visible in the legend.

### 4) Pod CPU Usage (cores)
PromQL:
```
sum by (namespace, pod) (rate(container_cpu_usage_seconds_total{namespace!="", pod!=""}[5m]))
```
Suggested panel settings:
- Title: `Pod CPU Usage (cores)`
- Unit: `cores`

Expected observation:
- You should see one series per pod.
- Busy pods show higher values.

Screenshot guidance:
- Capture the panel with a few pod series visible and a hover tooltip.

## Wrap-up
You now have a basic Grafana setup with Prometheus data and four starter panels for Kubernetes monitoring.
