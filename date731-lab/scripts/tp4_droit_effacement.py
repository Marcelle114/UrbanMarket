
"""TP 4 — Droit à l'effacement RGPD."""

import sys
import os
import hmac
import hashlib
from datetime import datetime, timezone

from lake import (
    lire_csv,
    lire_parquet,
    deposer,
    ecrire_parquet,
    ecrire_json,
)

if len(sys.argv) != 2:
    raise SystemExit("Usage : python scripts/tp4_droit_effacement.py CLI00042")

ID = sys.argv[1]
SECRET = os.getenv("PSEUDO_SECRET", "")

if len(SECRET) < 20:
    raise SystemExit("PSEUDO_SECRET absent ou trop court dans .env")


def pseudo(valeur):
    if valeur is None or str(valeur).strip() == "":
        return None
    return hmac.new(
        SECRET.encode("utf-8"),
        str(valeur).encode("utf-8"),
        hashlib.sha256
    ).hexdigest()[:16]


# Fichiers sources
bronze_clients_key = (
    "crm/clients/ingestion_date=2026-11-26/"
    "clients_20261126T221901.csv"
)
bronze_ventes_key = (
    "caisse/ventes/ingestion_date=2026-11-26/"
    "ventes_20261126T221901.csv"
)

# Lecture des données
bc = lire_csv("bronze", bronze_clients_key, dtype={"id_client": str})
bv = lire_csv("bronze", bronze_ventes_key, dtype={"id_client": str})

sc = lire_parquet("silver", "crm/clients/clients.parquet")
sv = lire_parquet("silver", "commerce/ventes/ventes.parquet")

pc = lire_parquet(
    "silver", "analytique/clients_pseudo/clients_pseudo.parquet"
)
pv = lire_parquet(
    "silver", "analytique/ventes_pseudo/ventes_pseudo.parquet"
)

# Identification des enregistrements
pseudo_client = pseudo(ID)

masques = {
    "bronze_clients": bc["id_client"].astype(str) == ID,
    "bronze_ventes": bv["id_client"].astype(str) == ID,
    "silver_clients": sc["id_client"].astype(str) == ID,
    "silver_ventes": sv["id_client"].astype(str) == ID,
    "pseudo_clients": pc["client_pseudo"] == pseudo_client,
    "pseudo_ventes": pv["client_pseudo"] == pseudo_client,
}

# Vérification avant toute modification
if masques["bronze_clients"].sum() != 1:
    raise SystemExit("Arrêt : fiche client Bronze introuvable ou non unique.")

if masques["silver_clients"].sum() != 1:
    raise SystemExit("Arrêt : fiche client Silver introuvable ou non unique.")

if masques["silver_ventes"].sum() != 40:
    raise SystemExit("Arrêt : nombre de ventes Silver différent de 40.")

if masques["pseudo_clients"].sum() != 1:
    raise SystemExit("Arrêt : fiche client pseudonymisée introuvable.")

if masques["pseudo_ventes"].sum() != 40:
    raise SystemExit("Arrêt : ventes pseudonymisées différentes de 40.")

# 1. Bronze : supprimer la fiche client
bc = bc.loc[~masques["bronze_clients"]].copy()

# Bronze : conserver les ventes, mais détacher l'identifiant client
bv.loc[masques["bronze_ventes"], "id_client"] = None

# 2. Silver : supprimer la fiche client
sc = sc.loc[~masques["silver_clients"]].copy()

# Silver : conserver les ventes sans identifiant client
sv.loc[masques["silver_ventes"], "id_client"] = None

# 3. Données pseudonymisées : supprimer la fiche et détacher les ventes
pc = pc.loc[~masques["pseudo_clients"]].copy()
pv.loc[masques["pseudo_ventes"], "client_pseudo"] = None

# 4. Écriture des données modifiées
deposer("bronze", bronze_clients_key, bc.to_csv(index=False).encode("utf-8"))
deposer("bronze", bronze_ventes_key, bv.to_csv(index=False).encode("utf-8"))

ecrire_parquet(sc, "silver", "crm/clients/clients.parquet")
ecrire_parquet(sv, "silver", "commerce/ventes/ventes.parquet")

ecrire_parquet(
    pc, "silver", "analytique/clients_pseudo/clients_pseudo.parquet"
)
ecrire_parquet(
    pv, "silver", "analytique/ventes_pseudo/ventes_pseudo.parquet"
)

# 5. Journal RGPD : ne pas enregistrer l'identifiant client en clair
journal = {
    "date_operation": datetime.now(timezone.utc).isoformat(),
    "reference_client": pseudo(ID),
    "operation": "droit_a_effacement",
    "statut": "termine",
    "resultats": {
        "fiche_client_bronze_supprimee": 1,
        "fiche_client_silver_supprimee": 1,
        "ventes_bronze_detachees": int(masques["bronze_ventes"].sum()),
        "ventes_silver_detachees": int(masques["silver_ventes"].sum()),
        "fiche_client_pseudonymisee_supprimee": 1,
        "ventes_pseudonymisees_detachees": int(
            masques["pseudo_ventes"].sum()
        ),
    },
    "justification": (
        "Conservation des ventes historiques sans identifiant client "
        "pour préserver les statistiques commerciales."
    ),
}

nom_journal = (
    "effacement_"
    + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    + ".json"
)

ecrire_json(journal, "silver", "_rgpd/" + nom_journal)

print(f"\nEffacement de {ID} terminé.")
print("Fiche client supprimée de Bronze et Silver.")
print("Ventes conservées avec identifiants client retirés.")
print("Données pseudonymisées mises à jour.")
print("Journal RGPD : silver/_rgpd/" + nom_journal)
