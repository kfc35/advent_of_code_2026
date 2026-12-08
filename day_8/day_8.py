from collections.abc import Callable
import os
import pprint
import sys
import re
from functools import reduce
def main():
    lines = get_input()
    seed = lines[0][len("Seed: "):]
    start_index = int(lines[1][len("Password start: "):]) - 1
    length = int(lines[2][len("Password length: "):])
    
    long_word = seed
    step = 0
    while len(long_word) <= start_index + length:
        long_word = password_gen_step(long_word, step)
        step += 1
    print(f"Part One: {long_word[start_index: start_index + length]}")
    
def password_gen_step(long_word: str, step: int) -> str:
    to_append: str = long_word[step : 2 * step + 1][::-1]
    return long_word + to_append

def get_input() -> list[str] :
    lines: list[str] = []
    with open(os.path.join(sys.path[0], "input.txt")) as f:
        while True:
            line = f.readline()
            if not line:
                break
            lines.append(line.strip())
    return lines
    
if __name__ == "__main__":
    main()