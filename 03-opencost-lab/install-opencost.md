# OpenCost Lab

This lab explains how to deploy OpenCost for Kubernetes cost monitoring.

## Step 1: Add the OpenCost Helm Repository

```bash
helm repo add opencost https://opencost.github.io/opencost-helm-chart
helm repo update
```

## Step 2: Install OpenCost

```bash
kubectl create namespace opencost
helm install opencost opencost/opencost \
  -n opencost \
  --create-namespace \
  --set opencost.prometheus.internal.enabled=false \
  --set opencost.prometheus.external.enabled=true \
  --set opencost.prometheus.external.url="http://prometheus-server.monitoring.svc.cluster.local:80"
kubectl get pods -n opencost
```

## Step 3: Deploy Sample Workloads for Cost Visibility
Create a small namespace with a couple of pods so the OpenCost UI has something to report on. You can delete this namespace later once you are done exploring.

```bash
kubectl create namespace cost-demo
cat <<'EOF' | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: web-frontend
  namespace: cost-demo
  labels:
    app: web
spec:
  containers:
    - name: nginx
      image: nginx:1.25
      resources:
        requests:
          cpu: 100m
          memory: 128Mi
        limits:
          cpu: 200m
          memory: 256Mi
---
apiVersion: v1
kind: Pod
metadata:
  name: batch-worker
  namespace: cost-demo
  labels:
    app: worker
spec:
  containers:
    - name: busybox
      image: busybox:1.36
      command: ["/bin/sh", "-c", "while true; do sleep 30; done;"]
      resources:
        requests:
          cpu: 50m
          memory: 64Mi
        limits:
          cpu: 100m
          memory: 128Mi
EOF
kubectl get pods -n cost-demo
```

Wait a few minutes for Prometheus to scrape metrics from these pods. In the OpenCost dashboard you can now filter by the `cost-demo` namespace (or by the `web`/`worker` labels) to see how costs accumulate over time.

## Step 4: Access the Dashboard
Navigate to:
http://localhost:9003

```bash
kubectl port-forward svc/opencost 9003:9090 -n opencost
```

## What You Can Analyze
- Namespace-level costs
- Workload cost distribution
- CPU and memory allocation costs
- Network and persistent volume cost data

## Summary
OpenCost provides visibility into Kubernetes cost allocation and resource spending. This lab prepares participants to contribute improvements or documentation to the OpenCost project.
