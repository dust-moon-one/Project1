import random

def generate_test_file(filename="input_large.txt", n=10000, m=1000000):
    print(f"Generating {m} edges for {n} vertices...")
    edges = set()
    
    # 随机生成 m 条不重复的边
    while len(edges) < m:
        u = random.randint(1, n)
        v = random.randint(1, n)
        if u != v:
            # 保证 u < v 且不重复
            edge = (u, v) if u < v else (v, u)
            edges.add(edge)
    
    with open(filename, "w") as f:
        f.write(f"{n} {m}\n")
        for u, v in edges:
            f.write(f"{u} {v}\n")
    print(f"Success! Test file '{filename}' created.")

if __name__ == "__main__":
    generate_test_file()