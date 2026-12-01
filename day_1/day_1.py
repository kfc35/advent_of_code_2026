import os
import sys
def main():
    ids = get_input()
    # Make map of id to count
    
    # Sort the map by count
    
    # Get the top 3 ids
    print(ids)
    
def get_input():
    input = []
    with open(os.path.join(sys.path[0], "input.txt")) as f:
        while True:
            line = f.readline()
            if not line:
                break
            input.append(int(line.strip()))
    return input
    
if __name__ == "__main__":
    main()