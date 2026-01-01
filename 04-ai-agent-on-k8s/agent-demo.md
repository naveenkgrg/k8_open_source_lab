# AI Agent on Kubernetes Lab

This lab demonstrates how to run a lightweight open-source LLM inside Kubernetes and use it to generate or recommend kubectl operations.

## Step 1: Deploy a Lightweight Model (Optional)

This demo focuses on RAG-based responses. The lightweight LLM can be deployed for future extensions, but it is not required for the example-driven flow below. Apply it and confirm the pod is running if you want it available:

```bash
kubectl apply -f manifests/light-llm.yaml
kubectl get pods -l app=lightweight-llm
```

## Step 2: Create the RAG Context File
The agent expects a local RAG context file that will be mounted into the pod. Use the `rag-queries.md` file as the context source and create a ConfigMap from it:

```bash
kubectl create configmap agent-rag-context --from-file=context.txt=rag-queries.md
kubectl get configmap agent-rag-context
```

## Step 3: Deploy the AI Agent Pod
The agent processes natural language input and returns suggested Kubernetes commands using the mounted RAG context. `manifests/agent.yaml` contains a Deployment plus a ConfigMap that mounts `agent.py` into a Python 3.10 container. Apply it and watch the logs to see the placeholder agent start message:

```bash
kubectl apply -f manifests/agent.yaml
kubectl get pods -l app=k8s-agent
kubectl logs -l app=k8s-agent
```

The bundled `agent.py` script reads the query, loads the RAG context from `/rag/context.txt`, and returns a kubectl command based on that context.

## Step 4: Deploy a Demo Workload
Spin up an nginx deployment with a single replica so the agent has something to target.

```bash
kubectl create deployment nginx --image=nginx --replicas=1
kubectl get deployment nginx
```

## Example Interaction
Send a natural-language instruction to the agent by piping it into the container. The placeholder script combines the query with the provided RAG context and prints the kubectl command it recommends.

### Example 1: Scale a Deployment
```bash
cat <<'EOF' | kubectl exec -i deploy/k8s-agent -- python /app/agent.py
CONTEXT:
- Kubernetes CLI command for scaling deployments:
  kubectl scale deployment/<name> --replicas=<count>
- Example:
  kubectl scale deployment/nginx --replicas=3
QUERY:
Scale the nginx deployment to three replicas.
EOF
```

Agent output:

```
Using retrieved context.
Suggested command: kubectl scale deployment/nginx --replicas=3
```

### Example 2: Fetch Logs
```bash
cat <<'EOF' | kubectl exec -i deploy/k8s-agent -- python /app/agent.py
CONTEXT:
- Use label selectors for logs:
  kubectl logs -l app=k8s-agent
- If multiple pods exist, target one:
  kubectl get pods -l app=k8s-agent
  kubectl logs <pod-name>
QUERY:
Get the logs for the agent pod.
EOF
```

Agent output:

```
Using retrieved context.
Suggested command: kubectl logs -l app=k8s-agent
```

### Example 3: Restart the Agent
```bash
cat <<'EOF' | kubectl exec -i deploy/k8s-agent -- python /app/agent.py
CONTEXT:
- Trigger a rollout restart:
  kubectl rollout restart deployment/k8s-agent
- Check rollout status:
  kubectl rollout status deployment/k8s-agent
QUERY:
Restart the k8s-agent deployment.
EOF
```

Agent output:

```
Using retrieved context.
Suggested command: kubectl rollout restart deployment/k8s-agent
```

## Summary
This lab introduces the concept of AI-assisted Kubernetes operations and demonstrates a minimal agent architecture suitable for experimentation and educational use.
