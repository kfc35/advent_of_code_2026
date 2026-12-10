import os
import sys
from functools import reduce
def main():
    board = get_input()
    # Top left is 0,0
    to_inspect = init_to_inspect(board)
    # Add Four Corners manually to start as well
    to_inspect.add((0,0))
    to_inspect.add((0,len(board[0]) - 1))
    to_inspect.add((len(board) - 1,0))
    to_inspect.add((len(board) - 1,len(board[len(board) - 1]) - 1))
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
    
    result = build_master_circuit(current, previous, board, visited, set(), {})
    if result:
        debug_board(board)
        print(f"Part Two: {calculate_time_to_print(board)}")
    else:
        debug_board(board)
        print(f"We failed at making a big circuit.")
   
### changed: Intended to be a fresh set given by the caller that is updated with what this function call changes on the board.
###     This is so that the changes can be reversed if the board is going to fail.
### wrong choices: a map from position to the list of traces that it shouldn't be, or else it'll make a quick circuit.
def build_master_circuit(current: tuple[int, int],
                        previous: tuple[int, int],
                        board: list[list[str]], 
                        previously_visited: set[tuple[int, int]], 
                        changed: set[tuple[int, int]],
                        wrong_choices: dict[tuple[int, int], set[str]]) -> bool:
    first = current
    visited: set[tuple[int, int]] = set()
    board_size = len(board) * len(board[0])
    num_hashes = calculate_num_hashes(board)
    
    while len(visited.union(previously_visited)) != (board_size - num_hashes):
        if current in visited.union(previously_visited):
            # We unfortunately made a smaller circuit than desired, so this invocation failed.
            if current in visited:
                # Blacklist the first point's trace because it created a loop within this invocation.
                if wrong_choices.get(first) is not None:
                    wrong_choices[first].add(board[first[0]][first[1]])
                else:
                    wrong_choices[first] = { board[first[0]][first[1]]}
            return False
        from_above, from_below, from_left, from_right = get_orientation(previous, current)
        symbol = board[current[0]][current[1]]
        if symbol == '.':
            if update_pos(board, current):
                # Leave a breadcrumb so that it can be reversed if this invocation was not correct.
                changed.add(current)
                symbol = board[current[0]][current[1]]
            else:
                possibilities = [x for x in get_possible_traces(board, current, previous) if wrong_choices.get(current) is None or x not in wrong_choices[current] ]
                for possibility in possibilities:
                    board[current[0]][current[1]] = possibility
                    maybe_undo: set[tuple[int, int]] = set()
                    to_inspect = init_to_inspect(board)
                    continue_building = True
                    while len(to_inspect) != 0:
                        pos = to_inspect.pop()
                        updated = update_pos(board, pos)
                        if updated:
                            maybe_undo.add(pos)
                            inspect_neighbors(pos[0], pos[1], board, to_inspect)
                            cycle_len = creates_a_cycle(board, pos)
                            if cycle_len == board_size - num_hashes:
                                return True
                            elif cycle_len == 0:
                                continue
                            else:
                                continue_building = False
                                break
                    if not continue_building:
                        for undo in maybe_undo:
                            board[undo[0]][undo[1]] = '.'
                        continue
                                
                    successful = build_master_circuit(current, previous, board, visited.union(previously_visited), maybe_undo, wrong_choices)
                    if not successful:
                        for undo in maybe_undo:
                            board[undo[0]][undo[1]] = '.'
                    else:
                        return True
                # We exhausted all possibilities and could not find one that worked.
                board[current[0]][current[1]] = '.'
                return False
        maybe_next = get_next(current, symbol, from_above, from_below, from_left, from_right)
        if maybe_next is not None:
            previous = current
            visited.add(previous)
            current = maybe_next
        else:
            # Break out because of unexpected error.
            return False
    # We finished!!!
    return True

def get_orientation(previous: tuple[int, int], current: tuple[int, int]) -> tuple[bool, bool, bool, bool]:
    from_above = previous[0] + 1 == current[0]
    from_below = previous[0] - 1 == current[0]
    from_left = previous[1] + 1 == current[1]
    from_right = previous[1] - 1 == current[1]
    return (from_above, from_below, from_left, from_right)
    
def get_next(pos: tuple[int, int], from_symbol: str, from_above: bool, from_below: bool, from_left: bool, from_right: bool):
    go_right = (pos[0], pos[1] + 1)
    go_left = (pos[0], pos[1] - 1)
    go_down = (pos[0] + 1, pos[1])
    go_up = (pos[0] - 1, pos[1])
    match from_symbol:
        case '#':
            print(f"# Navigation Coding Error.")
            return None
        case 'F':
            if from_below:
                return go_right
            elif from_right:
                return go_down
            else:
                print(f"F Navigation Coding Error.")
                return None
        case '-':
            if from_left:
                return go_right
            elif from_right:
                return go_left
            else:
                print(f"- Navigation Coding Error.")
                return None
        case 'L':
            if from_above:
                return go_right
            elif from_right:
                return go_up
            else:
                print(f"L Navigation Coding Error.")
                return None
        case '|':
            if from_above:
                return go_down
            elif from_below:
                return go_up
            else:
                print(f"| Navigation Coding Error.")
                return None
        case 'J':
            if from_above:
                return go_left
            elif from_left:
                return go_up
            else:
                print(f"J Navigation Coding Error.")
                return None
        case '7':
            if from_below:
                return go_left
            elif from_left:
                return go_down
            else:
                print(f"7 Navigation Coding Error.")
                return None
    return None
    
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

# Detects whether there is a cycle by walking from current throughout the board.
# You must start at a walkable trace.
# Returns the length of the cycle, or 0 if there is no cycle.
def creates_a_cycle(board: list[list[str]], current: tuple[int, int]) -> int:
    visited: set[tuple[int, int]] = set()
    # Start walking in a direction
    previous = current
    if board[previous[0]][previous[1]] in ["-", "7", "J"]:
        # go left
        current = (previous[0], previous[1] - 1)
    elif board[previous[0]][previous[1]] in ["|", "J", "L"]:
        # go up
        current = (previous[0] - 1, previous[1])
    elif board[previous[0]][previous[1]] == "F":
        # go down
        current = (previous[0] + 1, previous[1])
    else:
        print(f"Developer Error - This should not happen...")
        return 0
    
    while True:
        # There is no cycle
        if board[current[0]][current[1]] == '.':
            return 0
        # There is a cycle - return the size of the cycle
        elif current in visited:
            return len(visited)
        elif board[current[0]][current[1]] == '#':
            print(f"Developer Error - This should not happen...")
            return 0
        from_above, from_below, from_left, from_right = get_orientation(previous, current)
        maybe_next = get_next(current, board[current[0]][current[1]], from_above, from_below, from_left, from_right)
        if maybe_next is not None:
            previous = current
            visited.add(previous)
            current = maybe_next
        else:
            # Break out because of unexpected error.
            return 0
    
# Returns a set of all the '.' traces that are closest to non '.' traces.
def init_to_inspect(board: list[list[str]]) -> set[tuple[int, int]]:
    to_inspect: set[tuple[int,int]] = set()
    for row_index, row in enumerate(board):
        for col_index, col in enumerate(row):
            if col != '.':
                # Inspect neighbors
                inspect_neighbors(row_index, col_index, board, to_inspect)
    return to_inspect

def inspect_neighbors(row_index: int, col_index: int, board: list[list[str]], to_inspect: set[tuple[int, int]]):
    if row_index > 0 and board[row_index - 1][col_index] == '.':
        to_inspect.add((row_index - 1, col_index))
    if row_index < len(board) - 1 and board[row_index + 1][col_index] == '.':
        to_inspect.add((row_index + 1, col_index))
    if col_index > 0 and board[row_index][col_index - 1] == '.':
        to_inspect.add((row_index, col_index - 1))
    if col_index < len(board[row_index]) - 1 and board[row_index][col_index + 1] == '.':
        to_inspect.add((row_index, col_index + 1))

def update_pos(board: list[list[str]], pos: tuple[int, int]) -> bool:
    if board[pos[0]][pos[1]] != '.':
        return False
    # If it is blocked on at least three sides, we cannot update it at all
    if reduce(lambda x, y: x + y, list([1 if x else 0 for x in [blocked_above(board, pos), blocked_below(board, pos), blocked_left(board, pos), blocked_right(board, pos)]])) >= 3:
        return False
    # If it is connected on at least three sides, we cannot update it at all
    if reduce(lambda x, y: x + y, list([1 if x else 0 for x in [connected_above(board, pos), connected_below(board, pos), connected_left(board, pos), connected_right(board, pos)]])) >= 3:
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