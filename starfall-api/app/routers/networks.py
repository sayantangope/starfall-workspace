from fastapi import APIRouter, HTTPException
from starfall_engine.models import Network
from starfall_engine.network import validate

router = APIRouter(prefix="/networks", tags=["networks"])


@router.post("/validate")
def validate_network(net: Network):
    """Validate a network with the engine's own rules (same code as the workers)."""
    problems = validate(net)
    if problems:
        raise HTTPException(status_code=422, detail=problems)
    return {"ok": True, "nodes": len(net.nodes), "lanes": len(net.lanes)}


@router.post("/upload-url")
def upload_url():
    # TODO: return an S3 presigned PUT scoped to org=<org_id>/ (org from Cognito JWT)
    raise HTTPException(status_code=501, detail="not implemented")
