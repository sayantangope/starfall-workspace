import json
from pathlib import Path

from starfall_engine.cli import main

SCN = Path(__file__).parent.parent / "data" / "scenarios" / "chain4_chip_outage.json"


def test_run_writes_result(tmp_path):
    assert main(["run", str(SCN), "--out", str(tmp_path)]) == 0
    result = json.loads((tmp_path / "result.json").read_text())
    assert result["days"] == 60
