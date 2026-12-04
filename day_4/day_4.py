import os
import sys
import re
from functools import reduce
def main():
    barcodes = get_input()
    
    print(f"Part One: {reduce(lambda x, y: x + y, map(min_instruction_len, barcodes))}")
    
def get_input() -> list :
    barcodes: list = []
    with open(os.path.join(sys.path[0], "input.txt")) as f:
        while True:
            line = f.readline()
            if not line:
                break
            barcodes.append(line.strip())
    return barcodes  

def min_instruction_len(barcode: str) -> int:
    base_instruction: list[str] = []
    base_regex_pattern: str = r''
    for char in barcode:
        # First, check that the prefix pattern can match throughout the whole string (with padding)
        if char == '?':
            base_regex_pattern += "(.)"
        else:
            base_regex_pattern += "(" + char + "|\\?)"
        base_instruction.append(char)
        test_str = barcode[len(base_instruction):]
        while len(test_str) % len(base_instruction) != 0:
            test_str += '?'
        expected_matches: int = len(test_str) // len(base_instruction)
        pattern = '(' + base_regex_pattern + '){' + f'{expected_matches}'+ '}' 
        result = re.search(pattern, test_str)
        if result is not None:
            # If possible, create the instruction that can be used to generate the barcode.
            # Else, we need to continue searching for a prefix pattern.
            # print(f"{pattern} matches all of {test_str}!")
            matches = re.findall(base_regex_pattern, test_str)
            instruction = base_instruction[:]
            correct = True
            # print(f"matches: {matches}")
            for match in matches:
                for idx, character in enumerate(match):
                    if instruction[idx] == '?' and character != '?':
                        instruction[idx] = character
                    elif instruction[idx] != '?' and instruction[idx] != character and character != '?':
                        # print(f"instruction {instruction} conflicts with {match} at index {idx}")
                        correct = False
                        break
            if correct:
                print(f"The instruction \"{reduce(lambda x, y: x + y, instruction)}\" will be used to print \"{barcode}\".")
                return len(instruction)
    print(f"Did not find a match, which should not happen!")
    return len(base_instruction)
    
if __name__ == "__main__":
    main()