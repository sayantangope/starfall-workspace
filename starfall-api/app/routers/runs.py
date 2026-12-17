from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/runs", tags=["runs"])


@router.post("/{scenario_id}", status_code=202)
def start_run(scenario_id: str):
    # TODO: dedupe on config_hash+seed+engine_version, then Step Functions StartExecution
    raise HTTPException(status_code=501, detail="not implemented")


@router.get("/{run_id}")
def get_run(run_id: str):
    # TODO: read run status/progress from DynamoDB
    raise HTTPException(status_code=501, detail="not implemented")
