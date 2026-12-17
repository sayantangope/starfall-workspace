"""Network and scenario schema. This file is the contract shared with starfall-api.

Run `python -m starfall_engine.export_schemas` to write JSON Schema files to schemas/.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator

NodeType = Literal["supplier", "factory", "dc", "customer"]


class Dist(BaseModel):
    """A non-negative random quantity. std=0 means deterministic."""
    mean: float = Field(ge=0)
    std: float = Field(default=0, ge=0)


class Make(BaseModel):
    capacity: float = Field(ge=0, description="units per day")
    unit_cost: float = Field(default=0, ge=0)


class ReorderPolicy(BaseModel):
    s: float = Field(ge=0, description="reorder point (inventory position)")
    S: float = Field(ge=0, description="order-up-to level")

    @model_validator(mode="after")
    def _s_le_S(self):
        if self.s > self.S:
            raise ValueError("reorder point s must be <= order-up-to level S")
        return self


class Product(BaseModel):
    id: str
    type: Literal["raw", "component", "finished"]
    bom: dict[str, float] = Field(default_factory=dict, description="component id -> qty per unit")


class Node(BaseModel):
    id: str
    type: NodeType
    makes: dict[str, Make] = Field(default_factory=dict)
    inventory: dict[str, float] = Field(default_factory=dict)
    policy: dict[str, ReorderPolicy] = Field(default_factory=dict)
    demand: dict[str, Dist] = Field(default_factory=dict, description="customers only")
    holding_cost: float = Field(default=0, ge=0)
    priority: int = Field(default=1, ge=1)


class Lane(BaseModel):
    src: str
    dst: str
    product: str
    lead_time: Dist
    capacity: float = Field(ge=0, description="units per day")
    cost: float = Field(default=0, ge=0, description="cost per unit")
    role: Literal["primary", "backup"] = "primary"
    activation_delay: int = Field(default=0, ge=0, description="days before a backup lane can ship")


class Network(BaseModel):
    name: str = "network"
    products: list[Product]
    nodes: list[Node]
    lanes: list[Lane]


DisruptionType = Literal[
    "supplier_failure", "facility_shutdown", "transport_interruption",
    "demand_surge", "inventory_shortage", "capacity_reduction",
]


class Duration(BaseModel):
    dist: Literal["fixed", "triangular", "uniform"] = "fixed"
    value: float | None = None
    min: float | None = None
    mode: float | None = None
    max: float | None = None


class Disruption(BaseModel):
    type: DisruptionType
    target: str = Field(description="node id, or 'src->dst' for a lane")
    start: int = Field(ge=0)
    duration: Duration
    factor: float = Field(default=0, ge=0, description="multiplier applied while active")


StrategyType = Literal["switch_supplier", "reallocate_inventory", "reroute",
                       "prioritise_orders", "expedite"]


class Strategy(BaseModel):
    type: StrategyType
    params: dict = Field(default_factory=dict)
    reaction_delay: int = Field(default=2, ge=0)


class Scenario(BaseModel):
    name: str
    network: str = Field(description="path or id of the network")
    horizon_days: int = Field(default=90, ge=1)
    n_runs: int = Field(default=100, ge=1)
    master_seed: int = 42
    disruptions: list[Disruption] = Field(default_factory=list)
    strategies: list[Strategy] = Field(default_factory=list)
