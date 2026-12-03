import os
import sys
def main():
    map = get_input()
    print(f"Part one: {count_squares(map)}")
    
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

def count_squares(map: list[dict[str, list]]) -> int:
    count: int = 0
    for row_idx, row in enumerate(map):
        for first_tree_index, tree_col in enumerate(row['tree_cols']):
            for second_tree_col in row['tree_cols'][first_tree_index + 1:]:
                other_tree_row: int = second_tree_col - tree_col + row_idx
                if other_tree_row <= len(map) - 1 and map[other_tree_row]['has_tree'][tree_col] and map[other_tree_row]['has_tree'][second_tree_col]:
                    count += 1
    return count
    
if __name__ == "__main__":
    main()