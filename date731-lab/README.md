# UrbanMarket — tableau de bord web

Copie `app.py` et `requirements.txt` à la racine du dépôt Codespaces.

1. Active l'environnement : `source .venv/bin/activate`
2. Installe : `pip install -r requirements.txt`
3. Récupère le mot de passe PostgreSQL dans `docker/docker-compose.yml` (ne le partage pas et ne le committe pas).
4. Configure la connexion dans le terminal :

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=urbanmarket
export DB_USER=urban
export DB_PASSWORD='MOT_DE_PASSE_DU_COMPOSE'
```

5. Lance :

```bash
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

Dans Codespaces, ouvre l'onglet **Ports**, rends le port 8501 accessible selon les règles de ton environnement, puis ouvre l'URL proposée.

L'application lit les data marts PostgreSQL et propose les filtres année/canal, les trois KPI, CA vs N-1, CA par région, matrice magasins × mois, répartition par canal et top produits.
