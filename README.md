# Parking Fee API – CI/CD on AWS

A Python-based parking fee API deployed on AWS Lambda using an automated CI/CD pipeline.

Every push triggers code validation and automated tests. Changes pushed to the `main` branch are deployed to AWS using GitHub Actions and AWS SAM.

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

- **Application:** Python 3.13
- **Cloud:** AWS Lambda, API Gateway
- **Infrastructure as Code:** AWS SAM, CloudFormation
- **CI/CD:** GitHub Actions
- **Authentication:** AWS OIDC with temporary credentials
- **Monitoring:** CloudWatch Logs, Metrics, Alarms and Dashboard
- **Code Quality:** Ruff and Pytest

## API Endpoints

**Base URL:**

https://dg3b6dpf4f.execute-api.ap-south-1.amazonaws.com

| Endpoint | Description |
|---|---|
| `/` | Application information and deployed version |
| `/health` | Application health status |
| `/api/quote?minutes=95` | Calculate parking fee |

Example request:

```text
GET /api/quote?minutes=95
```

Example response:

```json
{
  "minutes": 95,
  "fee": 80,
  "currency": "INR"
}
```

## Parking Fee Calculation

- First 30 minutes are free.
- After the free period, parking is charged at INR 40 per started hour.
- The charge is capped at INR 300 per 24-hour period.
- Maximum accepted parking duration is 30 days.

## CI/CD Pipeline

1. A developer pushes code to GitHub.
2. GitHub Actions runs Ruff, Pytest and SAM validation.
3. Changes pushed to `main` trigger the deployment job.
4. GitHub OIDC provides temporary AWS credentials.
5. AWS SAM builds and deploys the application through CloudFormation.
6. A smoke test checks the deployed health endpoint and parking quote endpoint.

Pull requests and pushes to other branches run validation without deploying to production.

## Monitoring and Logging

CloudWatch provides visibility into application activity through:

- Lambda invocation and error metrics.
- Lambda execution duration.
- Custom `QuotesServed` metric.
- Structured application logs.
- CloudWatch dashboard.

**Dashboard:** `parking-api-dashboard`

**Log Group:** `/aws/lambda/parking-api-api`

## Deployment Environment

- **AWS Region:** `ap-south-1` (Mumbai)
- **Runtime:** Python 3.13
- **Architecture:** ARM64
- **Memory:** 128 MB
- **Timeout:** 10 seconds

## Running Tests Locally

Install the development dependencies:

```bash
pip install -r requirements-dev.txt
```

Run linting:

```bash
ruff check .
```

Run automated tests:

```bash
pytest -v
```

Validate the SAM template:

```bash
sam validate --lint --region ap-south-1
```

## Repository Structure

```text
parking-api/
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── infra/
│   └── bootstrap.yaml
├── src/
│   └── app.py
├── tests/
│   └── test_app.py
├── .gitignore
├── pyproject.toml
├── requirements-dev.txt
├── template.yaml
└── README.md
```

## Key Highlights

- Automated CI/CD using GitHub Actions.
- Secure AWS authentication through OIDC.
- Infrastructure managed using AWS SAM and CloudFormation.
- Serverless API deployment on AWS Lambda.
- Automated deployment smoke tests.
- Application monitoring and logging using CloudWatch.
