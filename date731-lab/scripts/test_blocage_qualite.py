import pandas as pd

# Simulation d'une table de ventes contenant un doublon
ventes = pd.DataFrame({
    "id_vente": ["V001", "V002", "V002", "V003"]
})

echecs = len(ventes) - ventes["id_vente"].nunique()

print("Nombre de ventes :", len(ventes))
print("Nombre de doublons :", echecs)

if echecs > 0:
    print("ÉCHEC : règle bloquante d'unicité déclenchée.")
    print("Publication en GOLD interdite.")
    raise SystemExit(1)

print("OK : publication autorisée.")
