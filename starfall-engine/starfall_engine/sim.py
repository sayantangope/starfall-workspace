"""Daily time-stepped simulation. Skeleton: phases are wired, bodies are TODO.

Phase order per day (see docs in starfall hub repo):
  1 effective params (disruptions)  2 receive arrivals  3 customer demand
  4 fulfil orders  5 produce  6 replenish  7 supplier output  8 record
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .models import Network, Scenario


@dataclass
class Shipment:
    lane: int
    qty: float
    depart: int
    arrive: int


@dataclass
class State:
    inventory: dict[tuple[str, str], float] = field(default_factory=dict)   # (node, product) -> qty
    pipeline: list[Shipment] = field(default_factory=list)
    backorders: dict[tuple[str, str], float] = field(default_factory=dict)
    history: list[dict] = field(default_factory=list)


class Simulator:
    def __init__(self, net: Network, scenario: Scenario, seed: int):
        self.net = net
        self.scenario = scenario
        self.rng = np.random.default_rng(seed)
        self.state = State()
        for n in net.nodes:
            for p, q in n.inventory.items():
                self.state.inventory[(n.id, p)] = float(q)

    def run(self) -> State:
        for t in range(self.scenario.horizon_days):
            self.step(t)
        return self.state

    def step(self, t: int) -> None:
        eff = self.effective_params(t)
        self.receive_arrivals(t)
        self.generate_demand(t, eff)
        self.fulfil_orders(t, eff)
        self.produce(t, eff)
        self.replenish(t, eff)
        self.supplier_output(t, eff)
        self.record(t)

    # --- phases: TODO implement (Steps 3-5 of the build plan) ---
    def effective_params(self, t: int) -> dict:
        return {}

    def receive_arrivals(self, t: int) -> None:
        arrived = [s for s in self.state.pipeline if s.arrive == t]
        for s in arrived:
            lane = self.net.lanes[s.lane]
            key = (lane.dst, lane.product)
            self.state.inventory[key] = self.state.inventory.get(key, 0.0) + s.qty
        self.state.pipeline = [s for s in self.state.pipeline if s.arrive != t]

    def generate_demand(self, t: int, eff: dict) -> None: ...
    def fulfil_orders(self, t: int, eff: dict) -> None: ...
    def produce(self, t: int, eff: dict) -> None: ...
    def replenish(self, t: int, eff: dict) -> None: ...
    def supplier_output(self, t: int, eff: dict) -> None: ...

    def record(self, t: int) -> None:
        self.state.history.append({"day": t, "inventory": dict(self.state.inventory)})
