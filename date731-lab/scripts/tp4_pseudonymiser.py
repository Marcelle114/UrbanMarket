
"""TP 4 — Pseudonymisation des données clients (RGPD)."""

import os
import hmac
import hashlib

from lake import decrire, lire_parquet, ecrire_parquet

SECRET = os.environ.get("PSEUDO_SECRET", "")

if len(SECRET) < 20:
    raise SystemExit("Définissez PSEUDO_SECRET dans .env (au moins 20 caractères).")


def pseudo(valeur):
    """Renvoie un pseudonyme stable de 16 caractères."""
    if valeur is None or str(valeur).strip() == "":
        return None

    resultat = hmac.new(
        SECRET.encode("utf-8"),
        str(valeur).encode("utf-8"),
        hashlib.sha256
    ).hexdigest()

    return resultat[:16]


print("Cible :", decrire())

clients = lire_parquet("silver", "crm/clients/clients.parquet")
ventes = lire_parquet("silver", "commerce/ventes/ventes.parquet")

# Dictionnaire de correspondance entre identifiant et pseudonyme
correspondance = {
    identifiant: pseudo(identifiant)
    for identifiant in clients["id_client"].dropna().unique()
}

# Clients pseudonymisés : suppression des données directement identifiantes
clients_pseudo = clients.drop(
    columns=["prenom", "nom", "email", "id_client"]
).copy()

clients_pseudo.insert(
    0,
    "client_pseudo",
    clients["id_client"].map(pseudo)
)

# Ventes pseudonymisées : remplacement de id_client
ventes_pseudo = ventes.drop(columns=["id_client"]).copy()

ventes_pseudo.insert(
    ventes.columns.get_loc("id_client"),
    "client_pseudo",
    ventes["id_client"].map(correspondance)
)

# Écriture dans Silver
ecrire_parquet(
    clients_pseudo,
    "silver",
    "analytique/clients_pseudo/clients_pseudo.parquet"
)

ecrire_parquet(
    ventes_pseudo,
    "silver",
    "analytique/ventes_pseudo/ventes_pseudo.parquet"
)

print("\nPseudonymisation terminée.")
print("Clients pseudonymisés :", len(clients_pseudo))
print("Ventes pseudonymisées :", len(ventes_pseudo))
print("Colonnes clients :", clients_pseudo.columns.tolist())
print("Colonnes ventes :", ventes_pseudo.columns.tolist())
