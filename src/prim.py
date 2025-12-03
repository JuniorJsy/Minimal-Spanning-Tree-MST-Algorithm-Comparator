# prim.py
import heapq
from typing import List, Tuple

def prim_mst_from_edges(n: int, edges: List[Tuple[int,int,int]]):
    """
    Implementation classique de Prim via tas (heap).
    edges: list of (u,v,w)
    Return: (mst_edges_list, total_weight)
    """
    adj = [[] for _ in range(n)]
    for u,v,w in edges:
        adj[u].append((v,w))
        adj[v].append((u,w))
    visited = [False]*n
    visited[0] = True
    heap = []
    for v,w in adj[0]:
        heapq.heappush(heap, (w, 0, v))
    mst = []
    total = 0
    while heap and len(mst) < n-1:
        w,u,v = heapq.heappop(heap)
        if visited[v]:
            continue
        visited[v] = True
        mst.append((u,v,w))
        total += w
        for to, w2 in adj[v]:
            if not visited[to]:
                heapq.heappush(heap, (w2, v, to))
    return mst, total

