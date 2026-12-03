import os
import sys
def main():
    program = get_input()
    
    print(f"Part One: {get_distance(program)}")
    
    # Construct Longest Program
    waypoint_counts = {}
    for waypoint in program:
        if waypoint_counts.get(waypoint):
            waypoint_counts[waypoint] += 1
        else:
            waypoint_counts[waypoint] = 1
    longest_program = ''
    for waypoint in 'rvbgyo':
        for idx in range(0, waypoint_counts.get(waypoint, 0)):
            longest_program += waypoint
    print(f"Part Two: {get_distance(longest_program)}")
    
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