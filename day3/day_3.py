import os
import sys
def main():
    map = get_input()
    print(f"Part one: {count_grid_aligned_squares(map)}")
    print(f"Part two: {count_all_squares(map)}")
    
def get_input() -> list :
    map: list = []
    with open(os.path.join(sys.path[0], "input.txt")) as f:
        while True:
            line: str = f.readline()
            if not line:
                break
            map_row: dict = { 'has_tree': [], 'tree_cols' : [] }
            for index, char in enumerate(line):
                if char == '#':
                    map_row['has_tree'].append(True)
                    map_row['tree_cols'].append(index)
                else:
                    map_row['has_tree'].append(False)
            map.append(map_row)
    return map  

def count_grid_aligned_squares(map: list[dict[str, list]]) -> int:
    count: int = 0
    for first_tree_y, row in enumerate(map):
        for first_tree_index, first_tree_x in enumerate(row['tree_cols']):
            for second_tree_x in row['tree_cols'][first_tree_index + 1:]:
                other_trees_y: int = second_tree_x - first_tree_x + first_tree_y
                if other_trees_y <= len(map) - 1 and map[other_trees_y]['has_tree'][first_tree_x] and map[other_trees_y]['has_tree'][second_tree_x]:
                    count += 1
    return count

def count_all_squares(map: list[dict[str, list]]) -> int:
    count: int = 0
    rotated_count: int = 0
    for first_tree_y, row in enumerate(map):
        for first_tree_index, first_tree_x in enumerate(row['tree_cols']):
            for second_tree_x in row['tree_cols'][first_tree_index + 1:]:
                other_trees_y: int = second_tree_x - first_tree_x + first_tree_y
                if other_trees_y <= len(map) - 1 and map[other_trees_y]['has_tree'][first_tree_x] and map[other_trees_y]['has_tree'][second_tree_x]:
                    count += 1
            # Rotated Square Counts
            # The tree we are evaluating (first tree) is the "top left" (top most) tree
            # We look for a second tree that could be the "top right" (right most) tree.
            # (Note that the origin is at the top left of the grid)
            # The difference in position between the top left and top right tree
            # will be called second_tree - first_tree = (delta_x, delta_y), which will both negative numbers.
            # We check if there is a third (leftmost) and fourth (bottom most) tree at:
            #   first tree + (delta_y, - delta_x) (left most)
            #   second tree + (delta_y, - delta_x) (bottom most)
            
            # Because of these constraints on the third and fourth tree, we could restrict
            # the additional trees we need to check -- in particular,
            # the third tree's x coordinate (first tree's x coordinate + delta_y) must be >= 0 and
            # the fourth tree's y coordinate (second tree's y coordinate - delta_x) must be <= len(map)
            # However, this is an optimization that I have omitted here cause my math is not mathing hehe
            
            for second_tree_index, second_tree_row in enumerate(map[first_tree_y + 1:]):
                second_tree_y = second_tree_index + first_tree_y + 1
                for second_tree_x in [x for x in second_tree_row['tree_cols'] if x > first_tree_x ]:
                    delta_x: int = first_tree_x - second_tree_x
                    delta_y: int = first_tree_y - second_tree_y
                    
                    third_tree_x = first_tree_x + delta_y
                    third_tree_y = first_tree_y - delta_x
                    fourth_tree_x = second_tree_x + delta_y
                    fourth_tree_y = second_tree_y - delta_x
                    if third_tree_x >= 0 and third_tree_y < len(map) and fourth_tree_x >= 0 and fourth_tree_y < len(map) and map[third_tree_y]['has_tree'][third_tree_x] and map[fourth_tree_y]['has_tree'][fourth_tree_x]:
                        rotated_count += 1
    return count + rotated_count
    
if __name__ == "__main__":
    main()