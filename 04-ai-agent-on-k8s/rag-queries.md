# RAG Query Document for the AI Agent

This file provides example queries and the context snippets that a RAG pipeline could retrieve and pass to the agent. Use these to demo how retrieval-augmented context improves the agent's responses.

## How to Use
1. Treat each "Query" as user input.
2. Retrieve the "Context" block from your knowledge base.
3. Pass the query plus context to the agent/LLM.

## Query 1: Scale a Deployment
Query:
Scale the nginx deployment to three replicas.

Context:
- Kubernetes CLI command for scaling deployments:
  kubectl scale deployment/<name> --replicas=<count>
- Example:
  kubectl scale deployment/nginx --replicas=3

## Query 2: Check Pod Status
Query:
Show me the status of pods for the k8s-agent.

Context:
- Use label selectors to filter pods:
  kubectl get pods -l app=k8s-agent
- For more detail:
  kubectl describe pods -l app=k8s-agent

## Query 3: Fetch Logs
Query:
Get the logs for the agent pod.

Context:
- Use label selectors for logs:
  kubectl logs -l app=k8s-agent
- If multiple pods exist, target one:
  kubectl get pods -l app=k8s-agent
  kubectl logs <pod-name>

## Query 4: Restart a Deployment
Query:
Restart the k8s-agent deployment.

Context:
- Trigger a rollout restart:
  kubectl rollout restart deployment/k8s-agent
- Check rollout status:
  kubectl rollout status deployment/k8s-agent

## Query 5: Expose the LLM Service
Query:
Expose the lightweight LLM so I can reach it from my laptop.

Context:
- Port-forward the service or pod:
  kubectl port-forward deploy/lightweight-llm 8000:8000
- Then access:
  http://localhost:8000

## Query 6: Clean Up the Demo
Query:
Remove the agent, LLM, and demo nginx deployment.

Context:
- Delete deployments and manifests:
  kubectl delete deployment nginx
  kubectl delete -f manifests/agent.yaml
  kubectl delete -f manifests/light-llm.yaml
