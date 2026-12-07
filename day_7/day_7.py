from collections.abc import Callable
import os
import pprint
import sys
import re
from functools import reduce
def main():
    instructions = get_input()
    locations: dict[str, tuple[int, int]] = init_locations(instructions)
    
    while True:
        old_size = len(locations)
        load_more_simple_locations(instructions, locations)
        if old_size == len(locations):
            print(f"Did not load any new locations, breaking out")
            break
    print(f"Part One: {locations["SHOVEL"]}")
        
    # TODO might have to consolidate instructions:
    # 1) If A is between B and C and A is between C and D, B must equal D
    # 2) There are some instructions where 
    #   A is X, Y from B 
    #   C is X, Y from B
    # Which can reduce to knowing that A is C
    # (Also the same for A is X, Y from B and A is X, Y from C => B = C)
    # 3) Hypothetically, there can also be:
    #   A is X, Y from B and
    #   A is halfway between B and C (or C is halfway between A and B)
    # Which implies that A is -X, -Y from C
    # In this particular case, if you only know C, you CAN deduce A and B!
    
    # pprint.pprint(locations)
    # print(f"Part Two: {locations["X"]}")
    
def init_locations(instructions: list[str]) -> dict[str, tuple[int, int]]:
    locations: dict[str, tuple[int, int]] = {}
    for inst in instructions:
        result = re.search(r'([A-Z]+) is at ([0-9]+),([0-9]+)', inst)
        if result is not None:
            name = result.group(1)
            x = int(result.group(2))
            y = int(result.group(3))
            locations[name] = (x, y)
    return locations

###
# Loads straightforward locations i.e. ones that can be deduced from looking at previously deduced locations and
# only one instruction at a time
###
def load_more_simple_locations(instructions: list[str], locations: dict[str, tuple[int, int]]):
    for inst in instructions:
        result = re.search(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', inst)
        if result is not None:
            name = result.group(1)
            first_loc = result.group(2)
            second_loc = result.group(3)
            if locations.get(name) is not None:
                # Need one other location
                other_locations_are_both_unknown = locations.get(first_loc) is None and locations.get(second_loc) is None
                other_locations_are_both_known = locations.get(first_loc) is not None and locations.get(second_loc) is not None
                if other_locations_are_both_unknown or other_locations_are_both_known:
                    if other_locations_are_both_unknown:
                        print(f"{inst}")
                    continue
                known_other = first_loc if locations.get(first_loc) is not None else second_loc
                unknown_other = first_loc if known_other == second_loc else second_loc
                dx = locations[name][0] - locations[known_other][0]
                dy = locations[name][1] - locations[known_other][1]
                
                locations[unknown_other] = (locations[name][0] + dx, locations[name][1] + dy)
                # print(f"{name} {locations[name]} and {known_other} {locations[known_other]} so {unknown_other} {locations[unknown_other]} ")
                continue
            # The first location needs to be filled in
            # Both other locations must be known to proceed
            if locations.get(first_loc) is None or locations.get(second_loc) is None:
                print(f"{inst}")
                continue
            x = (locations[first_loc][0] + locations[second_loc][0]) // 2
            y = (locations[first_loc][1] + locations[second_loc][1]) // 2
            locations[name] = (x, y)
            continue
        result = re.search(r'([A-Z]+) is ([+-][0-9]+),([+-][0-9]+) from ([A-Z]+)', inst)
        if result is not None:
            name = result.group(1)
            other_loc = result.group(4)
            dx = int(result.group(2))
            dy = int(result.group(3))
            if locations.get(name) is None and locations.get(other_loc) is not None:
                locations[name] = (locations[other_loc][0] + dx, locations[other_loc][1] + dy)
            elif locations.get(name) is not None and locations.get(other_loc) is None:
                locations[other_loc] = (locations[name][0] - dx, locations[name][1] - dy)
                # print(f"{name} was known at {locations[name]} so we deduced {other_loc} {locations[other_loc]}")
            elif locations.get(name) is None and locations.get(other_loc) is None:
                print(f"{inst}")
    return locations
    
def get_input() -> list[str] :
    instructions: list[str] = []
    with open(os.path.join(sys.path[0], "input.txt")) as f:
        while True:
            line = f.readline()
            if not line:
                break
            instructions.append(line.strip())
    return instructions
    
if __name__ == "__main__":
    main()