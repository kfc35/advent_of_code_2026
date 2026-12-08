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
        long_word = long_word_gen(long_word, step)
        step += 1
    print(f"Part One: {long_word[start_index: start_index + length]}")
    
    # Sanity check that the new algorithm works.
    password = ''
    for index in range(start_index, start_index + length):
        password += get_char_at_index(seed, index)    
    print(f"Part One with Different Algorithm: {password}")
    
    start_index += 100000000000000
    password = ''
    for index in range(start_index, start_index + length):
        password += get_char_at_index(seed, index)    
    print(f"Part Two: {password}")
    
### The full long word is returned
def long_word_gen(long_word: str, step: int) -> str:
    to_append: str = long_word[step : 2 * step + 1][::-1]
    # print(f"Appending {to_append} to {long_word}")
    return long_word + to_append

### Returns the character at the given index for the long word.
def get_char_at_index(seed: str, index: int) -> str:
    maybe_char = index
    while isinstance(maybe_char, int):
        maybe_char = get_char_or_new_index(seed, maybe_char)
    return maybe_char

### Gets the char at the provided index in the long word that would be generated with the given seed
### If index >= len(seed), returns a reduced index into the long word that would be equivalent.
### If index < len(seed), returns the character directly.
def get_char_or_new_index(seed: str, index: int) -> str | int:
    if index < len(seed):
        # Return the character directly
        return seed[index]
    step = 0
    start = len(seed)
    while True:
        end = start + step + 1
        if index >= start and index < end:
            break
        # Move to the next step
        start = end
        step += 1
    relative_index = index - start
    # Have to take it from end towards start because of the reversed nature of the string
    new_index = (2 * step) - relative_index
    # print(f"{index} reduced to {new_index}")
    return new_index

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