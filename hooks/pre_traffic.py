"""CodeDeploy PreTraffic hook: health-check the new version before it gets traffic."""

import json
import os

import boto3

lambda_client = boto3.client("lambda")
codedeploy = boto3.client("codedeploy")


def handler(event, context):
    status = "Failed"
    try:
        reply = lambda_client.invoke(
            FunctionName=os.environ["NEW_VERSION"],
            Payload=json.dumps({"rawPath": "/health"}).encode(),
        )
        body = json.loads(reply["Payload"].read())
        if "FunctionError" not in reply and body.get("statusCode") == 200:
            status = "Succeeded"
        print(f"pre-traffic check: {status}: {body}")
    finally:
        # Always report back, otherwise the deployment hangs until it times out.
        codedeploy.put_lifecycle_event_hook_execution_status(
            deploymentId=event["DeploymentId"],
            lifecycleEventHookExecutionId=event["LifecycleEventHookExecutionId"],
            status=status,
        )
