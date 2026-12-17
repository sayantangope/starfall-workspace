"""EventBridge run.* events -> push to connected WebSocket clients (API Gateway Management API)."""


def handler(event, context=None):
    return {"forwarded": 0}
