
# Kubernetes (kind) – Commands Reference

This document lists **all critical commands** used to:
- install Kubernetes tooling
- create a kind cluster
- deploy an application
- expose it using Service and Ingress
- debug issues

---

## 1️⃣ Install Docker (WSL prerequisite)
```bash
sudo apt update
sudo apt install -y docker.io
sudo usermod -aG docker $USER
newgrp docker
```

Verify:
```bash
docker version
```

---

## 2️⃣ Install kubectl
```bash
curl -LO https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl
chmod +x kubectl
sudo mv kubectl /usr/local/bin/
```

Verify:
```bash
kubectl version --client
```

---

## 3️⃣ Install kind
```bash
curl -Lo kind https://kind.sigs.k8s.io/dl/v0.23.0/kind-linux-amd64
chmod +x kind
sudo mv kind /usr/local/bin/
```

Verify:
```bash
kind version
```

---

## 4️⃣ Create kind cluster
```bash
kind create cluster --name flask-k8s
```

Verify:
```bash
kubectl get nodes
```

---

## 5️⃣ Build application image
```bash
docker build -t wk3k8s:1.0 .
```

---

## 6️⃣ Load image into kind
```bash
kind load docker-image wk3k8s:1.0 --name flask-k8s
```

---

## 7️⃣ Deploy application
```bash
kubectl apply -f deployment.yaml
```

Verify:
```bash
kubectl get pods
kubectl describe pod <pod-name>
```

---

## 8️⃣ Create Service
```bash
kubectl apply -f service.yaml
```

Verify:
```bash
kubectl get svc
kubectl get endpoints wk3k8s-service
```

---

## 9️⃣ Install nginx ingress controller
```bash
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/kind/deploy.yaml
```

Verify:
```bash
kubectl get pods -n ingress-nginx
kubectl get svc -n ingress-nginx
```

---

## 🔟 Create Ingress
```bash
kubectl apply -f ingress.yaml
```

Verify:
```bash
kubectl get ingress
kubectl describe ingress
```

---

## 1️⃣1️⃣ Test connectivity
```bash
curl http://wk3k8s.local
```

If needed:
```bash
kubectl port-forward svc/wk3k8s-service 8080:80
curl http://localhost:8080
```

---

## 1️⃣2️⃣ Debugging commands (most used)

Pods:
```bash
kubectl get pods
kubectl logs <pod>
kubectl describe pod <pod>
```

Services:
```bash
kubectl get svc
kubectl get endpoints
```

Ingress:
```bash
kubectl describe ingress
kubectl logs -n ingress-nginx deploy/ingress-nginx-controller
```

Nodes:
```bash
kubectl get nodes
kubectl describe node <node>
```

---

## Final Note
If something doesn’t work:
1. Check Pod
2. Check Service endpoints
3. Check Ingress controller
4. Check entry point (NodePort / port-forward)
