"""TP 4 (défi) — À COMPLÉTER : appliquer le droit à l'effacement d'un client.

Usage : python scripts/tp4_droit_effacement.py CLI00042

À faire :
  1. supprimer la fiche du client dans silver/crm/clients/clients.parquet
  2. décider quoi faire de ses ventes en silver (les supprimer ? les détacher ?) et justifier
  3. traiter la zone bronze : c'est la seule exception à la règle « on ne modifie jamais »
  4. écrire un journal de l'opération dans silver/_rgpd/
Questions : que faire des anciennes versions Delta et des sauvegardes ?
"""
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage : python scripts/tp4_droit_effacement.py CLI00042")
ID = sys.argv[1]
print(f"Effacement de {ID} : à compléter")
