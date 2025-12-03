# utils.py
import random
from collections import defaultdict, deque

class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0]*n
    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x
    def union(self, a, b):
        ra = self.find(a)
        rb = self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            self.parent[ra] = rb
        else:
            self.parent[rb] = ra
            if self.rank[ra] == self.rank[rb]:
                self.rank[ra] += 1
        return True

def generate_random_graph(n, density=0.3, max_weight=100, connected=True, seed=None):
    """
    Retourne : (n, edge_list) edge_list = [(u, v, w), ...]
    """
    if seed is not None:
        random.seed(seed)
    edges = []
    # pour assurer connexité on crée d'abord une chaîne
    if connected and n > 1:
        for i in range(n-1):
            w = random.randint(1, max_weight)
            edges.append((i, i+1, w))
    for u in range(n):
        for v in range(u+1, n):
            if connected and v == u+1:
                continue
            if random.random() < density:
                w = random.randint(1, max_weight)
                edges.append((u, v, w))
    return n, edges

def edges_to_adj(n, edges):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj

def kruskal_mst(n, edges):
    """
    Kruskal standard. edges is list of (u,v,w).
    Returns list of edges in MST and total weight.
    """
    edges_sorted = sorted(edges, key=lambda x: x[2])
    dsu = DSU(n)
    mst = []
    total = 0
    for u,v,w in edges_sorted:
        if dsu.union(u, v):
            mst.append((u, v, w))
            total += w
            if len(mst) == n-1:
                break
    return mst, total

