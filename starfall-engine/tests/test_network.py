from pathlib import Path

import pytest
from pydantic import ValidationError

from starfall_engine.models import ReorderPolicy
from starfall_engine.network import load_network, topo_order, validate

DATA = Path(__file__).parent.parent / "data"


def test_sample_network_is_valid():
    net = load_network(DATA / "chain4.json")
    assert validate(net) == []


def test_topological_order_runs_upstream_first():
    order = topo_order(load_network(DATA / "chain4.json"))
    assert order.index("SUP-CHIP") < order.index("PLANT") < order.index("DC") < order.index("CUST")


def test_missing_component_lane_is_reported():
    net = load_network(DATA / "chain4.json")
    net.lanes = [l for l in net.lanes if l.product != "ECU"]
    assert any("no inbound lane for component ECU" in p for p in validate(net))


def test_reorder_point_above_target_rejected():
    with pytest.raises(ValidationError):
        ReorderPolicy(s=10, S=5)
