"""Entry point for one Monte Carlo shard. Same code runs in Lambda and in Fargate.

Event: {"run_id", "scenario_s3", "network_s3", "strategy", "shard", "seeds": [...]}
TODO: download inputs from S3, run Simulator per seed, write Parquet to
s3://<results>/run=<id>/strategy=<s>/shard=<n>.parquet, return partial aggregates.
"""


def handler(event, context=None):
    return {"run_id": event.get("run_id"), "shard": event.get("shard"), "status": "not_implemented"}
