import hashlib
import json

from fastapi import APIRouter
from starfall_engine.models import Scenario

router = APIRouter(prefix="/scenarios", tags=["scenarios"])


def config_hash(scn: Scenario) -> str:
    return hashlib.sha256(json.dumps(scn.model_dump(), sort_keys=True).encode()).hexdigest()[:16]


@router.post("")
def create_scenario(scn: Scenario):
    # TODO: persist to DynamoDB (PK=ORG#<org>, SK=SCN#<id>)
    return {"name": scn.name, "config_hash": config_hash(scn)}
