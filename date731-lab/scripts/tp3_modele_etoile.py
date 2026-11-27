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
dim_magasin = magasins.copy()

# Tous les magasins physiques appartiennent au canal MAGASIN
dim_magasin["canal"] = "MAGASIN"

# Ajouter le site e-commerce comme membre de la dimension
magasin_web = pd.DataFrame([{
    "id_magasin": "WEB",
    "nom": "UrbanMarket Web",
    "ville": "Web",
    "region": "E-commerce",
    "surface_m2": 0,
    "canal": "WEB",
}])

dim_magasin = pd.concat(
    [dim_magasin, magasin_web],
    ignore_index=True
)

# ---- dim_produit -------------------------------------------------------------
# TODO : renommer prix_unitaire en prix_catalogue
dim_produit = produits.rename(
    columns={"prix_unitaire": "prix_catalogue"}
)[["id_produit", "nom", "categorie", "prix_catalogue"]].copy()

# ---- dim_client --------------------------------------------------------------
# TODO : quelles colonnes garder ? (pensez RGPD : minimisation)
# TODO : calculer une tranche d'âge à partir de date_naissance
# TODO : que faire des ventes sans client ?
# Date de référence : dernière date de vente du jeu de données
date_reference = pd.to_datetime(ventes["date_vente"]).max().normalize()

# Calcul de l'âge à cette date
naissance = pd.to_datetime(clients["date_naissance"], errors="coerce")

age = date_reference.year - naissance.dt.year

anniversaire_non_atteint = (
    (naissance.dt.month > date_reference.month)
    | (
        (naissance.dt.month == date_reference.month)
        & (naissance.dt.day > date_reference.day)
    )
)

age = age - anniversaire_non_atteint.astype("Int64")

# Tranches d'âge
tranches = pd.cut(
    age,
    bins=[0, 18, 25, 35, 45, 55, 65, 121],
    labels=[
        "Moins de 18 ans",
        "18-24 ans",
        "25-34 ans",
        "35-44 ans",
        "45-54 ans",
        "55-64 ans",
        "65 ans et plus",
    ],
    right=False
)

# Ne conserver que les données nécessaires à l'analyse
dim_client = pd.DataFrame({
    "id_client": clients["id_client"].astype("string"),
    "ville": clients["ville"],
    "tranche_age": tranches.astype("string").fillna("INCONNUE"),
    "consentement_marketing": clients["consentement_marketing"].astype("boolean"),
})

# Ajouter le membre représentant les ventes sans client identifié
client_anonyme = pd.DataFrame([{
    "id_client": "ANONYME",
    "ville": "Inconnue",
    "tranche_age": "INCONNUE",
    "consentement_marketing": False,
}])

dim_client = pd.concat(
    [dim_client, client_anonyme],
    ignore_index=True
)

# ---- fait_ventes -------------------------------------------------------------
# TODO : construire la table de faits selon le contrat ci-dessus
#        (cle_date = date_vente au format AAAAMMJJ, en entier)
# Construire la clé date au format AAAAMMJJ
dates_ventes = pd.to_datetime(ventes["date_vente"])

fait_ventes = pd.DataFrame({
    "id_vente": ventes["id_vente"],
    "cle_date": dates_ventes.dt.strftime("%Y%m%d").astype("int64"),
    "id_magasin": ventes["id_magasin"].astype("string"),
    "id_produit": ventes["id_produit"].astype("string"),
    "id_client": ventes["id_client"].fillna("ANONYME").astype("string"),
    "quantite": ventes["quantite"],
    "montant": ventes["montant"],
    "est_retour": ventes["est_retour"].astype(bool),
})

for nom, df in {"dim_date": dim_date, "dim_magasin": dim_magasin, "dim_produit": dim_produit,
                "dim_client": dim_client, "fait_ventes": fait_ventes}.items():
    if df is None:
        print(f"  {nom} : à compléter")
        continue
    taille = ecrire_parquet(df, "gold", f"decisionnel/etoile/{nom}.parquet")
    print(f"  gold/decisionnel/etoile/{nom}.parquet : {len(df):>7} lignes, {taille/1024:,.0f} Ko")
