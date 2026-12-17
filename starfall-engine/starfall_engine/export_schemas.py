"""Write JSON Schema for Network and Scenario to schemas/ (consumed by starfall-api)."""
import json
from pathlib import Path

from .models import Network, Scenario

if __name__ == "__main__":
    out = Path("schemas")
    out.mkdir(exist_ok=True)
    for model in (Network, Scenario):
        (out / f"{model.__name__.lower()}.schema.json").write_text(
            json.dumps(model.model_json_schema(), indent=2))
    print("schemas written")
