# app.py
import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import time
import random

from utils import generate_random_graph, edges_to_adj
from prim import prim_mst_from_edges
from kkt import kkt_mst

st.set_page_config(layout="wide", page_title="Démonstrateur MST : Prim vs KKT")

st.title("Démonstrateur MST — Prim (déterministe) vs Karger–Klein–Tarjan (KKT)")

# Side panel controls
with st.sidebar:
    st.header("Paramètres du graphe")
    n = st.number_input("Nombre de sommets", min_value=2, max_value=1000, value=30, step=1)
    density = st.slider("Densité (probabilité d'arête)", 0.0, 1.0, 0.2)
    max_w = st.number_input("Poids maximum", min_value=1, max_value=10000, value=100)
    connected = st.checkbox("Forcer connexité", value=True)
    seed = st.number_input("Seed (0 = aléatoire)", min_value=0, value=0, step=1)
    if st.button("Générer graphe"):
        s = None if seed == 0 else seed
        N, edges = generate_random_graph(n, density=density, max_weight=max_w, connected=connected, seed=s)
        st.session_state["graph_n"] = N
        st.session_state["graph_edges"] = edges
        st.success(f"Généré : {len(edges)} arêtes")

# reload if present
if "graph_edges" in st.session_state:
    N = st.session_state["graph_n"]
    edges = st.session_state["graph_edges"]
else:
    st.info("Génère d'abord un graphe dans la barre latérale.")
    N = None
    edges = None

col1, col2 = st.columns(2)
if edges:
    with col1:
        st.subheader("Graph (pondéré)")
        G = nx.Graph()
        G.add_nodes_from(range(N))
        for u,v,w in edges:
            G.add_edge(u, v, weight=w)
        pos = nx.spring_layout(G, seed=seed if seed!=0 else None)
        # draw graph with weights
        fig, ax = plt.subplots(figsize=(6,6))
        nx.draw_networkx_nodes(G, pos, node_size=120, ax=ax)
        nx.draw_networkx_edges(G, pos, ax=ax)
        labels = {e: G.edges[e]['weight'] for e in G.edges}
        # edge labels stable
        nx.draw_networkx_labels(G, pos, font_size=8, ax=ax)
        nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=7, ax=ax)
        ax.set_axis_off()
        st.pyplot(fig)

    with col2:
        st.subheader("Exécuter algorithmes")
        if st.button("Exécuter Prim"):
            t0 = time.time()
            mst1, w1 = prim_mst_from_edges(N, edges)
            dt1 = time.time() - t0
            st.write(f"Prim : poids total = **{w1}**, temps = **{dt1:.4f}s**")
            # afficher MST
            Gm = nx.Graph()
            Gm.add_nodes_from(range(N))
            for u,v,w in mst1:
                Gm.add_edge(u, v, weight=w)
            fig, ax = plt.subplots(figsize=(6,6))
            nx.draw_networkx_nodes(Gm, pos, node_size=120, ax=ax)
            nx.draw_networkx_edges(Gm, pos, ax=ax)
            labels = {e: Gm.edges[e]['weight'] for e in Gm.edges}
            nx.draw_networkx_labels(Gm, pos, font_size=8, ax=ax)
            nx.draw_networkx_edge_labels(Gm, pos, edge_labels=labels, font_size=7, ax=ax)
            ax.set_title("MST (Prim)")
            ax.set_axis_off()
            st.pyplot(fig)

        if st.button("Exécuter KKT (complet)"):
            # run KKT
            t0 = time.time()
            rng = random.Random(seed if seed != 0 else None)
            mst2, w2 = kkt_mst(N, edges, rng)
            dt2 = time.time() - t0
            st.write(f"KKT : poids total = **{w2}**, temps = **{dt2:.4f}s**")
            # afficher MST (remap edges)
            Gm = nx.Graph()
            Gm.add_nodes_from(range(N))
            for u,v,w in mst2:
                Gm.add_edge(u, v, weight=w)
            fig, ax = plt.subplots(figsize=(6,6))
            nx.draw_networkx_nodes(Gm, pos, node_size=120, ax=ax)
            nx.draw_networkx_edges(Gm, pos, ax=ax)
            labels = {e: Gm.edges[e]['weight'] for e in Gm.edges}
            nx.draw_networkx_labels(Gm, pos, font_size=8, ax=ax)
            nx.draw_networkx_edge_labels(Gm, pos, edge_labels=labels, font_size=7, ax=ax)
            ax.set_title("MST (KKT)")
            ax.set_axis_off()
            st.pyplot(fig)

        # comparaison rapide
        if st.button("Comparer Prim vs KKT (10 runs)"):
            reps = 10
            res = {"prim": [], "kkt": []}
            for i in range(reps):
                # regenerate same graph with different seed to average randomness? Keep same edges.
                t0 = time.time()
                _ , wprim = prim_mst_from_edges(N, edges)
                res["prim"].append((time.time()-t0, wprim))
                t0 = time.time()
                rng = random.Random(i)
                _ , wkkt = kkt_mst(N, edges, rng)
                res["kkt"].append((time.time()-t0, wkkt))
            # present
            st.write("Prim : temps médian (s), poids (exemple) :", sorted([x[0] for x in res["prim"]])[len(res["prim"])//2], res["prim"][0][1])
            st.write("KKT : temps médian (s), poids (exemple) :", sorted([x[0] for x in res["kkt"]])[len(res["kkt"])//2], res["kkt"][0][1])

