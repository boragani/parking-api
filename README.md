# Parking Fee API: CI/CD to AWS

A Python API that calculates parking fees and is deployed to AWS Lambda through an automated CI/CD pipeline.

Every push to the GitHub repository triggers GitHub Actions to run code validation and tests. Changes pushed to the `main` branch are automatically deployed to AWS using GitHub Actions, AWS OIDC authentication, and AWS SAM.

```text
Git push
   |
   v
GitHub Actions
   |
   +--> Ruff (linting)
   +--> Pytest (automated tests)
   +--> SAM validation
   |
   v
AWS OIDC authentication
   |
   v
SAM build and deploy
   |
   v
AWS CloudFormation
   |
   v
API Gateway -> AWS Lambda
   |
   v
CloudWatch logs, metrics, alarms and dashboard
```

## Technology Choices

| Technology | Why |
|---|---|
| AWS Lambda | Serverless application hosting without managing servers |
| API Gateway HTTP API | Provides HTTP endpoints for the application |
| AWS SAM | Defines and deploys AWS infrastructure as code |
| GitHub Actions | Automates testing and deployment on code changes |
| GitHub OIDC | Provides temporary AWS credentials without storing long-lived AWS access keys |
| CloudWatch | Monitors application logs, invocations, errors and execution duration |
| Python | Implements the parking fee calculation API |
