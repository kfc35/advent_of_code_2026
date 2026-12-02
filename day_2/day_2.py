import os
import sys
def main():
    program = get_input()
    
    # Part One
    print(f"Part One: {get_distance(program)}")
    
def get_distance(program):
    current_idx = 0
    distance = 0
    pattern = 'roygbv'
    for waypoint in program:
        idx = pattern.index(waypoint)
        if idx < current_idx:
            distance += len(pattern) - (current_idx - idx) 
        elif idx == current_idx:
            distance += len(pattern)
        else: 
            distance += idx - current_idx
        current_idx = idx
    return distance
    
def get_input():
    
    with open(os.path.join(sys.path[0], "input.txt")) as f:
        return f.readline()
    
if __name__ == "__main__":
    main()