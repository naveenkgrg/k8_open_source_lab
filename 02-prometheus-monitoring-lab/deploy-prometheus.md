# Prometheus Monitoring Lab
This lab demonstrates how to deploy Prometheus on Kubernetes to monitor cluster activity.
## Step 1: Install Prometheus Using Helm
### Helm Setup (macOS)
1. Install Homebrew if needed: `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`
2. Install Helm: `brew install helm`
3. Verify installation: `helm version`

### Helm Setup (Windows)
1. Install [Chocolatey](https://chocolatey.org/install) using PowerShell as Administrator.
2. Install Helm: `choco install kubernetes-helm -y`
3. Verify installation from PowerShell or Command Prompt: `helm version`

```bash
# Add repo (if not already added)
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# Create monitoring namespace
kubectl create namespace monitoring

# Install lightweight Prometheus (NOT kube-prometheus-stack)
helm install prometheus prometheus-community/prometheus -n monitoring
```

# Create prom-values.yaml and Install the lightweight Prometheus stack into 'monitoring'

```bash
cat <<'EOF' > prom-values.yaml
---
serverFiles:
  alerts:
    groups:
      - name: hello-deploy-alerts
        rules:
          - alert: HelloDeployReplicaShortage
            expr: >
              kube_deployment_status_replicas_available{deployment="hello-deploy",
              namespace="default"} < 3
            for: 1m
            labels:
              severity: warning
            annotations:
              summary: "hello-deploy has fewer than 3 replicas"
              description: >
                The hello-deploy deployment in the 'default' namespace has
                fewer than 3 available replicas for more than one minute.
EOF

helm upgrade prometheus prometheus-community/prometheus \
  -n monitoring \
  -f prom-values.yaml

kubectl get pods -n monitoring
```

## Step 3: Access Prometheus Dashboard
```bash
kubectl port-forward svc/prometheus-server 9090:80 -n monitoring
```

## Navigate to: http://localhost:9090
## http://localhost:9090/rules  check the rule. hello-deploy-alerts 
## http://localhost:9090/alerts. HelloDeployReplicaShortage

```bash
kubectl scale deploy hello-deploy --replicas=1
kubectl get deploy hello-deploy
#alert will trigger ServiceDown - Firing
kubectl scale deploy hello-deploy --replicas=3  #restore the deployment
```
## Summary
Participants learn how to deploy Prometheus, access the dashboard, and define a basic alert rule.


