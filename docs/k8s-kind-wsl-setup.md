# Kubernetes Local Setup (WSL + kind) — Notes & Postmortem

This document captures everything done so far to set up a **local Kubernetes cluster using kind on WSL2**, including key concepts and expected behaviors.

---

## Environment

- OS: Windows
- Linux Layer: **WSL2**
- Container Runtime: **Docker Desktop for Windows**
- Kubernetes Distribution: **kind (Kubernetes in Docker)**

---

## Prerequisites (Non-Negotiable)

### Docker Desktop
- Docker Desktop **must be installed**
- WSL2 backend **must be enabled**
- Linux distro integration **must be enabled**

Validation inside WSL:
```bash
docker ps
```
If this fails, Kubernetes will not work.

---

## Install kubectl (inside WSL)

```bash
curl -LO "https://dl.k8s.io/release/$(curl -Ls https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
chmod +x kubectl
sudo mv kubectl /usr/local/bin/
```

Verify:
```bash
kubectl version --client
```

---

## Install kind (inside WSL)

```bash
curl -Lo kind https://kind.sigs.k8s.io/dl/v0.25.0/kind-linux-amd64
chmod +x kind
sudo mv kind /usr/local/bin/
```

Verify:
```bash
kind version
```

---

## Create Kubernetes Cluster

```bash
kind create cluster --name flask-k8s
```

What this does:
- Creates a Kubernetes control plane
- Runs it inside Docker
- Automatically configures kubeconfig

Verify:
```bash
kubectl get nodes
```

Expected output:
```
kind-control-plane   Ready
```

---

## Install Ingress Controller (NGINX)

Kubernetes does **not** include an ingress controller by default.

For kind, install the official NGINX ingress manifest:

```bash
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/kind/deploy.yaml
```

---

## Verify Ingress Installation

Check pods:
```bash
kubectl get pods -n ingress-nginx
```

Expected behavior:
- Initial status may be `ContainerCreating`
- This is normal (image pull + setup)
- Eventually should become:
```
READY   1/1
STATUS  Running
```

---

## Verify Ingress Service

```bash
kubectl get svc -n ingress-nginx
```

Expected output:
```
TYPE: LoadBalancer
EXTERNAL-IP: <pending>
```

### Important:
`<pending>` is **EXPECTED** in local Kubernetes.

Why?
- There is no cloud provider
- No AWS / GCP / Azure
- No external load balancer can be created

Ingress works via **NodePort**, not external IPs.

---

## Key Concepts Learned

### kind
- Runs Kubernetes inside Docker containers
- Lightweight and fast
- Ideal for learning and testing

### Ingress Controller
- Required to process Ingress resources
- Without it, Ingress YAML does nothing

### LoadBalancer Service in Local Clusters
- Will remain `<pending>`
- This is normal
- Not a misconfiguration

---

## Traffic Flow in kind

```
localhost
  ↓
Docker (kind node)
  ↓
NodePort
  ↓
Ingress Controller
  ↓
Service
  ↓
Pod
```

---

## Current Status

- Kubernetes cluster: ✅ Running
- Ingress controller: ✅ Installed
- No application deployed yet

---

## Next Steps

1. Build Flask Docker image
2. Load image into kind
3. Create Deployment
4. Create Service
5. Create Ingress
6. Test via curl / browser
