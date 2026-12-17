"""Load and validate a network, and work out processing order."""
from __future__ import annotations

import json
from pathlib import Path

import networkx as nx

from .models import Network


class NetworkError(ValueError):
    pass


def load_network(path: str | Path) -> Network:
    return Network.model_validate(json.loads(Path(path).read_text()))


def build_graph(net: Network) -> nx.DiGraph:
    g = nx.DiGraph()
    for n in net.nodes:
        g.add_node(n.id, type=n.type)
    for lane in net.lanes:
        g.add_edge(lane.src, lane.dst, product=lane.product)
    return g


def validate(net: Network) -> list[str]:
    """Return a list of problems; empty means the network is usable."""
    problems: list[str] = []
    node_ids = {n.id for n in net.nodes}
    product_ids = {p.id for p in net.products}
    for lane in net.lanes:
        if lane.src not in node_ids or lane.dst not in node_ids:
            problems.append(f"lane {lane.src}->{lane.dst} references an unknown node")
        if lane.product not in product_ids:
            problems.append(f"lane {lane.src}->{lane.dst} carries unknown product {lane.product}")
    g = build_graph(net)
    if not nx.is_directed_acyclic_graph(g):
        problems.append("network contains a cycle")
    boms = {p.id: p.bom for p in net.products}
    for n in net.nodes:
        if n.type != "factory":
            continue
        for fin in n.makes:
            for comp in boms.get(fin, {}):
                if not any(l.dst == n.id and l.product == comp for l in net.lanes):
                    problems.append(f"factory {n.id} has no inbound lane for component {comp} of {fin}")
    return problems


def topo_order(net: Network) -> list[str]:
    return list(nx.topological_sort(build_graph(net)))
