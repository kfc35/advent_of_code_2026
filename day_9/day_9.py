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
    
    # Part Two
    # Start from the top left and try to walk the whole graph making decisions.
    # At junction points, check if you'd split the graph. Make separate realities and try them.
    # The thing is, there might not be an easy way to check that the graph gets split
    # So you might just have to keep going until it makes a cycle and then see if the count of the cycle's path
    # is equal to the number of non # symbols in the graph.
    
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