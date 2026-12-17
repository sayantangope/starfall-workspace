"""Simulation data plane: validate -> Distributed Map of engine shards -> aggregate."""
from aws_cdk import Duration, Stack
from aws_cdk import aws_lambda as lambda_
from aws_cdk import aws_sqs as sqs
from aws_cdk import aws_stepfunctions as sfn
from aws_cdk import aws_stepfunctions_tasks as tasks
from constructs import Construct


class ComputeStack(Stack):
    def __init__(self, scope: Construct, cid: str, *, data, foundation, engine_tag: str, api_tag: str, **kw):
        super().__init__(scope, cid, **kw)
        env = {"STARFALL_TABLE": data.table.table_name, "STARFALL_DATA_BUCKET": data.bucket.bucket_name}

        self.dlq = sqs.Queue(self, "ShardDlq", retention_period=Duration.days(14),
                             encryption=sqs.QueueEncryption.KMS_MANAGED)

        worker = lambda_.DockerImageFunction(
            self, "Worker",
            code=lambda_.DockerImageCode.from_ecr(foundation.engine_repo, tag_or_digest=engine_tag),
            memory_size=2048, timeout=Duration.minutes(15), environment=env,
            tracing=lambda_.Tracing.ACTIVE, dead_letter_queue=self.dlq)
        aggregator = lambda_.DockerImageFunction(
            self, "Aggregator",
            code=lambda_.DockerImageCode.from_ecr(foundation.api_repo, tag_or_digest=api_tag,
                                                  cmd=["app.aggregator.handler.handler"]),
            memory_size=1024, timeout=Duration.minutes(5), environment=env, tracing=lambda_.Tracing.ACTIVE)
        for fn in (worker, aggregator):
            data.bucket.grant_read_write(fn)
            data.table.grant_read_write_data(fn)

        shard = tasks.LambdaInvoke(self, "RunShard", lambda_function=worker, payload_response_only=True,
                                   retry_on_service_exceptions=True)
        shard.add_retry(errors=["States.TaskFailed"], max_attempts=2, backoff_rate=2,
                        interval=Duration.seconds(5))

        fan_out = sfn.DistributedMap(self, "MonteCarloShards", max_concurrency=50,
                                     items_path="$.shards", tolerated_failure_percentage=5,
                                     result_path="$.shard_results")
        fan_out.item_processor(shard)

        aggregate = tasks.LambdaInvoke(self, "Aggregate", lambda_function=aggregator,
                                       payload_response_only=True)

        self.state_machine = sfn.StateMachine(
            self, "RunWorkflow", state_machine_name="starfall-run",
            definition_body=sfn.DefinitionBody.from_chainable(fan_out.next(aggregate)),
            tracing_enabled=True, timeout=Duration.hours(2))
