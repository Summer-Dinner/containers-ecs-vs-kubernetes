# ECS Failure Injection: Observations and Outcome

##  Project Overview
This project demonstrates the deployment of a containerized Flask application across two distinct orchestration environments: **AWS ECS (Fargate)** and **Local Kubernetes (k8s)**. The objective is a comparative analysis of scaling, self-healing, and operational complexity.

---

## 🌩️ AWS ECS Deployment (Fargate)
### Architecture Decisions
* **Why ECS/Fargate?** Provides a serverless, managed experience that integrates deeply with the AWS ecosystem (IAM, CloudWatch) without control plane management.
* **Why ALB?** Operates at Layer 7 to provide path-based routing and seamless integration with ECS Target Groups.

### Technical Specifications
* **Container Port:** 5000 (Flask)
* **IAM Security:** 
    - **Task Execution Role:** Used by the ECS agent to pull images (ECR) and send logs (CloudWatch).
  * **Task Role:** Grants the application itself permissions to other AWS services (S3, DynamoDB).
* **Health Checks:** Configured via Target Group on port 5000.

---

## Failures

### 1. The Kill-and-recover test (Self-Healing)
- **What I broke**: I manually terminated a running Fargate task through the ECS Console while the Service was in a RUNNING state.

- **What happened**: The Task status immediately moved to DEPROVISIONING. The Application Load Balancer (ALB) detected the target was missing and began returning 502 Bad Gateway for a few seconds.

- **How ECS/ALB reacted**:  **ECS Service Scheduler**: Noticed the "Desired Count" (0) no longer matched the "Running Count" (1).
  - **Orchestrator**: Automatically triggered a new Task provision.

  - **ALB**: Once the new Task passed the HealthCheckGracePeriod, the ALB registered the new IP and resumed traffic routing.

- **How I fixed it**: No manual fix was required. This test validated the High Availability configuration of the ECS Service.

- **What I learned**: ECS isn't just a "launcher"; it’s a state enforcer. It continuously monitors the cluster to ensure the actual state matches my defined configuration.


### 2. The "Scale-to-Two" Test (Capacity & Distribution)
- **What I broke:** I manually updated the Service configuration to increase the Desired Tasks from 1 to 2.

- **What happened:** ECS launched a second container in a different Availability Zone (AZ). For a brief moment, the Target Group showed one Healthy target and one Initial target.

- **How ECS/ALB reacted:** **ALB**: As soon as the second target moved to Healthy, the ALB began distributing traffic using the Round-Robin algorithm.

- **How I fixed it**: I observed the logs to ensure traffic was hitting both Task IDs.

**What I learned (Round-Robin Behavior):**

I learned that Round-Robin is the default "fair" distribution method. It treats all targets as equal, regardless of their CPU/Memory load.

**DOP-C02 Insight**: In a production DevOps environment with "heavy" requests, I would consider Least Outstanding Requests instead of Round-Robin to prevent "hot spotting" on a single container.

---
### Summary of Lessons Learned
|Failure Scenario|Concept Validated|DevOps Pro Relevance
|:---|:---|:---
|Manual Termination|	Self-Healing	|Demonstrates "Infrastructure as Code" state enforcement.
|Scaling Out|	Elasticity|	Validates ALB Target Group registration and AZ spread.
|Traffic Distribution|Load Balancing|Understanding Round-Robin vs. Least Outstanding

---

## 🛠️ Troubleshooting Log
### Case 1: ALB Timeout (Security Groups)
* **Issue:** Site unreachable via ALB DNS.
* **Diagnosis:** Connection hung on `curl -Iv`.
* **Fix:** Corrected the **ECS Task Security Group** to allow inbound traffic on port 5000 specifically from the **ALB Security Group ID**.

### Case 2: 504 Gateway Time-out
* **Issue:** Connection established but no response.
* **Resolution:** Verified Flask was listening on `0.0.0.0` (not localhost) and confirmed the Target Group health check port matched the application port (5000).

---
