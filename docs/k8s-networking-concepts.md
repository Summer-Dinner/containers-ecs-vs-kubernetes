# Kubernetes Networking Model (The Real System)
## The Core Truth:

Every Pod gets its own IP address.

And every Pod can talk to every other Pod directly, without NAT.

That’s the Kubernetes networking rule.

---

## The 3 Networking Layers You Must Know

### 1. Pod Network (Pod-to-Pod)
Each pod gets an IP.

Example:
```
Pod A → 10.244.0.10
Pod B → 10.244.0.11
```

They can talk directly:
```
10.244.0.10:5000 → 10.244.0.11:5000
```
No NAT, no port mapping.
That’s the rule.

---

### 2. Service Network (Pod Discovery & Load Balancing)

Pods are ephemeral.

So Kubernetes created Services to give pods:

✅ a stable IP
✅ a stable DNS name
✅ load balancing

Example:
```
Service: wk3k8s-service
ClusterIP: 10.96.0.1
``` 
Service will always stay at ``10.96.0.1``.

---

### How does Service work?

A Service is like a **virtual IP + a list of pod endpoints**.

When you call the service:
```
10.96.0.1:5000
```

Kubernetes sends it to one of the pod IPs:
```
10.244.0.10:5000
10.244.0.11:5000
```
---

## 3. External Access (How the outside world reaches the cluster)

There are **4 main ways**:

## 🔹 ClusterIP (Default)

- Only reachable inside the cluster

- Used for internal communication

Example:
```
kubectl get svc
NAME             TYPE        CLUSTER-IP
wk3k8s-service   ClusterIP   10.96.0.1
```

This is used when:

- App talks to DB inside cluster

- Microservices talk to each other

---

## 🔹 NodePort

Exposes service on a port on each node.

Example:
```
NodePort: 32711
```

So you can access:
```
http://<node-ip>:32711
```

Even from outside the cluster.

But this is not production-level because it uses random high ports.

---

## 🔹 LoadBalancer

Creates a cloud provider load balancer.

This is how AWS ELB, Azure LB, GCP LB works.

It maps to a Service, and routes traffic to nodes.

In kind/minikube, **LoadBalancer won’t work by default** because you don’t have a cloud provider.

---

## 🔹 Ingress (The real production way)

Ingress routes HTTP/HTTPS traffic to services.

You need:

- **Ingress Resource**

- **Ingress Controller** (nginx, traefik, etc.)

Ingress uses rules:
```
host: wk3k8s.local
path: /
service: wk3k8s-service
```

---

## ✅ The Big Picture (Real Request Flow)
External traffic path
```
Browser
   ↓
Ingress Controller (nginx)
   ↓
Service (ClusterIP)
   ↓
Pod
```
---

## 🔥 Why you couldn’t curl your service

Because:

- Your Ingress Controller wasn’t ready

- The service was not exposed correctly

- The service type was LoadBalancer (which doesn’t work in kind)

- Your host file was pointing to localhost

That’s why you got:
```
connection refused
```

---

## 🔥 Why LoadBalancer didn’t work in kind

Because LoadBalancer requires a cloud provider that can create an external LB.

In kind:

- LoadBalancer stays in pending

- No external IP

## ✅ The Correct Way to Test Ingress in kind
### 1. Use NodePort

Expose the ingress controller using NodePort

### 2. Or use ``kind loadbalancer`` add-on

There are ways to make LoadBalancer work in kind, but it’s not default.

---

### 🔥 Kubernetes Networking Rules (Memorize these)
#### Rule 1

**Pod IPs are routable inside cluster**

#### Rule 2

**Services provide stable access to pods**

#### Rule 3

**Ingress routes external HTTP/HTTPS to services**