# Kubernetes Basics Lab

This lab introduces fundamental Kubernetes operations using Minikube or any single-node Kubernetes distribution.

## Learning Outcomes
- Creating and managing pods
- Deploying applications using Deployments
- Scaling workloads
- Exposing applications through Services
- Inspecting logs and cluster resources

## Prerequisites
- A running Kubernetes cluster (for example, Minikube)
- kubectl configured to talk to the cluster
- Docker Engine / Docker Desktop running so Minikube can use the Docker driver

### Minikube Setup (macOS)
1. Install Docker Desktop (includes Docker Engine) from https://www.docker.com/products/docker-desktop/. Open the `.dmg`, drag Docker to Applications, and launch it to complete initial setup.
1. Install Homebrew if needed: `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`
2. Install Minikube: `brew install minikube`
3. Install kubectl: `brew install kubectl`
4. Start Minikube: `minikube start   --driver=docker   --cpus=3   --memory=4000   --disk-size=20g` #We need for future labs

### Minikube Setup (Windows)
1. Install Docker Desktop from https://www.docker.com/products/docker-desktop/ (requires Windows 10/11 with WSL2). Run the installer as Administrator, enable WSL2/Hyper-V when prompted, reboot if required, then launch Docker Desktop to finish onboarding.
1. Install [Chocolatey](https://chocolatey.org/install) (run the PowerShell script with Administrator privileges).
2. Install Minikube: `choco install minikube -y`
3. Install kubectl: `choco install kubernetes-cli -y`
4. Start Minikube from PowerShell or Command Prompt: `minikube start`

## Step 1: Start Kubernetes (Minikube example)

```bash
minikube start
```
Step 2: Create a Pod: Create a simple pod running nginx.
```bash
kubectl run hello-pod --image=nginx
kubectl get pods
```
Step 3: Create a simple pod running nginx.
```bash
kubectl create deployment hello-deploy --image=nginx
kubectl get deployments
kubectl get pods
```
step 4: Scale the deployment:
```bash
kubectl scale deployment hello-deploy --replicas=3
kubectl get deployments
kubectl get pods
kubectl get pods -l app=hello-deploy
```
Step 5: Expose the Deployment
Expose the Deployment as a Service so it can be accessed.

```bash
kubectl expose deployment hello-deploy --type=NodePort --port=80
kubectl get svc
minikube service hello-deploy --url  #optional It allow minikube to make connection tunnel
#Creates a tunnel from your laptop → API server → Service → Pod
kubectl port-forward svc/hello-deploy 8080:80 #( exposing svc to machine level port 8080)
```
Step 6: View Logs

Inspect the logs of one of the pods.
```bash
kubectl get pods
kubectl logs -f <pod-name>
```
Replace <pod-name> with the name of one of the nginx pods.
