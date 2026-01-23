# Experiment: Drift Detection & State Conflict

### Objective
To observe how CloudFormation reacts when the "Source of Truth" (the code) disagrees with the "Real World" (the AWS Console).

#### Steps Taken:
- **Manual Intervention**: Deleted the MyAppRole IAM role and modified S3 bucket versioning directly in the console.

- **Drift Identification**: Ran a Drift Detection scan which flagged the stack as DRIFTED.

- The **Crash** Test: Attempted to deploy a stack update (BuildNumber 999).

**The Result:**
The deployment failed with a 404 Not Found error. CloudFormation attempted to reference the Arn of the deleted role to perform the update. When it failed, it attempted to Rollback, but the rollback also failed because the "previous state" relied on the resource I had deleted.

**Key Takeaway for DevOps:**
This experiment proves that Manual Changes are Technical Debt. CloudFormation is a stateful service; when you break the 'automation contract' by making manual changes, you risk putting your infrastructure into an unrecoverable state.

---
#### Mapping to AWS DevOps Pro
In the exam, you will be asked how to handle drift. This lab reinforces:

- **CloudFormation Drift Detection**: Using it to identify "Out of Band" changes.

- **Stack Policies**: How to prevent accidental deletion of resources like roles or databases.

- **Termination Protection**: Ensuring critical infrastructure isn't deleted by mistake.