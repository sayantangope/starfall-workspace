# starfall-infra

AWS CDK (Python) for **Starfall**. Owns every AWS resource and decides which versions of the other repos are live, via `versions.json`.

| Stack | Resources |
|---|---|
| `StarfallFoundation` | ECR repos, CodeArtifact (`starfall/python`), artifacts bucket, GitHub OIDC roles for each repo |
| `StarfallData` | S3 data bucket (KMS, EventBridge notifications), DynamoDB single table, KMS key |
| `StarfallCompute` | Step Functions `starfall-run`: Distributed Map of engine shards → aggregator; SQS DLQ; X-Ray |
| `StarfallApi` | API Gateway REST + Cognito authorizer (admin/planner/viewer), API Lambda, EventBridge → SNS alerts |
| `StarfallWeb` | Private S3 site bucket, CloudFront with origin access control |

## First deploy
```bash
pip install -r requirements.txt && npm i -g aws-cdk
cdk bootstrap
cdk deploy StarfallFoundation -c deploy_app=false -c github_org=<your-org>
# set each repo's AWS_* variables from the role ARNs in the stack outputs/console,
# tag v0.1.0 in starfall-engine, starfall-api, starfall-web, then:
cdk deploy --all
```

## Releasing a new version
Open a PR that edits `versions.json`. CI posts a `cdk diff`; merging deploys it.
