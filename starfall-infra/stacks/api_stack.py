from aws_cdk import CfnOutput, Duration, Stack
from aws_cdk import aws_apigateway as apigw
from aws_cdk import aws_cognito as cognito
from aws_cdk import aws_events as events
from aws_cdk import aws_events_targets as targets
from aws_cdk import aws_lambda as lambda_
from aws_cdk import aws_sns as sns
from constructs import Construct


class ApiStack(Stack):
    def __init__(self, scope: Construct, cid: str, *, data, compute, foundation, api_tag: str, **kw):
        super().__init__(scope, cid, **kw)

        pool = cognito.UserPool(self, "Users", self_sign_up_enabled=False,
                                sign_in_aliases=cognito.SignInAliases(email=True))
        for group in ("admin", "planner", "viewer"):
            cognito.CfnUserPoolGroup(self, f"Group-{group}", user_pool_id=pool.user_pool_id, group_name=group)
        client = pool.add_client("WebClient", auth_flows=cognito.AuthFlow(user_srp=True))

        api_fn = lambda_.DockerImageFunction(
            self, "ApiFn",
            code=lambda_.DockerImageCode.from_ecr(foundation.api_repo, tag_or_digest=api_tag),
            memory_size=1024, timeout=Duration.seconds(29), tracing=lambda_.Tracing.ACTIVE,
            environment={"STARFALL_TABLE": data.table.table_name,
                         "STARFALL_DATA_BUCKET": data.bucket.bucket_name,
                         "STARFALL_STATE_MACHINE_ARN": compute.state_machine.state_machine_arn})
        data.table.grant_read_write_data(api_fn)
        data.bucket.grant_read_write(api_fn)
        compute.state_machine.grant_start_execution(api_fn)

        authorizer = apigw.CognitoUserPoolsAuthorizer(self, "Auth", cognito_user_pools=[pool])
        rest = apigw.LambdaRestApi(
            self, "Rest", handler=api_fn, proxy=True,
            default_method_options=apigw.MethodOptions(authorizer=authorizer,
                                                       authorization_type=apigw.AuthorizationType.COGNITO),
            deploy_options=apigw.StageOptions(tracing_enabled=True, throttling_rate_limit=50,
                                              throttling_burst_limit=100))

        alerts = sns.Topic(self, "Alerts", topic_name="starfall-alerts")
        events.Rule(self, "RunFailed", event_pattern=events.EventPattern(
            source=["aws.states"], detail_type=["Step Functions Execution Status Change"],
            detail={"status": ["FAILED", "TIMED_OUT", "ABORTED"],
                    "stateMachineArn": [compute.state_machine.state_machine_arn]}),
            targets=[targets.SnsTopic(alerts)])

        CfnOutput(self, "ApiUrl", value=rest.url)
        CfnOutput(self, "UserPoolId", value=pool.user_pool_id)
        CfnOutput(self, "UserPoolClientId", value=client.user_pool_client_id)
