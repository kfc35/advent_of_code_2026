import os
import sys
from functools import reduce
def main():
    board = get_input()
    # Top left is 0,0
    to_inspect = init_to_inspect(board)
    while len(to_inspect) != 0:
        pos = to_inspect.pop()
        updated = update_pos(board, pos)
        if updated:
            inspect_neighbors(pos[0], pos[1], board, to_inspect)
    debug_board(board)
    print(f"Part One: {calculate_time_to_print(board)}")
    board_size = len(board) * len(board[0])
    num_hashes = calculate_num_hashes(board)
    
    # Part Two
    
    # At junction points, check if you'd split the graph. Make separate realities and try them.
    # The thing is, there might not be an easy way to check that the graph gets split
    # So you might just have to keep going until it makes a cycle and then see if the count of the cycle's path
    # is equal to the number of non # symbols in the graph.
    
    # Start from the top left and try to walk the whole graph making decisions.
    # The corners will always be navigable in this way. This is just
    # so that we orient correctly when navigating through the circuit
    current = (0, 1)
    previous = (0, 0)
    visited: set[tuple[int, int]] = { previous }
    
    result = build_master_circuit(current, previous, board, visited, set())
    if result:
        debug_board(board)
        print(f"Part Two: {calculate_time_to_print(board)}")
    else:
        debug_board(board)
        print(f"We failed at making a big circuit.")
   
### changed: Intended to be a fresh set given by the caller that is updated with what this function call changes on the board.
###     This is so that the changes can be reversed if the board is going to fail.
def build_master_circuit(current: tuple[int, int],
                        previous: tuple[int, int],
                        board: list[list[str]], 
                        previously_visited: set[tuple[int, int]], 
                        changed: set[tuple[int, int]]) -> bool:
    visited: set[tuple[int, int]] = set()
    board_size = len(board) * len(board[0])
    num_hashes = calculate_num_hashes(board)
    
    while len(visited.union(previously_visited)) != (board_size - num_hashes):
        if current in visited.union(previously_visited):
            # We unfortunately made a smaller circuit than desired, so this invocation failed.
            return False
        from_above = previous[0] + 1 == current[0]
        from_below = previous[0] - 1 == current[0]
        from_left = previous[1] + 1 == current[1]
        from_right = previous[1] - 1 == current[1]
        symbol = board[current[0]][current[1]]
        if symbol == '.':
            if update_pos(board, current):
                # Leave a breadcrumb so that it can be reversed if this invocation was not correct.
                changed.add(current)
                symbol = board[current[0]][current[1]]
            else:
                possibilities = get_possible_traces(board, current, previous)
                for possibility in possibilities:
                    board[current[0]][current[1]] = possibility
                    maybe_undo: set[tuple[int, int]] = set()
                    # print(f"On {current} {possibility}")
                    successful = build_master_circuit(current, previous, board, visited.union(previously_visited), maybe_undo)
                    if not successful:
                        for undo in maybe_undo:
                            board[undo[0]][undo[1]] = '.'
                    else:
                        return True
                # We exhausted all possibilities and could not find one that worked.
                board[current[0]][current[1]] = '.'
                return False
        # print(f"{previous} {current} {board[current[0]][current[1]]}")
        # print(f"fl: {from_left} fr:{from_right} fa:{from_above} fb:{from_below}")
        second_previous = previous
        previous = current
        visited.add(previous)
        go_right = (previous[0], previous[1] + 1)
        go_left = (previous[0], previous[1] - 1)
        go_down = (previous[0] + 1, previous[1])
        go_up = (previous[0] - 1, previous[1])
        match symbol:
            case '#':
                print(f"# Coding Error - Messed up somewhere from {second_previous} {board[second_previous[0]][second_previous[1]]} to {previous} {board[previous[0]][previous[1]]}.")
                return False
            case 'F':
                if from_below:
                    current = go_right
                elif from_right:
                    current = go_down
                else:
                    print(f"F Coding Error - Messed up somewhere from {second_previous} {board[second_previous[0]][second_previous[1]]} to {previous} {board[previous[0]][previous[1]]}.")
                    return False
            case '-':
                if from_left:
                    current = go_right
                elif from_right:
                    current = go_left
                else:
                    print(f"- Coding Error - Messed up somewhere from {second_previous} {board[second_previous[0]][second_previous[1]]} to {previous} {board[previous[0]][previous[1]]}.")
                    return False
            case 'L':
                if from_above:
                    current = go_right
                elif from_right:
                    current = go_up
                else:
                    print(f"L Coding Error - Messed up somewhere from {second_previous} {board[second_previous[0]][second_previous[1]]} to {previous} {board[previous[0]][previous[1]]}.")
                    return False
            case '|':
                if from_above:
                    current = go_down
                elif from_below:
                    current = go_up
                else:
                    print(f"| Coding Error - Messed up somewhere from {second_previous} {board[second_previous[0]][second_previous[1]]} to {previous} {board[previous[0]][previous[1]]}.")
                    return False
            case 'J':
                if from_above:
                    current = go_left
                elif from_left:
                    current = go_up
                else:
                    print(f"J Coding Error - Messed up somewhere from {second_previous} {board[second_previous[0]][second_previous[1]]} to {previous} {board[previous[0]][previous[1]]}.")
                    return False
            case '7':
                if from_below:
                    current = go_left
                elif from_left:
                    current = go_down
                else:
                    print(f"7 Coding Error - Messed up somewhere from {second_previous} {board[second_previous[0]][second_previous[1]]} to {previous} {board[previous[0]][previous[1]]}.")
                    return False
    # We finished!!!
    return True
    
    
### Assumes that: `update_pos` has already been run, but current is still '.'
### Returns the possible traces that this free spot ('.') can be depending on its neighbors
### And where we are traveling from
def get_possible_traces(board: list[list[str]], current: tuple[int, int], previous: tuple[int, int]) -> set[str]:
    from_above = previous[0] + 1 == current[0]
    from_below = previous[0] - 1 == current[0]
    from_left = previous[1] + 1 == current[1]
    from_right = previous[1] - 1 == current[1]
    
    possibilities = set()
    if from_above:
        if free_below(board, current):
            possibilities.add("|")
        if free_left(board, current):
            possibilities.add("J")
        if free_right(board, current):
            possibilities.add("L")
    elif from_below:
        if free_above(board, current):
            possibilities.add("|")
        if free_left(board, current):
            possibilities.add("7")
        if free_right(board, current):
            possibilities.add("F")
    elif from_left:
        if free_above(board, current):
            possibilities.add("J")
        if free_below(board, current):
            possibilities.add("7")
        if free_right(board, current):
            possibilities.add("-")
    elif from_right:
        if free_above(board, current):
            possibilities.add("L")
        if free_below(board, current):
            possibilities.add("F")
        if free_left(board, current):
            possibilities.add("-")
    return possibilities
    
def calculate_num_hashes(board: list[list[str]]) -> int:
    count = 0
    for row in board:
        for col in row:
            if col == '#':
                count += 1
    return count
    
def calculate_time_to_print(board: list[list[str]]) -> int:
    time = 0
    for row_index, row in enumerate(board):
        for col_index, col in enumerate(row):
            time += calculate_time_to_print_cell(row_index, col_index, col)
    return time
    
def calculate_time_to_print_cell(row: int, col: int, symbol: str) -> int:
    base_multiplier = 0
    match symbol:
        case "|":
            base_multiplier = 2
        case "-":
            base_multiplier = 3
        case "F":
            base_multiplier = 5
        case "7":
            base_multiplier = 7
        case "L":
            base_multiplier = 11
        case "J":
            base_multiplier = 13
    position_factor = 1
    position_factor += row
    position_factor += col * 1000
    return base_multiplier * position_factor  
    
    
def init_to_inspect(board: list[list[str]]) -> set[tuple[int, int]]:
    to_inspect: set[tuple[int,int]] = set()
    for row_index, row in enumerate(board):
        for col_index, col in enumerate(row):
            if col != '.':
                # Inspect neighbors
                inspect_neighbors(row_index, col_index, board, to_inspect)
    # Add Four Corners
    to_inspect.add((0,0))
    to_inspect.add((0,len(board[0]) - 1))
    to_inspect.add((len(board) - 1,0))
    to_inspect.add((len(board) - 1,len(board[len(board) - 1]) - 1))
    return to_inspect

def inspect_neighbors(row_index: int, col_index: int, board: list[list[str]], to_inspect: set[tuple[int, int]]):
    if row_index > 0:
        to_inspect.add((row_index - 1, col_index))
    if row_index < len(board) - 1:
        to_inspect.add((row_index + 1, col_index))
    if col_index > 0:
        to_inspect.add((row_index, col_index - 1))
    if col_index < len(board[row_index]) - 1:
        to_inspect.add((row_index, col_index + 1))

def update_pos(board: list[list[str]], pos: tuple[int, int]) -> bool:
    if board[pos[0]][pos[1]] != '.':
        return False
    # If it is blocked on at least three sides, we cannot update it at all
    if reduce(lambda x, y: x + y, list([1 if x else 0 for x in [blocked_above(board, pos), blocked_below(board, pos), blocked_left(board, pos), blocked_right(board, pos)]])) >= 3:
        return False
    if blocked_above(board, pos) and blocked_below(board, pos):
        board[pos[0]][pos[1]] = '-'
        return True
    if blocked_above(board, pos) and blocked_right(board, pos):
        board[pos[0]][pos[1]] = '7'
        return True
    if blocked_above(board, pos) and blocked_left(board, pos):
        board[pos[0]][pos[1]] = 'F'
        return True
    if blocked_left(board, pos) and blocked_right(board, pos):
        board[pos[0]][pos[1]] = '|'
        return True
    if blocked_below(board, pos) and blocked_right(board, pos):
        board[pos[0]][pos[1]] = 'J'
        return True
    if blocked_below(board, pos) and blocked_left(board, pos):
        board[pos[0]][pos[1]] = 'L'
        return True
    if connected_above(board, pos) and connected_below(board, pos):
        board[pos[0]][pos[1]] = '|'
        return True
    if connected_above(board, pos) and connected_right(board, pos):
        board[pos[0]][pos[1]] = 'L'
        return True
    if connected_above(board, pos) and connected_left(board, pos):
        board[pos[0]][pos[1]] = 'J'
        return True
    if connected_left(board, pos) and connected_right(board, pos):
        board[pos[0]][pos[1]] = '-'
        return True
    if connected_below(board, pos) and connected_right(board, pos):
        board[pos[0]][pos[1]] = 'F'
        return True
    if connected_below(board, pos) and connected_left(board, pos):
        board[pos[0]][pos[1]] = '7'
        return True
    return False

def free_above(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[0] > 0 and board[pos[0] - 1][pos[1]] == '.'

def free_below(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[0] < len(board) - 1 and board[pos[0] + 1][pos[1]] == '.'

def free_left(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[1] > 0 and board[pos[0]][pos[1] - 1] == '.'

def free_right(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[1] < len(board[pos[0]]) - 1 and board[pos[0]][pos[1] + 1] == '.'

def blocked_above(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[0] == 0 or board[pos[0] - 1][pos[1]] in ['#','-', 'L', 'J']

def blocked_below(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[0] == len(board) - 1 or board[pos[0] + 1][pos[1]] in ['#', '-', 'F', '7']

def blocked_left(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[1] == 0 or board[pos[0]][pos[1] - 1] in ['#','|', '7', 'J']

def blocked_right(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[1] == len(board[pos[0]]) - 1 or board[pos[0]][pos[1] + 1] in ['#', '|', 'L', 'F']

def connected_above(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[0] > 0 and board[pos[0] - 1][pos[1]] in ['|', 'F', '7']

def connected_below(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[0] < len(board) - 1 and board[pos[0] + 1][pos[1]] in ['|', 'L', 'J']

def connected_left(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[1] > 0 and board[pos[0]][pos[1] - 1] in ['-', 'F', 'L']

def connected_right(board: list[list[str]], pos: tuple[int, int]) -> bool:
    return pos[1] < len(board[pos[0]]) - 1 and board[pos[0]][pos[1] + 1] in ['-', '7', 'J']

def debug_board(board: list[list[str]]):
    for row in board:
        print(f"{reduce(lambda x, y: x + y, row)}")

def get_input() -> list[list[str]] :
    board: list[list[str]] = []
    with open(os.path.join(sys.path[0], "input.txt")) as f:
        while True:
            line = f.readline()
            if not line:
                break
            row: list[str] = []
            for char in line.strip():
                row.append(char)
            board.append(row)
    return board
    
if __name__ == "__main__":
    main()