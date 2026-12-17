"""Step Functions state after the Distributed Map: merge shard partials into
P10/P50/P90 per metric and strategy, write aggregates/run=<id>/summary.json, update DynamoDB."""


def handler(event, context=None):
    return {"run_id": event.get("run_id"), "status": "not_implemented"}
