"""TP 1 — À COMPLÉTER : passage bronze -> silver avec vos règles de qualité.

Avant d'écrire ce script :
  1. lancez  python scripts/tp1_profiler.py
  2. listez les anomalies et décidez pour chacune : corriger, mettre en quarantaine,
     ou garder et signaler. Écrivez ces décisions dans votre document de règles.

Contrat à respecter (les TP suivants en dépendent) :
  silver/commerce/ventes/ventes.parquet doit contenir au minimum les colonnes
  id_vente, date_vente, canal, id_magasin, id_client, id_produit, quantite,
  prix_unitaire, montant, est_retour (booléen), annee_mois (texte AAAA-MM).
"""
from datetime import datetime, timezone

import pandas as pd

from lake import decrire, dernier, ecrire_json, ecrire_parquet, lire_csv, lire_json_lignes

print("Cible :", decrire())
rapport = {"execution_utc": datetime.now(timezone.utc).isoformat(), "entites": {}}


def charger(prefixe, ext=".csv"):
    """Lit le fichier le plus récent d'une entité en bronze. (fourni)"""
    cle = dernier("bronze", prefixe, ext)
    df = lire_csv("bronze", cle) if ext == ".csv" else lire_json_lignes("bronze", cle)
    return df, cle


def publier(df, cle_silver, entite, source, lus, rejets=None, notes=None):
    """Écrit en silver, met les rejets en quarantaine et remplit le rapport. (fourni)"""
    taille = ecrire_parquet(df, "silver", cle_silver)
    if rejets is not None and len(rejets):
        ecrire_parquet(rejets, "silver", f"_quarantaine/{entite}/{entite}_rejets.parquet")
    rapport["entites"][entite] = {
        "source_bronze": source, "cible_silver": cle_silver, "lignes_lues": lus,
        "lignes_ecrites": len(df), "lignes_rejetees": 0 if rejets is None else len(rejets),
        "octets": taille, "notes": notes or [],
    }
    print(f"  {entite:<9} {lus:>7} lues -> {len(df):>7} écrites")


# ---- Référentiels (fourni) -------------------------------------------------
magasins, src = charger("referentiel/magasins/")
publier(magasins, "referentiel/magasins/magasins.parquet", "magasins", src, len(magasins))
produits, src = charger("erp/produits/")
publier(produits, "referentiel/produits/produits.parquet", "produits", src, len(produits))

# ---- Clients -----------------------------------------------------------------
clients, src = charger("crm/clients/")
lus = len(clients)
notes_clients = []

# Typage des dates
clients["date_naissance"] = pd.to_datetime(
    clients["date_naissance"], errors="coerce"
)
clients["date_inscription"] = pd.to_datetime(
    clients["date_inscription"], errors="coerce"
)

# Contrôle de l'unicité de id_client
doublons_clients = clients.duplicated(
    subset=["id_client"], keep=False
)

clients_rejets = clients.loc[doublons_clients].copy()
clients_rejets["motif_rejet"] = "id_client duplique"

clients = clients.loc[~doublons_clients].copy()

if len(clients_rejets):
    notes_clients.append(
        f"{len(clients_rejets)} lignes avec id_client dupliquees mises en quarantaine"
    )

# Les emails manquants sont conservés
emails_manquants = clients["email"].isna().sum()
notes_clients.append(
    f"{emails_manquants} clients sans email conserves avec NULL"
)

# Les emails dupliqués sont signalés, mais les clients sont conservés
emails_normalises = (
    clients["email"].dropna().str.strip().str.lower()
)
emails_dupliques = (
    emails_normalises[
        emails_normalises.duplicated(keep=False)
    ].unique().size
)

notes_clients.append(
    f"{emails_dupliques} adresses email partagees signalees, sans fusion des clients"
)

publier(
    clients,
    "crm/clients/clients.parquet",
    "clients",
    src,
    lus,
    clients_rejets,
    notes_clients
)

# ---- Ventes ------------------------------------------------------------------
ventes, src = charger("caisse/ventes/")
lus = len(ventes)
notes_ventes = []
rejets = pd.DataFrame()

# 1. Typer les colonnes
ventes["date_vente"] = pd.to_datetime(
    ventes["date_vente"], errors="coerce"
)
ventes["quantite"] = pd.to_numeric(
    ventes["quantite"], errors="coerce"
)
ventes["prix_unitaire"] = pd.to_numeric(
    ventes["prix_unitaire"], errors="coerce"
)
ventes["montant"] = pd.to_numeric(
    ventes["montant"], errors="coerce"
)

# 2. Identifier les doublons contradictoires
doublons = ventes[
    ventes.duplicated(subset=["id_vente"], keep=False)
]

ids_contradictoires = []

for identifiant, groupe in doublons.groupby("id_vente"):
    if len(groupe.drop_duplicates()) > 1:
        ids_contradictoires.append(identifiant)

# Les groupes contradictoires sont mis en quarantaine
rejets_contradictoires = ventes[
    ventes["id_vente"].isin(ids_contradictoires)
].copy()

if len(rejets_contradictoires):
    rejets_contradictoires["motif_rejet"] = (
        "id_vente duplique avec des donnees differentes"
    )

ventes = ventes[
    ~ventes["id_vente"].isin(ids_contradictoires)
].copy()

# Supprimer les copies strictement identiques
avant_deduplication = len(ventes)
ventes = ventes.drop_duplicates(
    subset=ventes.columns.tolist(),
    keep="first"
)
doublons_supprimes = avant_deduplication - len(ventes)

notes_ventes.append(
    f"{doublons_supprimes} copies exactes supprimees"
)

# 3. Identifier les retours potentiels
ventes["est_retour"] = ventes["quantite"] < 0

retours = int(ventes["est_retour"].sum())
notes_ventes.append(
    f"{retours} lignes avec quantite negative conservees comme retours potentiels"
)

# 4. Vérifier montant = quantité x prix unitaire
montant_calcule = ventes["quantite"] * ventes["prix_unitaire"]

montants_invalides = (
    montant_calcule.isna()
    | ventes["montant"].isna()
    | ((ventes["montant"] - montant_calcule).abs() > 0.02)
)

# 5. Vérifier les références produits et magasins
ids_produits_valides = set(produits["id_produit"].dropna())
ids_magasins_valides = set(magasins["id_magasin"].dropna())

produit_invalide = ~ventes["id_produit"].isin(ids_produits_valides)

magasin_invalide = (
    (ventes["canal"] == "MAGASIN")
    & ~ventes["id_magasin"].isin(ids_magasins_valides)
) | (
    (ventes["canal"] == "WEB")
    & (ventes["id_magasin"] != "WEB")
)

canal_invalide = ~ventes["canal"].isin(["MAGASIN", "WEB"])

date_invalide = ventes["date_vente"].isna()

# Regrouper les motifs de rejet
masque_rejet = (
    montants_invalides
    | produit_invalide
    | magasin_invalide
    | canal_invalide
    | date_invalide
)

rejets_ventes = ventes.loc[masque_rejet].copy()

if len(rejets_ventes):
    motifs = []

    for index in rejets_ventes.index:
        raisons = []

        if montants_invalides.loc[index]:
            raisons.append("montant incoherent ou manquant")
        if produit_invalide.loc[index]:
            raisons.append("produit inconnu")
        if magasin_invalide.loc[index]:
            raisons.append("magasin incoherent")
        if canal_invalide.loc[index]:
            raisons.append("canal inconnu")
        if date_invalide.loc[index]:
            raisons.append("date invalide")

        motifs.append("; ".join(raisons))

    rejets_ventes["motif_rejet"] = motifs

# Conserver uniquement les ventes valides
ventes = ventes.loc[~masque_rejet].copy()

# Ajouter AAAA-MM
ventes["annee_mois"] = ventes["date_vente"].dt.strftime("%Y-%m")

notes_ventes.append(
    f"{len(rejets_ventes)} lignes mises en quarantaine"
)

# Inclure également les doublons contradictoires dans la quarantaine
rejets = pd.concat(
    [rejets_contradictoires, rejets_ventes],
    ignore_index=True
)

publier(
    ventes,
    "commerce/ventes/ventes.parquet",
    "ventes",
    src,
    lus,
    rejets,
    notes_ventes
)

# ---- Stocks ------------------------------------------------------------------
# ---- Stocks ------------------------------------------------------------------
stocks, src = charger("erp/stocks/")
lus = len(stocks)
notes_stocks = []

# Typer la date du stock
stocks["date_stock"] = pd.to_datetime(
    stocks["date_stock"], errors="coerce"
)

# Vérifier les quantités de stock
stocks["quantite_stock"] = pd.to_numeric(
    stocks["quantite_stock"], errors="coerce"
)

# Un stock négatif est considéré comme invalide
stock_invalide = (
    stocks["quantite_stock"].isna()
    | (stocks["quantite_stock"] < 0)
    | stocks["date_stock"].isna()
)

rejets_stocks = stocks.loc[stock_invalide].copy()

if len(rejets_stocks):
    rejets_stocks["motif_rejet"] = "quantite_stock negative ou valeur/date invalide"

stocks = stocks.loc[~stock_invalide].copy()

notes_stocks.append(
    f"{len(rejets_stocks)} lignes mises en quarantaine"
)

publier(
    stocks,
    "supply/stocks/stocks.parquet",
    "stocks",
    src,
    lus,
    rejets_stocks,
    notes_stocks
)

# ---- Logs web (fourni) -----------------------------------------------------------
logs, src = charger("web/logs/", ".json")
logs["event_time"] = pd.to_datetime(logs["event_time"])
publier(logs, "web/evenements/evenements.parquet", "logs", src, len(logs))

# ---- Vérification du contrat -------------------------------------------------
attendues = {"est_retour", "annee_mois"}
manquantes = attendues - set(ventes.columns)
if manquantes:
    print(f"\nATTENTION : il manque {manquantes} dans les ventes silver. Le TP 3 en aura besoin.")

ecrire_json(rapport, "silver", "_rapports/bronze_vers_silver_dernier.json")
print("Rapport : silver/_rapports/bronze_vers_silver_dernier.json")
