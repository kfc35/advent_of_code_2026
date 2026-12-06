from collections.abc import Callable
import os
import sys
import re
from functools import reduce
def main():
    edges = get_input()
    graph = construct_graph(edges)
    corners = find_corners(graph)
    candidate_lists = [middle_candidates(corner, graph, corners) for corner in corners]
    middle = reduce(lambda set_one, set_two: set_one.intersection(set_two), candidate_lists)
    print(f"Part one: {middle}")
    
def middle_candidates(start: str, graph: dict[str, set[str]], corners: set[str]) -> set[str]:
    node_dist: dict[str, int] = {}
    node_dist[start] = 0
    to_search = list()
    to_search.extend(graph[start])
    hit_corner: bool = False
    # Breadth first search
    while len(to_search) > 0:
        dest: str = to_search.pop(0)
        if node_dist.get(dest) is not None:
            continue
        neighbors = graph[dest]
        node_dist[dest] = min(node_dist[nb] for nb in neighbors if node_dist.get(nb) is not None) + 1
        # When another corner is searched, we should be halfway through the grid, so we can stop searching.
        # The distance from a corner to the middle of the grid is equivalent to
        # the distance from a corner to another corner.
        if not hit_corner and not dest in corners:
            neighbors_to_search: list[str] = [nb for nb in neighbors if node_dist.get(nb) is None]
            to_search.extend(neighbors_to_search)
        else:
            hit_corner = True
    distance_to_corner = max(node_dist[corner] for corner in corners if node_dist.get(corner) is not None)
    candidates = [node for node, dist in node_dist.items() if dist == distance_to_corner]
    return set(candidates)

    
def find_corners(graph: dict[str, set[str]]):
    return set([tuple[0] for tuple in filter(lambda tuple: len(tuple[1]) == 2, graph.items())])

def construct_graph(edges: list[tuple[str, str]]) -> dict[str, set[str]]: 
    graph: dict[str, set[str]] = {}
    for (node, neighbors) in edges:
        if graph.get(node) is None:
            graph[node] = set()
        neighbor_list = neighbors.split(",")
        for neighbor in neighbor_list:
            graph[node].add(neighbor)
            if graph.get(neighbor) is None:
                graph[neighbor] = set()
            graph[neighbor].add(node)
    return graph
    
def get_input() -> list[tuple[str, str]] :
    edges: list[tuple[str, str]] = []
    with open(os.path.join(sys.path[0], "input.txt")) as f:
        while True:
            line = f.readline()
            if not line:
                break
            split = line.strip().split('-')
            edges.append((split[0], split[1]))
    return edges

class Node:
    def __init__(self, id):
        self.id: str = id
    
if __name__ == "__main__":
    main()