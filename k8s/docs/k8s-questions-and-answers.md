
# Kubernetes Q&A – Clarified

## Q: Is my machine the node?
**A:** No.
Your machine runs Docker.
Docker runs containers.
Those containers act as Kubernetes nodes.

---

## Q: What is a cluster?
**A:** A logical grouping of:
- Control‑plane nodes
- Worker nodes
- Pod network

---

## Q: What is the control‑plane?
**A:** A set of components:
- API Server
- Scheduler
- Controller Manager
- etcd

They usually run on **dedicated nodes** in production.

---

## Q: Should control‑plane nodes run pods?
**A:** In production: **No**
In dev/test: **Yes (by default)**

---

## Q: Where does nginx ingress run?
**A:** As pods on worker nodes (Deployment or DaemonSet)

---

## Q: Is DaemonSet a multi‑container Deployment?
**A:** No.
DaemonSet = **one pod per node**
Deployment = **N replicas anywhere**

---

## Q: How do control‑plane and workers connect?
**A:** Via:
- TLS certificates
- kubelet
- API server endpoints
- Shared Pod network (CNI)

---

## Q: Why is Kubernetes hard?
**A:** Because:
- Distributed systems
- Declarative config
- Asynchronous reconciliation
- Abstracted networking
- Hidden cloud magic

---

## Q: Why did ECS feel easier?
**A:** Because AWS did:
- Networking
- Load balancers
- Scheduling
- Health checks

Kubernetes exposes everything.
