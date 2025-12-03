
# 📘 README – Démonstrateur MST (Prim vs Karger–Klein–Tarjan)

## 🌳 Arbre couvrant de poids minimal (MST) – Démonstrateur complet

Ce projet propose une démonstration interactive en Python permettant de :

- Calculer un **Minimum Spanning Tree (MST)** avec :
  - **Prim** (algo déterministe classique)
  - **Karger–Klein–Tarjan (KKT)**, un algorithme **randomisé en temps espéré linéaire**
- Visualiser le graphe et le MST obtenu
- Comparer les temps d'exécution et les poids
- Observer la différence entre un algo déterministe et un algo probabiliste avancé

L’interface est développée avec **Streamlit**, ce qui permet une visualisation simple, rapide et efficace.

---

## 📁 Structure du projet

```
mst_demo/
│
├── app.py
│
├── prim.py
│
├── kkt.py
│
├── utils.py
│
├── README.md
└── requirements.txt
```

---

## 🧰 1. Installation

### 🔹 1.1 Créer l’environnement virtuel

```
python3 -m venv venv
source venv/bin/activate
```

### 🔹 1.2 Installer les dépendances

```
pip install -r requirements.txt
```

---

## ▶️ 2. Utilisation

### Lancer l’interface Streamlit

```
streamlit run app.py
```

Elle s’ouvrira (se lance automatiquement dans le navigateur) et est dispo sur :

```
http://localhost:8501
```

---

## 🖥️ 3. Fonctionnement

- Génération d’un graphe pondéré (Aléatoire)
- Exécution de Prim
- Exécution de KKT (implémentation complète)
- Affichage graphique du MST
- Comparaison des performances

	Sur l’interface Streamlit il est possible de :

	✔ Choisir les paramètres du graphe 
		-> nombre de sommets
		-> densité
		-> valeurs des poids des arrêtes
		-> type de graphe (aléatoire ou importé depuis data)

	✔ Générer un graphe et l’afficher
	
	✔ Lancer :
		-> Prim
		-> KKT
		-> Pour chaque algo, il est possible de voir :
		✅ le MST affiché graphiquement
		✅ le coût total
		✅ le temps d'exécution
		✅ le nombre d’arêtes explorées

	✔ Comparer le traitement avec les deux différents algorithmes
		Une section compare :
			-> les temps
			-> les coûts (qui doivent être identiques, sauf collisions rares avec KKT si données pathologiques)
			-> les différences structurelles éventuelles

---

## 🔧 4. Personnalisation

✔ Modifier la génération des graphes
	Dans utils.py, on peux changer :
		- la densité par défaut
		- les poids min/max
		- la distribution des poids (uniforme / gaussienne)
		- la manière dont les arêtes sont générées

---

## 🧹 5. Nettoyage de l’env
Pour désactiver l’environnement virtuel :
	```
	deactivate
	```

Pour le supprimer :
	```
	rm -rf venv
	```

## 🎉 6. Conclusion

Ce projet permet :

* d’explorer deux philosophies d’algorithmes MST :
	→ déterministe classique (Prim)
	→ randomisé avancé (KKT)
* de visualiser les résultats
* de comparer les performances
* d’observer l’impact du random sur les graphes
