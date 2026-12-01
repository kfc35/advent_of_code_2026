import operator
import os
import sys
def main():
    ids = get_input()
    # Make dictionary of id to count
    id_to_count = {}
    for id in ids:
        if id_to_count.get(id):
            id_to_count[id] += 1
        else:
            id_to_count[id] = 1
    
    sorted_ids = []
    for item in sorted(id_to_count.items(), key=operator.itemgetter(1), reverse = True):
        sorted_ids.append(int(item[0]))
    
    # Get the most common ids
    print(sorted_ids[0] * sorted_ids[1] * sorted_ids[2])
    # Get the last common ids
    print(sorted_ids[-3] * sorted_ids[-2] * sorted_ids[-1] )
    
def get_input():
    input = []
    with open(os.path.join(sys.path[0], "input.txt")) as f:
        while True:
            line = f.readline()
            if not line:
                break
            input.append(line.strip())
    return input
    
if __name__ == "__main__":
    main()