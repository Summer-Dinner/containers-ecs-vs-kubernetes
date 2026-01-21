
# Kubernetes (kind) Post‑Mortem – Week 3

## Objective
Build a local Kubernetes cluster using **kind**, deploy an application, expose it via Services and Ingress, and understand request flow.

---

## What Was Done (Chronological)

1. Installed Docker, kubectl, and kind inside WSL
2. Created a kind cluster
3. Installed nginx‑ingress controller
4. Built a local Docker image and loaded it into kind
5. Deployed application using Deployment
6. Exposed application using a ClusterIP Service
7. Attempted to access app via Ingress and LoadBalancer
8. Debugged networking issues across host, WSL, Docker, and Kubernetes

---

## Mistakes Made 

### 1. Treating kind like a cloud provider
- Expected `LoadBalancer` to work automatically
- Assumed an external IP would appear

**Reality:** kind has no cloud provider → LoadBalancer stays `pending`

---

### 2. DNS confusion across Windows, WSL, and Kubernetes
- Added host entry on Windows but tested inside WSL
- Expected DNS to magically sync

**Reality:** WSL has its own `/etc/hosts`

---

### 3. Misunderstanding NodePort
- Tried curling `localhost:<nodeport>`
- Ignored that kind nodes run inside Docker containers

**Reality:** NodePort is exposed on the **node container**, not your host

---

### 4. Ingress without a working entry point
- Ingress rules were correct
- Ingress controller was running
- But traffic never reached it

**Reality:** No external path into the cluster was properly wired

---

### 5. Mental model gap
- Confused:
  - Pod vs Node
  - Node vs Machine
  - Service vs Ingress
  - Cluster vs Docker network

---

## What Was Done Right

- Correct Deployment configuration
- Correct Service selector and endpoints
- Health probes properly configured
- Verified pod readiness
- Used `kubectl describe`, `get endpoints`, and logs properly

---

## Key Resolutions

### ✅ Service Debugging
Confirmed service saw pods:
```
kubectl get endpoints wk3k8s-service
```

### ✅ Ingress Understanding
Ingress is **not magic**
It is:
```
Ingress → Ingress Controller → Service → Pod
```

### ✅ kind Reality Check
kind = Docker containers pretending to be nodes

---

## Lessons Learned

1. Kubernetes networking is **virtualized on top of Docker networking**
2. Services do not expose apps externally
3. Ingress needs a real entry point
4. Cloud providers hide 70% of this pain
5. Debugging Kubernetes requires **layer‑by‑layer thinking**

