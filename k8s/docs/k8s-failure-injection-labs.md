
# Kubernetes Failure Injection Lab — Observations & Outcomes

This document records **intentional failures introduced** into a Kubernetes (kind) cluster to understand self-healing, health checks, and traffic behavior.

---

## FAILURE LAB 1 — Kill a Pod (Baseline Sanity Check)

### Action
```bash
kubectl get pods
kubectl delete pod wk3k8s-5c48fc7c66-8phvw
```

### Observation
- Pod disappeared immediately
- New pod created with a **different name**
- Existing pod continued serving traffic

### Outcome
- Deployment reconciled desired state
- Service continued to work
- No downtime (or <1s blip)

---

## FAILURE LAB 2 — Kill the Application Process (Inside the Pod)

### Preparation (install tools)
```bash
kubectl exec -it <pod-name> -- /bin/bash
apt-get update && apt-get install -y procps
```

### Action
```bash
kubectl exec -it wk3k8s-5c48fc7c66-dlq88 -- pkill -f python
```

### Observation
- Container terminated and restarted
- Pod name stayed the same
- `RESTARTS` count incremented

### Outcome
- kubelet restarted container
- Pod remained scheduled
- Brief traffic pause

---

## FAILURE LAB 3 — Break Liveness Probe (Self-Healing)

### Action
```bash
kubectl edit deployment wk3k8s
```
Changed liveness probe path to an invalid endpoint.

### Observation
- Repeated liveness probe failures
- Container killed and restarted by kubelet

### Outcome
- Pod repeatedly restarted
- Eventually replaced
- Deployment maintained desired replicas

---

## FAILURE LAB 4 — Break Readiness Probe (User Protection)

### Action
```bash
kubectl edit deployment wk3k8s
```
Changed readiness probe path to an invalid endpoint.

### Observation
```bash
kubectl get endpoints wk3k8s-service
```

- Pod stayed Running
- Pod marked **NotReady**
- Service removed pod from endpoints

### Outcome
- No traffic sent to unhealthy pod
- Users protected
- Pod not restarted

---

## FAILURE LAB 5 — Kill the Ingress Controller

### Action
```bash
kubectl delete pod -n ingress-nginx -l app.kubernetes.io/name=ingress-nginx
```

### Observation
- Application pods still running
- Service endpoints intact
- Ingress stopped routing traffic

### Outcome
- External access failed temporarily
- Ingress controller recreated automatically
- App unaffected

---

## Key Lessons

- Deployments enforce desired state
- Liveness protects the platform
- Readiness protects users
- Services route only to Ready pods
- Ingress is infrastructure, not your app

---

## Final Takeaway

Kubernetes doesn’t prevent failure.  
It **controls the blast radius**.
