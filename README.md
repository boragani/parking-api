# Parking Fee API – CI/CD on AWS

A Python-based parking fee API deployed on AWS using an automated CI/CD pipeline.

Every GitHub push triggers automated validation and testing. Changes to `main` are deployed to AWS Lambda using GitHub Actions and AWS SAM.

## Architecture

```text
Git Push
   |
GitHub Actions
   |-- Ruff (Lint)
   |-- Pytest (Tests)
   |-- SAM Validate
   |
AWS OIDC Authentication
   |
SAM Build & Deploy
   |
AWS CloudFormation
   |
API Gateway -> Lambda
   |
CloudWatch Monitoring
```

## Technology Stack

- **Application:** Python
- **Cloud:** AWS Lambda, API Gateway
- **Infrastructure as Code:** AWS SAM, CloudFormation
- **CI/CD:** GitHub Actions
- **Authentication:** AWS OIDC (no stored AWS access keys)
- **Monitoring:** CloudWatch Logs, Metrics, Alarms and Dashboard

## API Endpoints

**Base URL:**  
https://dg3b6dpf4f.execute-api.ap-south-1.amazonaws.com

| Endpoint | Description |
|---|---|
| `/` | Application information and version |
| `/health` | Health status |
| `/api/quote?minutes=95` | Parking fee calculation |

Example response:

```json
{
  "minutes": 95,
  "fee": 80,
  "currency": "INR"
}
```

## CI/CD Pipeline

1. Developer pushes code to GitHub.
2. GitHub Actions runs linting, tests and SAM validation.
3. Changes on `main` trigger deployment.
4. GitHub OIDC provides temporary AWS credentials.
5. AWS SAM builds and deploys the application.
6. The deployed API is checked through a health endpoint.

## Monitoring

CloudWatch provides:

- Lambda invocations, errors and execution duration.
- Custom `QuotesServed` metric.
- Structured application logs.
- CloudWatch dashboard: `parking-api-dashboard`.

**Log Group:** `/aws/lambda/parking-api-api`

## Deployment Environment

- AWS Region: `ap-south-1` (Mumbai)
- Runtime: Python 3.13
- Architecture: ARM64
- Memory: 128 MB

## Repository Structure

```text
parking-api/
├── .github/workflows/
├── src/
├── infra/
├── template.yaml
├── requirements.txt
└── README.md
```

## Key Highlights

- Automated CI/CD pipeline.
- Secure AWS authentication using OIDC.
- Infrastructure managed as code.
- Serverless deployment.
- Application monitoring and observability.

