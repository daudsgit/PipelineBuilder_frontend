from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Any

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Pipeline(BaseModel):
    nodes: list[Any]
    edges: list[Any]


@app.get('/')
def read_root():
    return {'Ping': 'Pong'}


@app.post('/pipelines/parse')
def parse_pipeline(pipeline: Pipeline):
    nodes = pipeline.nodes
    edges = pipeline.edges

    num_nodes = len(nodes)
    num_edges = len(edges)

    return {
        'num_nodes': num_nodes,
        'num_edges': num_edges,
        'is_dag': _check_dag(nodes, edges),
    }


def _check_dag(nodes: list, edges: list) -> bool:
    node_ids = {n['id'] for n in nodes}

    # Build adjacency list
    adj: dict[str, list[str]] = {nid: [] for nid in node_ids}
    for edge in edges:
        src, tgt = edge.get('source'), edge.get('target')
        if src in adj:
            adj[src].append(tgt)

    # DFS cycle detection with three-colour marking
    WHITE, GRAY, BLACK = 0, 1, 2
    colour = {nid: WHITE for nid in node_ids}

    def dfs(node: str) -> bool:
        colour[node] = GRAY
        for neighbour in adj.get(node, []):
            if colour.get(neighbour) == GRAY:
                return False   # back-edge → cycle
            if colour.get(neighbour) == WHITE:
                if not dfs(neighbour):
                    return False
        colour[node] = BLACK
        return True

    for nid in node_ids:
        if colour[nid] == WHITE:
            if not dfs(nid):
                return False
    return True
