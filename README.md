# Parking Fee API: CI/CD to AWS

A small Python API that calculates parking fees. Every commit is linted and tested by GitHub
Actions; commits on `main` are deployed to AWS Lambda with a canary release.

```
git push -> GitHub Actions: ruff, pytest, sam validate
                 | (main only, OIDC: no stored AWS keys)
                 v
            sam build + sam deploy (CloudFormation)
                 v
   CodeDeploy: pre-traffic health check -> 10% for 5 min -> 100%
                 v
   API Gateway -> Lambda "live" alias -> CloudWatch logs, metrics, alarm, dashboard
```

## Choices

| Choice | Why | Trade-off |
|---|---|---|
| Lambda + HTTP API | No servers to patch, very low cost at demo traffic | Cold starts; 15-minute execution limit |
| AWS SAM | Infrastructure is versioned with the code | AWS-specific |
| GitHub OIDC | Short-lived credentials, trust limited to this repo's `production` environment | One-time setup |
| CodeDeploy canary | A bad release is stopped before or during partial traffic | Each deploy takes over 5 minutes |
| Python standard library only | Nothing to package or patch in the app | Manual routing |

## Endpoints

- `/` page showing the running commit
- `/health` status and commit
- `/api/quote?minutes=95` fee in INR: first 30 minutes free, then 40 per started hour,
  capped at 300 per 24 hours

## Setup (once)

1. Create a **public** GitHub repository and push this folder to `main`. The first deploy job
   fails until the steps below are done. That is expected.
2. Get the two IDs: open `https://api.github.com/repos/OWNER/REPO` in a browser. `id` near the
   top is the repository ID; `owner.id` is the owner ID.
3. Sign in to AWS, pick region **Asia Pacific (Mumbai) ap-south-1**, open **CloudShell**,
   upload `infra/bootstrap.yaml`, and run (replace the four values):

   ```bash
   aws cloudformation deploy --stack-name parking-api-bootstrap \
     --template-file bootstrap.yaml --capabilities CAPABILITY_NAMED_IAM \
     --parameter-overrides GitHubOwner=OWNER GitHubOwnerId=111 GitHubRepo=REPO GitHubRepoId=222

   aws cloudformation describe-stacks --stack-name parking-api-bootstrap \
     --query "Stacks[0].Outputs" --output table
   ```
4. In the repository, under **Settings > Secrets and variables > Actions**:
   - Secret `AWS_ROLE_ARN` = the `RoleArn` output
   - Variable `ARTIFACT_BUCKET` = the `BucketName` output
5. Under **Settings > Environments > production** (create it if missing), limit deployment
   branches to `main`.
6. Under **Actions**, re-run the failed workflow. The URL appears in the run summary.

The first deploy creates the stack directly. The health check and canary apply from the second.

## Observe

CloudWatch > Dashboards > `parking-api-dashboard`. Logs: `/aws/lambda/parking-api-api`.

## Demonstrate rollback

Actions > CI/CD > **Run workflow** > tick `simulate_failure`. The pre-traffic check fails,
CodeDeploy stops the release, and the previous version keeps serving. The run shows red,
which is the expected result.

## Troubleshooting

| Error | Fix |
|---|---|
| `Not authorized to perform sts:AssumeRoleWithWebIdentity` | Check the four IDs and names (case matters), and that the repo is new enough to use ID-based subjects (created after 15 July 2026) |
| Bootstrap says the OIDC provider already exists | Delete the `GitHubOidcProvider` resource and set `Principal.Federated` to the existing provider's ARN |
| Stack is in `ROLLBACK_COMPLETE` | Delete the `parking-api` stack in CloudFormation, then re-run |
| `AccessDenied` on some action | The message names it; add it to the policy in `bootstrap.yaml` and repeat step 3 |

## Limitations and next steps

- The deploy role can create IAM roles named `parking-api-*`. Production use should add a
  permissions boundary.
- One environment only. Next: a staging stack with manual approval before production.
- Pin actions to commit SHAs.

## Cleanup

Delete the `parking-api` stack, empty the artifact bucket, then delete `parking-api-bootstrap`.
