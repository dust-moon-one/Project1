import sys
import time

# Increase the recursion depth to prevent stack overflows caused by deep graphs.
sys.setrecursionlimit(200000)

def find_bridges():
    # 1. Identify the data source: a file or standard input
    if len(sys.argv) > 1:
        f = open(sys.argv[1], 'r')
    else:
        f = sys.stdin

    
    def get_input():
        for line in f: 
            for word in line.split():
                yield word
    
    input_gen = get_input()
    
    try:
        n = int(next(input_gen))
        m = int(next(input_gen))
    except StopIteration:
        return
    
    # Build the adjacency list
    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        try:
            u = int(next(input_gen))
            v = int(next(input_gen))
            adj[u].append(v)
            adj[v].append(u)
        except StopIteration:
            break
    
    # Data reading completed. Close the file
    if f is not sys.stdin:
        f.close()

    # ------------------------------------------------
    # 3. The core algorithm’s timer begins (only accounting for the time taken by the algorithm to process).
    # ------------------------------------------------
    start_time = time.time()

    dfn = [0] * (n + 1)
    low = [0] * (n + 1)
    bridges = []
    timer = 0

    def dfs(u, p):
        nonlocal timer
        timer += 1
        dfn[u] = low[u] = timer
        
        for v in adj[u]:
            # Pathway 1: Is v my parent? (SKIP)
            if v == p:
                continue
            
            # Pathway 2: Is v already visited? (UPDATE low[u] via back-edge)
            if dfn[v] != 0:
                low[u] = min(low[u], dfn[v])
            
            # Pathway 3: Is v unvisited? (RECURSE)
            else:
                dfs(v, u)
                # Post-recursion Return: Update low[u]
                low[u] = min(low[u], low[v])
                # Bridge Check
                if low[v] > dfn[u]:
                    bridges.append((u, v) if u < v else (v, u))

    for i in range(1, n + 1):
        if dfn[i] == 0:
            dfs(i, -1)

    bridges.sort()

    # End the time accounting
    end_time = time.time()
    # ------------------------------------------------

    # 4. Print the results
    print(len(bridges))
    for u, v in bridges:
        print(f"{u} {v}")
    
    # 5.Output the runtime of the algorithm.
    print(f"\n[Algorithm Execution Time]: {end_time - start_time:.4f} seconds", file=sys.stderr)

if __name__ == "__main__":
    find_bridges()