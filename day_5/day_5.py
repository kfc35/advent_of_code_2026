from collections.abc import Callable
import os
import sys
import re
from functools import reduce
def main():
    input: list[str] = get_input()
    buttons: list[Button] = [Button(btn_name) for btn_name in input]
    
    first_round: dict[str, str] = press_another_button(buttons, {'[0]': '0'})
    second_round: dict[str, str] = press_another_button(buttons, first_round)
    third_round: dict[str, str] = press_another_button(buttons, second_round)
    unique_displays = set([int(display) for _, display in (first_round | second_round | third_round).items()])
    
    print(f"Part One: {reduce(lambda x, y: x + y, unique_displays)}")
    
def press_another_button(buttons: list[Button], previous_round: dict[str, str]) -> dict[str, str]:
    current_round = {}
    for button in buttons:
        for seq, display in previous_round.items():
            next_seq = seq + button.name
            current_round[next_seq] = button.action(display)
    return current_round
    
def get_input() -> list[str] :
    with open(os.path.join(sys.path[0], "input.txt")) as f:
        return f.readline().split()
    
class Button:
    def __init__(self, name: str):
        self.name = name
        self.action = get_action(name)
    
### Functions to get the various buttons as functions that act on a string.
def get_action(input: str) -> Callable[[str], str]:
    match = re.search(r'\[([0-9])\]', input)
    if match is not None:
        print(f"{input} is an append")
        return append_button(match.group(1))
    
    match = re.search(r'\[\*([0-9])\]', input)
    if match is not None:
        print(f"{input} is a multiply")
        return multiply_button(match.group(1))
    
    match = re.search(r'\[/([0-9])\]', input)
    if match is not None:
        print(f"{input} is a divide")
        return divide_button(match.group(1))
    
    match = re.search(r'\[([0-9])->([0-9])\]', input)
    if match is not None:
        print(f"{input} is a replace")
        return replace_button(match.group(1), match.group(2))
    
    match = re.search(r'\[oct\]', input)
    if match is not None:
        print(f"{input} is an oct")
        return oct_button()
    
    match = re.search(r'\[bksp\]', input)
    if match is not None:
        print(f"{input} is a backspace")
        return backspace_button()
    print(f"Could not convert {input} into a button action")
    return lambda x: x

def append_button(number: str) -> Callable[[str], str]:
    def apply(input: str) -> str:
        if input == '0':
            return number
        return input + number
    return apply

def multiply_button(number: str) -> Callable[[str], str]:
    def apply(input: str) -> str:
        return str(int(input) * int(number))
    return apply

def divide_button(number: str) -> Callable[[str], str]:
    def apply(input: str) -> str:
        return str(int(input) // int(number))
    return apply

def replace_button(from_number: str, to_number: str) -> Callable[[str], str]:
    def apply(input: str) -> str:
        return input.replace(from_number, to_number)
    return apply

def oct_button() -> Callable[[str], str]:
    def apply(input: str) -> str:
        # strips the "0o" portion of the string
        return oct(int(input))[2:]
    return apply

def backspace_button() -> Callable[[str], str]:
    def apply(input: str) -> str:
        if int(input) < 10:
            return '0'
        return input[:len(input) - 1]
    return apply
    
if __name__ == "__main__":
    main()