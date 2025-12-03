# kkt.py
"""
Implémentation Karger-Klein-Tarjan (KKT) pour MST.
Approche :
- Cas de base : si n petit -> Kruskal
- Appliquer quelques étapes de Boruvka pour réduire n
- Échantillonner chaque arête avec p=1/2 -> Gs
- Calculer récursivement MST(Ms) de Gs
- Utiliser Ms pour filtrer F-heavy edges (si poids(e) > max_edge_on_path_in_Ms(u,v) alors F-heavy)
- Contracter comp. résultantes et récursion sur le graphe filtré
"""

import random
from collections import defaultdict, deque
from typing import List, Tuple

from utils import DSU, kruskal_mst

# --- utilitaires pour max-edge-on-path (binary lifting) ---
def build_tree_adj(n, edges):
    adj = [[] for _ in range(n)]
    for u,v,w in edges:
        adj[u].append((v,w))
        adj[v].append((u,w))
    return adj

def preprocess_lca_max(n, tree_adj, root=0):
    """
    Préprocess pour répondre à max edge on path queries en O(log n)
    Retourne: parent[k][v], max_up[k][v], depth[v]
    """
    LOG = max(1, (n).bit_length())
    parent = [[-1]*n for _ in range(LOG)]
    max_up = [[0]*n for _ in range(LOG)]
    depth = [-1]*n

    # BFS/stack to set parent[0] and depth
    stack = [root]
    depth[root] = 0
    parent[0][root] = -1
    q = deque([root])
    while q:
        u = q.popleft()
        for v,w in tree_adj[u]:
            if depth[v] == -1:
                depth[v] = depth[u] + 1
                parent[0][v] = u
                max_up[0][v] = w
                q.append(v)

    for k in range(1, LOG):
        for v in range(n):
            if parent[k-1][v] != -1:
                parent[k][v] = parent[k-1][parent[k-1][v]]
                max_up[k][v] = max(max_up[k-1][v], max_up[k-1][parent[k-1][v]])
            else:
                parent[k][v] = -1
                max_up[k][v] = max_up[k-1][v]

    return parent, max_up, depth

def max_on_path(u, v, parent, max_up, depth):
    if u == v:
        return 0
    LOG = len(parent)
    res = 0
    if depth[u] < depth[v]:
        u, v = v, u
    # lift u up to depth v
    diff = depth[u] - depth[v]
    k = 0
    while diff:
        if diff & 1:
            res = max(res, max_up[k][u])
            u = parent[k][u]
        diff >>= 1
        k += 1
    if u == v:
        return res
    for k in range(LOG-1, -1, -1):
        if parent[k][u] != -1 and parent[k][u] != parent[k][v]:
            res = max(res, max_up[k][u], max_up[k][v])
            u = parent[k][u]
            v = parent[k][v]
    # last step to their parent
    res = max(res, max_up[0][u], max_up[0][v])
    return res

# --- Boruvka ---
def boruvka_once(n, edges):
    """
    Une seule passe de Boruvka : pour chaque composante on sélectionne l'arête minimale sortante.
    Retourne :
    - new_components (DSU after unions)
    - selected_edges (list of edges chosen by Boruvka)
    - comp_count
    """
    dsu = DSU(n)
    # cheapest edge for each component
    cheapest = dict()
    for u,v,w in edges:
        ru = dsu.find(u)
        rv = dsu.find(v)
        if ru == rv:
            continue
        # check for u-component
        if ru not in cheapest or cheapest[ru][2] > w:
            cheapest[ru] = (u,v,w)
        if rv not in cheapest or cheapest[rv][2] > w:
            cheapest[rv] = (u,v,w)
    selected = []
    for comp, e in cheapest.items():
        u,v,w = e
        if dsu.union(u, v):
            selected.append(e)
    # count components
    comps = set(dsu.find(i) for i in range(n))
    return dsu, selected, len(comps)

def boruvka_reduce(n, edges, min_reduce=2):
    """
    Applique plusieurs passes de Boruvka jusqu'à réduire significativement (ou jusqu'à composantes==1)
    Retourne:
    - mapping comp_id -> node representative (via DSU find)
    - selected_edges (list)
    - new_n (number of components)
    """
    current_edges = edges
    dsu_global = DSU(n)
    selected_all = []
    prev_count = n
    # On effectue un nombre limité de passes (log n) mais s'arrête si plus de progrès
    for _ in range(max(1, (n).bit_length())):
        dsu, selected, comp_count = boruvka_once(n, current_edges)
        # Merge dsu into dsu_global
        for i in range(n):
            ri = dsu.find(i)
            if ri != i:
                dsu_global.union(i, ri)
        selected_all.extend(selected)
        if comp_count == prev_count:
            break
        prev_count = comp_count
        if comp_count <= 1:
            break
        # no need to rebuild current_edges here; we just iterate a few times
    # compute mapping
    repr_map = {}
    comp_index = {}
    idx = 0
    for i in range(n):
        r = dsu_global.find(i)
        if r not in comp_index:
            comp_index[r] = idx
            idx += 1
        repr_map[i] = comp_index[r]
    return repr_map, selected_all, idx

# --- KKT main ---
def kkt_mst(n: int, edges: List[Tuple[int,int,int]], rng=None):
    """
    Retourne (mst_edges, total_weight)
    n: nombre de sommets (labellés 0..n-1)
    edges: list of (u,v,w)
    rng: random.Random instance (optionnel)
    """
    if rng is None:
        rng = random.Random()
    # CAS de base : si petit graphe, on utilise Kruskal
    if n <= 50 or len(edges) <= 200:
        return kruskal_mst(n, edges)

    # 1) Appliquer quelques passes de Boruvka pour réduire
    repr_map, boruvka_edges, new_n = boruvka_reduce(n, edges)
    # boruvka_edges sont des arêtes sélectionnées dans l'arbre partiel
    # Si boruvka a produit un arbre couvrant complet (new_n == 1) --> on a déjà MST partiel
    if new_n == 1 and len(boruvka_edges) == n-1:
        total = sum(w for (_,_,w) in boruvka_edges)
        return boruvka_edges, total

    # 2) Contracter les composantes trouvées par boruvka
    # construire edges_contracted en remappant les sommets via repr_map et en supprimant les self-loops
    contracted_edges = []
    for u,v,w in edges:
        cu = repr_map[u]
        cv = repr_map[v]
        if cu != cv:
            contracted_edges.append((cu, cv, w))
    # now graph has new_n vertices with contracted_edges

    # 3) Echantillonnage : prendre chaque arête avec p=1/2
    sampled = []
    for e in contracted_edges:
        if rng.random() < 0.5:
            sampled.append(e)

    # 4) calcul récursif de Ms = MST(sampled)
    Ms_edges, _ = kkt_mst(new_n, sampled, rng)

    # 5) Si Ms ne couvre pas tous les sommets (graph disconnected), Ms_edges peut être une forêt.
    # Construire une structure pour répondre max_on_path queries dans Ms
    # Build adjacency for Ms
    tree_adj = [[] for _ in range(new_n)]
    for u,v,w in Ms_edges:
        tree_adj[u].append((v,w))
        tree_adj[v].append((u,w))

    # For components not connected in Ms, we'll run preprocess per connected component.
    # Build parent/max tables for each component root.
    parent_tables = {}
    max_tables = {}
    depths = {}
    visited = [False]*new_n
    for node in range(new_n):
        if not visited[node]:
            # BFS to collect component nodes
            q = deque([node])
            comp_nodes = []
            visited[node] = True
            while q:
                x = q.popleft()
                comp_nodes.append(x)
                for y,_ in tree_adj[x]:
                    if not visited[y]:
                        visited[y] = True
                        q.append(y)
            # preprocess for this component
            # create a small adjacency for this component and run preprocess
            # but preprocess_lca_max expects full size n; we reuse full structure but ok
            parent, max_up, depth = preprocess_lca_max(new_n, tree_adj, root=node)
            # store
            parent_tables[node] = parent
            max_tables[node] = max_up
            depths[node] = depth

    # 6) Filtrer les F-heavy arêtes : pour chaque arête (u,v,w) in contracted_edges
    #    si u and v are in same Ms-component: compute max_on_path and if w > max -> F-heavy
    #    else cannot be F-heavy (no path), so keep it
    def get_max_on_path_in_Ms(u, v):
        # find which component root covers u (scan parent_tables)
        # choose any root for which depth[u] != -1
        for root, depth in depths.items():
            if depth[u] != -1 and depth[v] != -1:
                parent = parent_tables[root]
                max_up = max_tables[root]
                return max_on_path(u, v, parent, max_up, depth)
        # if not in same Ms component, indicate None
        return None

    filtered = []
    for u,v,w in contracted_edges:
        # if Ms has a path between u and v, compute max
        # But our preprocess set depth -1 for nodes not in that component, so check
        same_comp = False
        maxval = None
        for root, depth in depths.items():
            if depth[u] != -1 and depth[v] != -1:
                same_comp = True
                parent = parent_tables[root]
                max_up = max_tables[root]
                maxval = max_on_path(u, v, parent, max_up, depth)
                break
        if same_comp:
            if w > maxval:
                # F-heavy -> drop
                continue
            else:
                filtered.append((u,v,w))
        else:
            filtered.append((u,v,w))

    # 7) Recurse on contracted & filtered graph
    # Note: we need to map contracted nodes back to original boruvka components.
    # The final MST will be union of boruvka_edges (original vertices) + the MST found on the contracted graph (edges need to be remapped)
    inner_mst_edges, inner_weight = kkt_mst(new_n, filtered, rng)

    # Combine: boruvka_edges are edges on original indices; inner_mst_edges are on contracted indices.
    # We need to convert inner_mst_edges (cu,cv,w) to original vertex representatives:
    # For each contracted index, choose one representative original vertex (reverse repr_map)
    rev_repr = {}
    for orig, comp in repr_map.items():
        if comp not in rev_repr:
            rev_repr[comp] = orig

    remapped_inner = []
    for cu, cv, w in inner_mst_edges:
        u_orig = rev_repr.get(cu, cu)
        v_orig = rev_repr.get(cv, cv)
        remapped_inner.append((u_orig, v_orig, w))

    # MST total is boruvka_edges + remapped_inner
    mst_edges = list(boruvka_edges) + remapped_inner
    total_weight = sum(w for (_,_,w) in mst_edges)
    return mst_edges, total_weight

