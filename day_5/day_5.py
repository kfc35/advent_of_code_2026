from collections.abc import Callable
import os
import sys
import re
from functools import reduce
def main():
    input: list[str] = get_input()
    buttons: list[Button] = [Button(btn_name) for btn_name in input]
    unique_displays: set[str] = set('0')
    
    first_round: set[str] = press_another_button(buttons, unique_displays)
    second_round: set[str] = press_another_button(buttons, unique_displays | first_round)
    unique_displays |= first_round | second_round
    previous_sum = reduce(lambda x, y: x + y, [int(x) for x in unique_displays])
    
    current_round: set[str] = press_another_button(buttons, unique_displays)
    unique_displays |= current_round
    sum = reduce(lambda x, y: x + y, [int(x) for x in unique_displays])
    print(f"Part One: {sum}")
    
    while sum != previous_sum:
        previous_sum = sum
        current_round = press_another_button(buttons, current_round)
        unique_displays |= current_round
        sum = reduce(lambda x, y: x + y, [int(x) for x in unique_displays])
    print(f"Part Two: {sum}")
    
def press_another_button(buttons: list[Button], unique_displays: set[str]) -> set[str]:
    current_round = set()
    for button in buttons:
        for display in unique_displays:
            current_round.add(button.action(display))
    return current_round
    
def get_input() -> list[str] :
    with open(os.path.join(sys.path[0], "input.txt")) as f:
        return f.readline().split()
    
class Button:
    def __init__(self, name: str):
        self.name = name
        self.action = get_action(name)
    
### Functions to get the various buttons as functions that act on a string.
### Logic pertaining to restricting the length of the returned string to four characters
### is for Part Two
def get_action(input: str) -> Callable[[str], str]:
    match = re.search(r'\[([0-9])\]', input)
    if match is not None:
        return append_button(match.group(1))
    
    match = re.search(r'\[\*([0-9])\]', input)
    if match is not None:
        return multiply_button(match.group(1))
    
    match = re.search(r'\[/([0-9])\]', input)
    if match is not None:
        return divide_button(match.group(1))
    
    match = re.search(r'\[([0-9])->([0-9])\]', input)
    if match is not None:
        return replace_button(match.group(1), match.group(2))
    
    match = re.search(r'\[oct\]', input)
    if match is not None:
        return oct_button()
    
    match = re.search(r'\[bksp\]', input)
    if match is not None:
        return backspace_button()
    print(f"Could not convert {input} into a button action")
    return lambda x: x

def append_button(number: str) -> Callable[[str], str]:
    def apply(input: str) -> str:
        if input == '0':
            return number
        result = input + number
        if len(result) > 4:
            return input
        return result
    return apply

def multiply_button(number: str) -> Callable[[str], str]:
    def apply(input: str) -> str:
        result = str(int(input) * int(number))
        if len(result) > 4:
            return input
        return result
    return apply

def divide_button(number: str) -> Callable[[str], str]:
    def apply(input: str) -> str:
        result = str(int(input) // int(number))
        if len(result) > 4:
            return input
        return result
    return apply

def replace_button(from_number: str, to_number: str) -> Callable[[str], str]:
    def apply(input: str) -> str:
        result = input.replace(from_number, to_number)
        if len(result) > 4:
            return input
        return result
    return apply

def oct_button() -> Callable[[str], str]:
    def apply(input: str) -> str:
        # strips the "0o" portion of the string
        result = oct(int(input))[2:]
        if len(result) > 4:
            return input
        return result
    return apply

def backspace_button() -> Callable[[str], str]:
    def apply(input: str) -> str:
        if int(input) < 10:
            return '0'
        result = input[:len(input) - 1]
        if len(result) > 4:
            return input
        return result
    return apply
    
if __name__ == "__main__":
    main()