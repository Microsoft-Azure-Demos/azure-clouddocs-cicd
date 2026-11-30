## 7. CI/CD Architecture – GitHub Actions

This project implements a Continuous Integration and Continuous Deployment (CI/CD) pipeline using **GitHub Actions**, **Azure Container Registry (ACR)** and **Azure Container Apps**.

The pipeline automates application testing, Docker image creation, image publishing and deployment.

### 7.1 Deployment Workflow

The pipeline is triggered by:
- Pushes to the `main` branch.
- Pull requests targeting the `main` branch.

For pull requests, the pipeline runs tests and builds the Docker image. For pushes to `main`, it additionally authenticates to Azure, pushes the image to ACR and deploys the updated application to Azure Container Apps.

**Pipeline execution sequence:**

1. **Checkout:** Download the repository source code.
2. **Set up Python:** Configure Python 3.12 and install dependencies.
3. **Testing:** Execute automated application tests using pytest.
4. **Docker Build:** Build the application image using the Dockerfile.
5. **Azure Authentication:** Authenticate to Azure using GitHub OpenID Connect (OIDC).
6. **ACR Authentication:** Authenticate Docker to Azure Container Registry.
7. **Image Publishing:** Tag and push the Docker image to ACR using the Git commit SHA.
8. **Deployment:** Update the existing Azure Container App with the newly published image reference.
9. **Container Startup:** Azure Container Apps pulls the new image from ACR and starts the updated application.

### 7.2 Image Versioning

Docker images are tagged using the Git commit SHA rather than the mutable `latest` tag.

Example:

`awudi18acr.azurecr.io/clouddocs:<GITHUB_COMMIT_SHA>`

This provides traceability between application source code, Docker images and deployed versions.

### 7.3 CI/CD Authentication

GitHub Actions authenticates to Azure using **OpenID Connect (OIDC)**.

This approach avoids storing long-lived Azure client secrets in GitHub repository secrets. Instead, GitHub exchanges a short-lived OIDC token for an Azure access token using a federated credential configured in Microsoft Entra ID.


### 7.4 Identity Management and Role-Based Access Control (RBAC)

The deployment architecture uses two separate identities to authenticate to Azure and access Azure Container Registry.

This separation follows the **Principle of Least Privilege**, ensuring that each identity has only the permissions required for its responsibility.

#### A. GitHub Actions Identity – `github-clouddocs-cicd`

**Identity type:** Microsoft Entra ID application / service principal

**Purpose:** Enables GitHub Actions to authenticate to Azure and perform CI/CD operations.

Authentication is implemented using OIDC with a federated credential. No client secret is required.

Assigned permissions:

| Azure Role | Scope | Purpose |
|---|---|---|
| AcrPush | Azure Container Registry (`awudi18acr`) | Allows GitHub Actions to push Docker images to ACR. |
| Container Apps Contributor | Container App (`clouddocs-app`) | Allows GitHub Actions to update the Container App configuration and deploy new image versions. |

#### B. Container App Identity – `clouddocs-acr-identity`

**Identity type:** User-assigned managed identity

**Purpose:** Enables Azure Container Apps to authenticate to Azure Container Registry when pulling container images.

Assigned permission:

| Azure Role | Scope | Purpose |
|---|---|---|
| AcrPull | Azure Container Registry (`awudi18acr`) | Allows Azure Container Apps to pull Docker images from ACR. |

This identity is attached to the Container App and configured for ACR image-pull authentication.

#### C. Separation of Responsibilities

The two identities have distinct responsibilities:

| Operation | Identity Used |
|---|---|
| GitHub Actions authenticates to Azure | `github-clouddocs-cicd` |
| Push Docker image to ACR | `github-clouddocs-cicd` |
| Update Azure Container App image reference | `github-clouddocs-cicd` |
| Pull Docker image from ACR | `clouddocs-acr-identity` |
| Run the container | Azure Container Apps platform |

**Important distinction:**

GitHub Actions tells Azure Container Apps which image version to deploy. Azure Container Apps uses its managed identity to authenticate to ACR, pull that image and run the updated container.


### 7.6 Deployment Verification

After a successful GitHub Actions workflow execution, the deployment can be verified using GitHub Actions and the Azure Portal.

#### A. GitHub Actions

Navigate to the repository's **Actions** tab and inspect the latest workflow run.

The following steps should complete successfully:

- Python tests
- Docker image build
- Azure OIDC authentication
- ACR authentication
- Docker image push
- Azure Container Apps deployment

#### B. Azure Container Registry

Navigate to:

**Azure Portal → Container Registries → awudi18acr → Repositories → clouddocs**

Verify that the newly pushed image exists.

Each image is tagged with its corresponding Git commit SHA.

#### C. Azure Container Apps

Navigate to:

**Azure Portal → Container Apps → clouddocs-app**

Verify:

- Application status is Running.
- The latest deployment has created or updated the expected revision, depending on revision mode.
- The active revision is using the newly deployed image tag.
- The application endpoint is accessible.

#### D. Application Health Check

Open the health endpoint:

`https://clouddocs-app.whiterock-f5d6a3c6.germanywestcentral.azurecontainerapps.io/health`

Expected response:

```json
{
  "status": "healthy"
}
```

The application can also be accessed through its public endpoint:

`https://clouddocs-app.whiterock-f5d6a3c6.germanywestcentral.azurecontainerapps.io/`

### 7.7 Troubleshooting

| Issue | Possible Cause | Resolution |
|---|---|---|
| Azure OIDC authentication fails | Incorrect federated credential configuration | Verify issuer, subject and audience in Microsoft Entra ID. |
| ACR authentication fails | Missing or incorrect AcrPush permission | Verify the GitHub Actions service principal's RBAC assignment on ACR. |
| Docker image push fails | Incorrect registry name or image tag | Verify the ACR login server and image reference. |
| Container App not found | Incorrect resource group, subscription or app name | Verify the Azure resource details and GitHub workflow parameters. |
| Container App deployment fails | Insufficient Azure permissions | Verify Container Apps Contributor assignment and any additional required read permissions. |
| Container fails to start | Image-pull failure or application configuration issue | Inspect Container App revision logs, registry authentication and container startup logs. |
| Application endpoint unavailable | Ingress or revision configuration issue | Check external ingress, active revision and replica status. |

**Note:** A successful GitHub Actions run confirms that the deployment command completed successfully. Application health should still be verified independently using the health endpoint.