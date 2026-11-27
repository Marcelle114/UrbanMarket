"""TP 4 — À COMPLÉTER : pseudonymiser les données clients pour les analystes (RGPD).

Objectif : produire
  silver/analytique/clients_pseudo/clients_pseudo.parquet  (aucune donnée directement identifiante)
  silver/analytique/ventes_pseudo/ventes_pseudo.parquet    (id_client remplacé par un pseudonyme)
Le même client doit toujours avoir le même pseudonyme, mais on ne doit pas pouvoir
remonter au client sans un secret (variable PSEUDO_SECRET du fichier .env).

Indice : regardez le module Python hmac, avec l'algorithme hashlib.sha256.
Question à vous poser : pourquoi un simple hachage SANS secret ne suffit-il pas ?
"""
import os

from lake import decrire, lire_parquet

SECRET = os.environ.get("PSEUDO_SECRET", "")
if len(SECRET) < 20:
    raise SystemExit("Définissez PSEUDO_SECRET dans .env (au moins 20 caractères).")


def pseudo(valeur):
    """TODO : renvoyer un pseudonyme stable de 16 caractères (None si la valeur est vide)."""
    raise NotImplementedError("À compléter")


print("Cible :", decrire())
clients = lire_parquet("silver", "crm/clients/clients.parquet")
ventes = lire_parquet("silver", "commerce/ventes/ventes.parquet")

# TODO : construire clients_pseudo (quelles colonnes garder ? lesquelles transformer ?)
# TODO : construire ventes_pseudo (remplacer id_client par client_pseudo)
# TODO : écrire les deux fichiers en silver avec ecrire_parquet
