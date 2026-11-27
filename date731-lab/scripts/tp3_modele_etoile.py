"""TP 3 — À COMPLÉTER : construire le modèle en étoile en zone gold.

Avant de coder : dessinez le modèle sur papier et écrivez le GRAIN de la table de faits.

Contrat (le chargement de l'entrepôt et le TP 4 en dépendent) : 5 fichiers dans
gold/decisionnel/etoile/
  dim_date.parquet     clé cle_date (entier AAAAMMJJ) + date, annee, trimestre, mois,
                       nom_mois (AAAA-MM), semaine_iso, annee_iso, jour_semaine, est_weekend
  dim_magasin.parquet  clé id_magasin + nom, ville, region, surface_m2, canal
  dim_produit.parquet  clé id_produit + nom, categorie, prix_catalogue
  dim_client.parquet   clé id_client + ville, tranche_age, consentement_marketing
  fait_ventes.parquet  id_vente, cle_date, id_magasin, id_produit, id_client,
                       quantite, montant, est_retour
"""
import pandas as pd

from lake import decrire, ecrire_parquet, lire_parquet

print("Cible :", decrire())
ventes = lire_parquet("silver", "commerce/ventes/ventes.parquet")
produits = lire_parquet("silver", "referentiel/produits/produits.parquet")
magasins = lire_parquet("silver", "referentiel/magasins/magasins.parquet")
clients = lire_parquet("silver", "crm/clients/clients.parquet")

# ---- dim_date : une ligne par jour (fourni) ----------------------------------------
jours = pd.date_range(pd.to_datetime(ventes["date_vente"]).min().normalize(),
                      pd.to_datetime(ventes["date_vente"]).max().normalize())
iso = jours.isocalendar()
dim_date = pd.DataFrame({
    "cle_date": jours.strftime("%Y%m%d").astype(int), "date": jours.date, "annee": jours.year,
    "trimestre": jours.quarter, "mois": jours.month, "nom_mois": jours.strftime("%Y-%m"),
    "semaine_iso": iso["week"].values, "annee_iso": iso["year"].values,
    "jour_semaine": jours.dayofweek + 1, "est_weekend": jours.dayofweek >= 5,
})

# ---- dim_magasin -------------------------------------------------------------
# TODO : partir des magasins, ajouter une colonne canal = "MAGASIN"
# TODO : que faire des ventes du site web, qui n'ont pas de magasin ?
dim_magasin = None

# ---- dim_produit -------------------------------------------------------------
# TODO : renommer prix_unitaire en prix_catalogue
dim_produit = None

# ---- dim_client --------------------------------------------------------------
# TODO : quelles colonnes garder ? (pensez RGPD : minimisation)
# TODO : calculer une tranche d'âge à partir de date_naissance
# TODO : que faire des ventes sans client ?
dim_client = None

# ---- fait_ventes -------------------------------------------------------------
# TODO : construire la table de faits selon le contrat ci-dessus
#        (cle_date = date_vente au format AAAAMMJJ, en entier)
fait_ventes = None

for nom, df in {"dim_date": dim_date, "dim_magasin": dim_magasin, "dim_produit": dim_produit,
                "dim_client": dim_client, "fait_ventes": fait_ventes}.items():
    if df is None:
        print(f"  {nom} : à compléter")
        continue
    taille = ecrire_parquet(df, "gold", f"decisionnel/etoile/{nom}.parquet")
    print(f"  gold/decisionnel/etoile/{nom}.parquet : {len(df):>7} lignes, {taille/1024:,.0f} Ko")
