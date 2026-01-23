# Project Overview

This project demonstrates the deployment of a containerized Flask application across two distinct orchestration environments: AWS ECS (Fargate) and Local Kubernetes (k8s). Rather than a simple "hello world," this project serves as a comparative analysis of scaling behavior, self-healing capabilities, and operational overhead between managed cloud services and raw container orchestration.

---

## Architecture
- ECS Cluster
- Task Definition
- Service
- ALB + Target Group
- Kubernetes Deployment
- Kubernetes Service

---

### ECS Deployment (AWS)
**Infrastructure Decisions**

- **ECS:** It provides a highly opinionated, "AWS-native" way to manage containers that integrates deeply with IAM and CloudWatch without the management overhead of a K8s control plane.

- **Fargate:** To achieve a serverless posture. Fargate removes the need to manage EC2 instances, allowing a focus on the application layer while AWS handles patching and provisioning.

- **ALB:** The Application Load Balancer operates at Layer 7, allowing for path-based routing and seamless integration with ECS Service discovery and Target Groups

**Technical Specifications**
- **Container Port**: The Flask application listens on Port 5000.

- **Health Checks**: Managed via the ALB Target Group. The ALB sends periodic HTTP requests to the `/health` endpoint. If a container fails to respond with a ``200 OK`` within the defined threshold, ECS drains the target and spins up a fresh replacement.

**Security: IAM Roles**
In this architecture, we distinguish between two critical roles:

- **Task Execution Role:** Used by the ECS agent to pull the Docker image from ECR and send logs to CloudWatch. **(Permissions for the infrastructure)**.

- **Task Role**: Used by the Flask application itself to interact with other AWS services like S3 or DynamoDB. **(Permissions for the application)**.

- ***Why separate them***: To follow the **Principle of Least Privilege (PoLP)**, ensuring the application code cannot access infrastructure-level permissions

---

### Kubernetes Deployment (Local)
**Orchestration Logic**
- **The Deployment:** Acts as a declarative wrapper for Pods. It ensures the Desired State is always met (e.g., "always keep 3 replicas running").

- **Self-Healing**: If a Pod is deleted or crashes, the K8s Controller identifies a mismatch between the current and desired state, immediately triggering the scheduler to recreate the Pod.

- **Service Type**: Used ClusterIP . This provides a stable IP/Port to access the ephemeral Pods.

- **Traffic Flow**: External Traffic → Ingress → K8s Service → Pod (via Label Selectors). This decouples the network endpoint from the individual Pod IP addresses.

---
### ECS vs Kubernetes — Practical Comparison
| Feature | AWS ECS (Fargate) | Kubernetes (Local) |
|:---| :--- | :---
| **Operational Complexity** | **"Set and Forget."** You define a Task, and AWS handles the rest. No control plane to patch or nodes to drain. | **High**. Even with managed EKS, you manage "Add-ons" (CoreDNS, VPC CNI, Kube-proxy). Updates are a "forced march" every few months.
|**Visibility**|AWS-Native. Logs go to CloudWatch, metrics to Container Insights. It’s seamless but can feel like a "black box" when deep-diving into network issues.|**Infinite**. You can use kubectl exec, Lens, or Prometheus/Grafana. You see everything, but you also have to set up everything
|**Failure Handling**|**Binary**. If a container fails health checks, ECS kills it and starts a new one. Simple, but less nuance for complex "readiness" vs "liveness."|**Sophisticated**. K8s has nuanced Probes (Liveness, Readiness, Startup). It handles complex cascading failures better through specialized Controllers.
|**Ease of Use**|High. If you know AWS (IAM, VPC, ALB), you know ECS. The learning curve is a small hill.|**Low (Initially)**. The learning curve is a mountain. You need to learn YAML, API versions, RBAC, and the "K8s way" of thinking



### Comparative Insights
| Feature | AWS ECS (Fargate) | Kubernetes (Local) |
|:---| :--- | :---
| **Complexity** | Lower (Managed) | Higher (Config-heavy)
|**Scaling** | Slower (Infrastructure provision) | Near-instant (Local)
|**Self-Healing**|Managed by ECS Service|Managed by K8s Controller
|**Network**|AWS VPC / Target Groups|K8s Services / CNI

---

### Failure Injection & Observations
**K8S**
[View the K8S Configuration Details](./k8s/docs/k8s-failure-injection-labs.md)

**ECS**
[View the ECS Configuration Details](./ecs/docs/ecs-failure-injections.md)

---
### Exam & Real-World Relevance
This project was intentionally designed to bridge the gap between theoretical cloud architecture and the hands-on requirements of the **AWS Certified DevOps Engineer – Professional** exam

#### Mapping to AWS DevOps Pro Domains
The implementation of this dual-architecture directly maps to several key domains of the DOP-C02 exam:
- **SDLC Automation**: Implementing blue/green-style deployments by utilizing ECS Service updates and K8s rolling updates.
- **Monitoring and Logging**: Mapping container stdout to CloudWatch Logs via the awslogs driver in the ECS Task Definition.
- **Resiliency and Business Continuity**: Configuring multi-AZ deployments via ECS and testing the "self-healing" nature of K8s Pods versus ECS Task recycling.
- **Infrastructure as Code (IaC)**: Bridging the logic between AWS-specific Task Definitions and cloud-agnostic Kubernetes Manifests.

#### Reinforced Concepts
Building this project solidified several "High-Availability" (HA) concepts that are often tested but rarely felt until something breaks:

##### 1. Health Check Nuances
- **Reinforced**: The difference between an ALB Health Check (which determines if the target receives traffic) and a Docker/Container Health Check (which determines if the task is "Healthy" or should be killed).

##### 2. Orchestration Logic:
- **Reinforced**: How ECS handles the "deployment circuit breaker" compared to Kubernetes’ RollingUpdate strategy, specifically how traffic is drained before a container is terminated.

##### 3. Self-Healing Mechanisms:
- **Reinforced**: Seeing the K8s Control Plane instantly spin up a new Pod when a manual kubectl delete is triggered, versus the ECS Service Scheduler identifying a mismatch in "Desired Tasks" and triggering a new Fargate launch.

##### 4. Least Privilege Security:
- **Reinforced**: The critical distinction between the Task Execution Role (infrastructure/pulling images) and the Task Role (application/accessing AWS resources), a cornerstone of the Security domain in the Professional exam.
