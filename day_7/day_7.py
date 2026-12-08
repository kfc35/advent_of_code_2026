from collections.abc import Callable
import os
import pprint
import sys
import re
import numpy as np
from functools import reduce
def main():
    instructions = get_input()
    aliases = get_aliases(instructions)
    locations: dict[str, tuple[int, int]] = init_locations(instructions, aliases)
    while True:
        old_size = len(locations)
        load_locations_straightforward(instructions, aliases, locations)
        load_locations_complex(instructions, aliases, locations)
        load_locations_complex_two(instructions, aliases, locations)
        print("--- Finished an Iteration")
        if old_size == len(locations):
            print(f"Did not load any new locations, breaking out")
            break
    print(f"Part One: {locations["SHOVEL"]}")

    # Collect all unique ids
    vars = get_variables(instructions)
    
    # Load matrices
    x_matrix, x_dep_vars, y_matrix, y_dep_vars = create_matrices(instructions, vars)
    # Matrix is not square, so use lstsq
    x_soln = np.linalg.lstsq(x_matrix, x_dep_vars)
    y_soln = np.linalg.lstsq(y_matrix, y_dep_vars)
    shovel_index = vars.index('SHOVEL')
    goal_index = vars.index('X')
    
    print(f"Part One with new algo: {x_soln[0][shovel_index]},{y_soln[0][shovel_index]}")
    print(f"Part Two: {x_soln[0][goal_index]},{y_soln[0][goal_index]}")
    
    
### PART TWO LIN ALG ###
def create_matrices(instructions: list[str], vars: list[str]) -> tuple[list[list[int]], list[int], list[list[int]], list[int]]:
    # Load matrices
    x_matrix: list[list[int]] = []
    x_dep_vars: list[int] = []
    y_matrix: list[list[int]] = []
    y_dep_vars: list[int] = []
    for inst in instructions:
        x_row: list[int] =  [0] * len(vars)
        y_row: list[int] =  [0] * len(vars)
        result = re.search(r'([A-Z]+) is at ([0-9]+),([0-9]+)', inst)
        if result is not None:
            # A_x = X
            x_row[vars.index(result.group(1))] = 1
            x_matrix.append(x_row)
            x_dep_vars.append(int(result.group(2)))
            
            y_row[vars.index(result.group(1))] = 1
            y_matrix.append(y_row)
            y_dep_vars.append(int(result.group(3)))
            continue
        
        result = re.search(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', inst)
        if result is not None:
            # A_x = (B_x + C_x) / 2
            x_row[vars.index(result.group(1))] = -2
            x_row[vars.index(result.group(2))] = 1
            x_row[vars.index(result.group(3))] = 1
            x_matrix.append(x_row)
            x_dep_vars.append(0)
            
            y_row[vars.index(result.group(1))] = -2
            y_row[vars.index(result.group(2))] = 1
            y_row[vars.index(result.group(3))] = 1
            y_matrix.append(y_row)
            y_dep_vars.append(0)
            continue
        
        result = re.search(r'([A-Z]+) is ([+-][0-9]+),([+-][0-9]+) from ([A-Z]+)', inst)
        if result is not None:
            # A_x = B_x + dx becomes -A_x + B_x = - dx
            x_row[vars.index(result.group(1))] = -1
            x_row[vars.index(result.group(4))] = 1
            x_matrix.append(x_row)
            x_dep_vars.append(-int(result.group(2)))
            
            y_row[vars.index(result.group(1))] = -1
            y_row[vars.index(result.group(4))] = 1
            y_matrix.append(y_row)
            y_dep_vars.append(-int(result.group(3)))
            continue
    return (x_matrix, x_dep_vars, y_matrix, y_dep_vars)

def get_variables(instructions: list[str]) -> list[str]:
    unique_names = set()
    for inst in instructions:
        result = re.search(r'([A-Z]+) is at ([0-9]+),([0-9]+)', inst)
        if result is not None:
            unique_names.add(result.group(1))
            continue
        
        result = re.search(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', inst)
        if result is not None:
            unique_names.add(result.group(1))
            unique_names.add(result.group(2))
            unique_names.add(result.group(3))
            continue
        
        result = re.search(r'([A-Z]+) is ([+-][0-9]+),([+-][0-9]+) from ([A-Z]+)', inst)
        if result is not None:
            unique_names.add(result.group(1))
            unique_names.add(result.group(4))
            continue
    variables = list(unique_names)
    variables.sort()
    return variables
    
### PART ONE NAIVE APPROACH ###
def init_locations(instructions: list[str], aliases: dict[str, set[str]]) -> dict[str, tuple[int, int]]:
    locations: dict[str, tuple[int, int]] = {}
    for inst in instructions:
        result = re.search(r'([A-Z]+) is at ([0-9]+),([0-9]+)', inst)
        if result is not None:
            name = result.group(1)
            x = int(result.group(2))
            y = int(result.group(3))
            set_location(name, (x, y), aliases, locations)
    return locations                    

###
# Loads straightforward locations i.e. ones that can be deduced from looking at previously deduced locations and
# only one instruction.
###
def load_locations_straightforward(instructions: list[str], aliases: dict[str, set[str]], locations: dict[str, tuple[int, int]]):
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
                    continue
                known_other = first_loc if locations.get(first_loc) is not None else second_loc
                unknown_other = first_loc if known_other == second_loc else second_loc
                dx = locations[name][0] - locations[known_other][0]
                dy = locations[name][1] - locations[known_other][1]
                set_location(unknown_other, (locations[name][0] + dx, locations[name][1] + dy), aliases, locations)
                continue
            # The first location needs to be filled in
            # Both other locations must be known to proceed
            if locations.get(first_loc) is None or locations.get(second_loc) is None:
                continue
            x = (locations[first_loc][0] + locations[second_loc][0]) // 2
            y = (locations[first_loc][1] + locations[second_loc][1]) // 2
            set_location(name, (x, y), aliases, locations)
            continue
        result = re.search(r'([A-Z]+) is ([+-][0-9]+),([+-][0-9]+) from ([A-Z]+)', inst)
        if result is not None:
            name = result.group(1)
            other_loc = result.group(4)
            dx = int(result.group(2))
            dy = int(result.group(3))
            if locations.get(name) is None and locations.get(other_loc) is not None:
                set_location(name, (locations[other_loc][0] + dx, locations[other_loc][1] + dy), aliases, locations)
            elif locations.get(name) is not None and locations.get(other_loc) is None:
                set_location(other_loc, (locations[name][0] - dx, locations[name][1] - dy), aliases, locations)
    return locations

### Loads more complex locations that require looking at multiple instructions at a time.
def load_locations_complex(instructions: list[str], aliases: dict[str, set[str]], locations: dict[str, tuple[int, int]]):
    for inst in instructions:
        # For the following pair of instructions
        #   A is between B and C (or C is between A and B)
        #   A is X,Y from B (or B is X,Y from A)
        # If you only know C, you can actually deduce A and B.
        btwn_res = re.search(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', inst)
        if btwn_res is None:
            
            continue
        loc_1: str = btwn_res.group(1)
        loc_2: str = btwn_res.group(2)
        loc_3: str = btwn_res.group(3)
        known_locations = list(filter(lambda x: locations.get(x) is not None, [loc_1, loc_2, loc_3]))
        if len(known_locations) != 1:
            continue
        
        known = known_locations[0]
        maybe_init_aliases(aliases, [loc_1, loc_2, loc_3])
        unknown_locations = reduce(lambda x, y: x.union(y), [aliases[x] for x in list(filter(lambda x: locations.get(x) is None, [loc_1, loc_2, loc_3]))])
        for second_inst in instructions:
            relative_pos_res = re.search(r'([A-Z]+) is ([+-][0-9]+),([+-][0-9]+) from ([A-Z]+)', second_inst)
            if relative_pos_res is None:
                continue
            to_loc = relative_pos_res.group(1)
            from_loc = relative_pos_res.group(4)
            if to_loc not in unknown_locations or from_loc not in unknown_locations:
                continue
            print(f"complex one combining {inst} and {second_inst} because we know {known} {locations[known]}")
            dx = int(relative_pos_res.group(2))
            dy = int(relative_pos_res.group(3))
            if known == btwn_res.group(1):
                # the known location is halfway between the two unknown locations, which we know the distance of
                set_location(to_loc, (locations[known][0] + (dx // 2), locations[known][1] + (dy // 2)), aliases, locations)
                set_location(from_loc, (locations[known][0] - (dx // 2), locations[known][1] - (dy // 2)), aliases, locations)
                break
            else:
                # For "A is between B and C / C and B" where we know C
                # The known is closer to A and farthest from B.
                second_unknown = btwn_res.group(1)
                farthest_unknown = btwn_res.group(2) if btwn_res.group(3) == known else btwn_res.group(3)
                # If the inst is specified from B to A, we have to negate dx and dy to orient correctly.
                if farthest_unknown == relative_pos_res.group(1):
                    dx = -dx
                    dy = -dy
                set_location(second_unknown, (locations[known][0] - dx, locations[known][1] - dy), aliases, locations)
                set_location(farthest_unknown, (locations[known][0] - 2 * dx, locations[known][1] - 2 * dy), aliases, locations)
                break  
            
### Loads more complex locations that require looking at multiple instructions at a time.
### This is the same as load_locations_complex but looking at the two statement types in reverse.
def load_locations_complex_two(instructions: list[str], aliases: dict[str, set[str]], locations: dict[str, tuple[int, int]]):
    for inst in instructions:
        # For the following pair of instructions
        #   A is X,Y from B (or B is X,Y from A)
        #   A is between B and C (or C is between A and B)
        # If you only know C, you can actually deduce A and B.
        relative_pos_res = re.search(r'([A-Z]+) is ([+-][0-9]+),([+-][0-9]+) from ([A-Z]+)', inst)
        if relative_pos_res is None:
            continue
        to_loc: str = relative_pos_res.group(1)
        from_loc: str = relative_pos_res.group(4)
        if locations.get(to_loc) is not None or locations.get(from_loc) is not None:
            continue
        maybe_init_aliases(aliases, [to_loc, from_loc])
        for second_inst in instructions:
            btwn_res = re.search(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', second_inst)
            if btwn_res is None:
                continue
            loc_1: str = btwn_res.group(1)
            loc_2: str = btwn_res.group(2)
            loc_3: str = btwn_res.group(3)
            known_locations = list(filter(lambda x: locations.get(x) is not None, [loc_1, loc_2, loc_3]))
            if len(known_locations) != 1:
                continue
            # known must be neither to_loc or from_loc
            known = known_locations[0]
            unknown_locations = reduce(lambda x, y: x.union(y), [aliases[x] for x in list(filter(lambda x: locations.get(x) is None, [loc_1, loc_2, loc_3]))])
            if to_loc not in unknown_locations or from_loc not in unknown_locations:
                # print(f"{inst} and {second_inst} are not compatible")
                continue
            print(f"complex two combining {inst} and {second_inst} because we know {known} {locations[known]}")
            dx = int(relative_pos_res.group(2))
            dy = int(relative_pos_res.group(3))
            if known == btwn_res.group(1):
                # the known location is halfway between the two unknown locations, which we know the distance of
                set_location(relative_pos_res.group(1), (locations[known][0] + (dx // 2), locations[known][1] + (dy // 2)), aliases, locations)
                set_location(relative_pos_res.group(4), (locations[known][0] - (dx // 2), locations[known][1] - (dy // 2)), aliases, locations)
                break
            else:
                # For "A is between B and C / C and B" where we know C
                # The known is closer to A and farthest from B.
                second_unknown = btwn_res.group(1)
                farthest_unknown = btwn_res.group(2) if btwn_res.group(3) == known else btwn_res.group(3)
                # If the inst is specified from B to A, we have to negate dx and dy to orient correctly.
                if farthest_unknown == relative_pos_res.group(1):
                    dx = -dx
                    dy = -dy
                set_location(second_unknown, (locations[known][0] - dx, locations[known][1] - dy), aliases, locations)
                set_location(farthest_unknown, (locations[known][0] - 2 * dx, locations[known][1] - 2 * dy), aliases, locations)
                break  
            
def set_location(name: str, location: tuple[int, int], aliases: dict[str, set[str]], locations: dict[str, tuple[int, int]]):
    locations[name] = location
    other_names = aliases.get(name)
    if other_names is not None:
        for other_name in other_names:
            locations[other_name] = locations[name]      

### Scans all the instructions for all possible redundant namings
### and collects them into a dictionary.
### Only looks at instructions structured the same
def get_aliases(instructions: list[str]) -> dict[str, set[str]]:
    aliases: dict[str, set[str]] = {}
    while True:
        previous_size = len(aliases)
        for inst in instructions:
            # retrieve Aliases for btwn instructions.
            result = re.search(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', inst)
            if result is not None:
                name_1 = result.group(1)
                btwn_1 = result.group(2)
                btwn_and_1 = result.group(3)
                maybe_init_aliases(aliases, [name_1, btwn_1, btwn_and_1])
                for second_inst in instructions:
                    second_res = re.search(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', second_inst)
                    if second_res is not None:
                        name_2 = second_res.group(1)
                        btwn_2 = second_res.group(2)
                        btwn_and_2 = second_res.group(3)
                        maybe_init_aliases(aliases, [name_2, btwn_2, btwn_and_2])
                        # Only the first name differs between the two instructions
                        if name_1 not in aliases[name_2] and btwn_1 in aliases[btwn_2].union([btwn_and_2]) and btwn_and_1 in aliases[btwn_2].union([btwn_and_2]):
                            combine_aliases(aliases, name_1, name_2)
                        # Only one of the "between" locations differ between the two instructions
                        elif name_1 in aliases[name_2] and len(list(filter(lambda x: x in aliases[btwn_2].union(aliases[btwn_and_2]), [btwn_1, btwn_and_1]))) == 1:
                            loc_1 = btwn_and_1 if btwn_1 in aliases[btwn_2].union(aliases[btwn_and_2]) else btwn_1
                            loc_2 = btwn_and_2 if btwn_2 in aliases[btwn_1].union(aliases[btwn_and_1]) else btwn_2
                            combine_aliases(aliases, loc_1, loc_2)
                continue
            result = re.search(r'([A-Z]+) is ([+-][0-9]+),([+-][0-9]+) from ([A-Z]+)', inst)
            if result is not None:
                name_1 = result.group(1)
                dx_1 = int(result.group(2))
                dy_1 = int(result.group(3))
                from_1 = result.group(4)
                maybe_init_aliases(aliases, [name_1, from_1])
                for second_inst in instructions:
                    second_res = re.search(r'([A-Z]+) is ([+-][0-9]+),([+-][0-9]+) from ([A-Z]+)', second_inst)
                    if second_res is not None:   
                        name_2 = second_res.group(1)
                        dx_2 = int(second_res.group(2))
                        dy_2 = int(second_res.group(3))
                        from_2 = second_res.group(4)
                        maybe_init_aliases(aliases, [name_2, from_2])
                        if dx_1 == dx_2 and dy_1 == dy_2:
                            if name_1 in aliases[name_2] and from_1 not in aliases[from_2]:
                                combine_aliases(aliases, from_1, from_2)
                            elif name_1 not in aliases[name_2] and from_1 in aliases[from_2]:
                                combine_aliases(aliases, name_1, name_2)
                        if dx_1 == -dx_2 and dy_1 == -dy_2:
                            if name_1 in aliases[from_2] and from_1 not in aliases[name_2]:
                                combine_aliases(aliases, from_1, name_2)
                            elif name_1 not in aliases[from_2] and from_1 in aliases[name_2]:
                                combine_aliases(aliases, name_1, from_2)
        if previous_size == len(aliases):
            break
    return aliases

def combine_aliases(aliases: dict[str, set[str]], alias_1: str, alias_2: str):
    alias_set = aliases[alias_1].union(aliases[alias_2])
    for alias in alias_set:
        aliases[alias] = alias_set
    
def maybe_init_aliases(aliases: dict[str, set[str]], names: list[str]):
    for name in names:
        if aliases.get(name) is None:
            aliases[name] = {name}
    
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