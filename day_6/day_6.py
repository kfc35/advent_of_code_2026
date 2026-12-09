from collections.abc import Callable
import os
import pprint
import sys
import re
from functools import reduce
def main():
    edges = get_input()
    graph = construct_graph(edges)
    graph_size = len(graph)
    corners = find_corners(graph)
    candidate_lists = [middle_candidates(corner, graph, corners) for corner in corners]
    middle = list(reduce(lambda set_one, set_two: set_one.intersection(set_two), candidate_lists))[0]
    print(f"Part one: {middle}")
    
    # Layout lights in own coordinate system.
    light_pos: dict[str, tuple[int, int]] = {}
    origin_name = corners.pop()
    origin = (0, 0)
    origin_neighbors = list(graph[origin_name])
    x_neighbor = origin_neighbors[0]
    y_neighbor = origin_neighbors[1]
    label_graph_perimeter(origin_name, origin , x_neighbor, y_neighbor, light_pos, graph)
    while graph_size - len(light_pos) != 1:
        # Get new origin and x and y
        origin_name = [x for x in graph[x_neighbor] if light_pos.get(x) is None][0]
        next_to_x_neighbor = [x for x, coords in light_pos.items() if coords == (origin[0] + 2, origin[1])][0]
        next_to_y_neighbor = [y for y, coords in light_pos.items() if coords == (origin[0], origin[1] + 2)][0]
        x_neighbor = [nb for nb in graph[next_to_x_neighbor] if len(graph[nb]) == 4][0]
        y_neighbor = [nb for nb in graph[next_to_y_neighbor] if len(graph[nb]) == 4][0]
        origin = (origin[0] + 1, origin[1] + 1)
        # Remove edges from graph to label the inner perimeter
        edge_nodes: list[str] = [name for name, neighbors in graph.items() if len(neighbors) < 4]
        for node in edge_nodes:
            neighbors = graph[node]
            for neighbor in neighbors:
                graph[neighbor].remove(node)
            graph.pop(node)
        label_graph_perimeter(origin_name, origin , x_neighbor, y_neighbor, light_pos, graph)
    max_xy = reduce(lambda x, y: max(x, y), [x for _, (x, _) in light_pos.items()])
    light_pos[middle] = (max_xy // 2, max_xy // 2)
    
    from_pos = light_pos['2026']
    one_pos = light_pos['1']
    two_pos = light_pos['2']
    three_pos = light_pos['3']
    anchor_one: tuple[int, int]= (47, 30)
    anchor_two: tuple[int, int] = (29, 59)
    anchor_three: tuple[int, int] = (56, 35)
    
    # Ensure lights are oriented correctly
    anchor_one_two_diff = tuple_difference(anchor_one, anchor_two)
    one_two_pos_diff = tuple_difference(one_pos, two_pos)
    xy_flipped = abs(one_two_pos_diff[0]) == abs(anchor_one_two_diff[1])
    x_reflected = one_two_pos_diff[0] + anchor_one_two_diff[1] == 0 if xy_flipped else one_two_pos_diff[0] + anchor_one_two_diff[0] == 0
    y_reflected = one_two_pos_diff[1] + anchor_one_two_diff[0] == 0 if xy_flipped else one_two_pos_diff[1] + anchor_one_two_diff[1] == 0
    def orient_correctly(pos: tuple[int, int]) -> tuple[int, int]:
        new_pos = (pos[0], pos[1])
        if x_reflected:
            x = max_xy if new_pos[0] == 0 else 0 if new_pos[0] == max_xy else max_xy - new_pos[0]
            new_pos = (x, new_pos[1])
        if y_reflected:
            y = max_xy if new_pos[1] == 0 else 0 if new_pos[1] == max_xy else max_xy - new_pos[1]
            new_pos = (new_pos[0], y)
        new_pos = (new_pos[0], new_pos[1]) if not xy_flipped else (new_pos[1], new_pos[0])
        return new_pos
    one_pos = orient_correctly(one_pos)
    two_pos = orient_correctly(two_pos)
    three_pos = orient_correctly(three_pos)
    from_pos = orient_correctly(from_pos)
    translation = tuple_difference(anchor_three, three_pos)
    print(f"Part Two: {(from_pos[0] + translation[0], from_pos[1] + translation[1]) }")
    
def tuple_difference(t1: tuple[int, int], t2: tuple[int, int]) -> tuple[int, int]:
    return (t1[0] - t2[0], t1[1] - t2[1])

def label_graph_perimeter(origin_name: str, origin_loc: tuple[int, int], x_neighbor: str, y_neighbor: str, light_pos: dict[str, tuple[int, int]], graph: dict[str, set[str]]):
    light_pos[origin_name] = origin_loc
    light_pos[x_neighbor] = (light_pos[origin_name][0] + 1, light_pos[origin_name][1])
    light_pos[y_neighbor] = (light_pos[origin_name][0], light_pos[origin_name][1] + 1)
    for neighbor in [x_neighbor, y_neighbor]:
        add_x, add_y = (1, 0) if neighbor == x_neighbor else (0, 1)
        current = neighbor
        # Until you hit a corner
        while len(graph[current]) != 2: 
            previous = current
            prev_x, prev_y = light_pos[previous]
            current = [nb for nb in graph[previous] if light_pos.get(nb) is None and len(graph[nb]) < 4][0]
            light_pos[current] = (add_x + prev_x, add_y + prev_y)
        # Turn to do other edge
        turning_corner = current
        add_x, add_y = (add_y, add_x)
        prev_x, prev_y = light_pos[current]
        current = [nb for nb in graph[current] if light_pos.get(nb) is None][0]
        light_pos[current] = (add_x + prev_x, add_y + prev_y)
        while len(graph[current]) != 2: 
            previous = current
            prev_x, prev_y = light_pos[previous]
            # We will write the top right most corner twice in this for-loop for ease of logic
            current = [nb for nb in graph[previous] if len(graph[nb]) < 4 and nb != turning_corner and (light_pos.get(nb) is None or len(graph[nb]) == 2)][0]
            light_pos[current] = (add_x + prev_x, add_y + prev_y)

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

    
def find_corners(graph: dict[str, set[str]]) -> set[str]:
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
    
if __name__ == "__main__":
    main()