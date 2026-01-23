# ECS Fargate + ALB Deployment Post‑Mortem

## Objective
Deploy a **publicly accessible Flask application** on **Amazon ECS using Fargate**, fronted by an **Application Load Balancer**, with **no EC2 instances** and proper AWS best practices.

---

## Final Architecture

```
Internet
   |
   v
Application Load Balancer (HTTP :80)
   |
   v
Target Group (IP-based, port 5000, /health)
   |
   v
ECS Fargate Service
   |
   v
Flask Container (port 5000)
```

---

## Step-by-Step Breakdown

### 1. Application Preparation
- Flask app configured to listen on:
  ```python
  app.run(host="0.0.0.0", port=5000)
  ```
- Health endpoint added:
  ```python
  @app.route("/health")
  def health():
      return "App is Up", 200
  ```

Why:
- Containers must bind to `0.0.0.0`
- ALB health checks require a stable 200 OK endpoint

---

### 2. Containerization
- Dockerfile created for Flask app
- Image built and tested locally
- Image pushed to **Amazon ECR**

Key validation:
- Container starts
- App remains running
- Port 5000 exposed correctly

---

### 3. IAM Setup
- **ECS Service-Linked Role** (`AWSServiceRoleForECS`) created
- **Execution Role** used for:
  - Pulling image from ECR
  - Writing logs to CloudWatch
- **Task Role** reserved for app-level AWS access

Important:
- Service-linked role is AWS-managed and must not be customized

---

### 4. ECS Cluster
- ECS Cluster created with **FARGATE** capacity only
- No EC2 instances involved
- Cluster acts as a logical boundary, not compute

---

### 5. Task Definition (Core Component)
Defined:
- Launch type: FARGATE
- Network mode: `awsvpc`
- CPU / Memory: valid Fargate combination
- Container image from ECR
- Port mapping: 5000
- CloudWatch Logs enabled
- Execution role + Task role attached

Key Insight:
> If the task cannot run standalone, the service will never stabilize.

---

### 6. Manual Task Run (Validation Step)
- Task launched manually in the cluster
- Confirmed:
  - Task enters RUNNING state
  - No restarts
  - Logs visible in CloudWatch

Purpose:
- Validate runtime correctness before adding load balancing

---

### 7. Target Group (Correct Type)
Initial mistake:
- VPC Lattice target group (incorrect)

Final configuration:
- **EC2 Target Group**
- Target type: **IP**
- Protocol: HTTP
- Port: 5000
- Health check path: `/health`
- VPC: same as ECS

Why IP-based:
- Fargate tasks use ENIs, not EC2 instances

---

### 8. Application Load Balancer
Configuration:
- Type: Application Load Balancer
- Scheme: Internet-facing
- Subnets: Public subnets with IGW route
- Listener:
  - HTTP :80
  - Forward to target group (port 5000)

Critical Fix:
- ALB must listen on **80**, not 5000
- Backend port and frontend port are separate concerns

---

### 9. Security Groups

#### ALB Security Group
- Inbound: HTTP 80 from `0.0.0.0/0`
- Outbound: Allow all

#### ECS Task Security Group
- Inbound: TCP 5000 from **ALB SG only**
- Outbound: Allow all

Purpose:
- Prevent direct internet access to containers
- Enforce ALB-only ingress

---

### 10. ECS Service
- Launch type: FARGATE
- Desired count: 1
- Network:
  - Same VPC
  - Appropriate subnets
  - Task security group
- Load balancing:
  - Attached to ALB
  - Registered with target group

Result:
- Task registers as healthy
- Service stabilizes
- Application accessible via ALB DNS

---

## Key Lessons Learned

### 1. ALB vs Backend Ports
- ALB listens on standard public ports
- Forwards internally to app-specific ports

### 2. Health Checks Are Authoritative
- Failing health checks kill tasks
- ECS trusts the load balancer over your app

### 3. Task Definition Comes First
- Service cannot invent workloads
- Blueprint must exist before orchestration

### 4. Fargate Changes Everything
- No EC2
- No instance-based target groups
- IP-based routing only

### 5. Validate in Layers
- Container → Task → ALB → Service
- Never debug multiple layers at once

---

## Final State
- Public Flask application reachable via ALB DNS
- ECS service stable
- Health checks passing
- No EC2 instances used

---

## Next Hardening Steps
- Move tasks to private subnets + NAT
- Enable HTTPS (ACM)
- Scale service to multiple tasks
- Infrastructure as Code (Terraform)

---

End of document.
