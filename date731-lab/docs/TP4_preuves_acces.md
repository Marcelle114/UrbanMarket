# TP4 — Preuves des tests d'accès

## 1. Objectif

Vérifier que les accès aux zones Bronze, Silver et Gold respectent le principe du moindre privilège.

Les tests portent sur les opérations de lecture, d'écriture et sur les restrictions d'accès entre les différents espaces de données.

## 2. Environnement de test

- Stockage : Azure ADLS Gen2
- Compte : stumarket01
- Authentification utilisée : clé du compte de stockage (`LAKE_AUTH=key`)
- Environnement : GitHub Codespaces
- Scripts : `tp4_tester_acces.py` et `tp4_tester_acl.py`

**Limitation :** l'authentification par clé ne permet pas de tester les permissions individuelles attribuées par Microsoft Entra ID, RBAC et ACL.

## 3. Test général des accès

Script exécuté :

`python scripts/tp4_tester_acces.py`

Résultat observé :

| Zone | Lister | Lecture | Écriture |
|---|---|---|---|
| Bronze | OK | OK | OK |
| Silver | OK | OK | OK |
| Gold | OK | OK | OK |

Interprétation : l'identité utilisant la clé du compte dispose d'un accès étendu aux trois zones. Cette situation démontre une surpermission au regard du principe du moindre privilège.

## 4. Test des accès du partenaire

Script exécuté :

`python scripts/tp4_tester_acl.py`

Résultat observé :

- `gold/partage/fournisseur_alpha/` : 1 fichier lisible.
- `gold/decisionnel/` : 5 fichiers lisibles.

Interprétation : le test confirme que l'accès par clé permet de lire les deux emplacements. La restriction individuelle du partenaire n'est donc pas démontrée. Les ACL effectives doivent être testées avec une identité Entra ID.

## 5. Résultats attendus après sécurisation

| Test | Résultat attendu |
|---|---|
| Analyste : lecture de Silver analytique pseudonymisé | Autorisé |
| Analyste : lecture de Silver CRM | Refusé |
| Partenaire : lecture de son dossier de partage | Autorisé |
| Partenaire : lecture de Gold décisionnel | Refusé |
| Pipeline : écriture dans Bronze | Autorisé |
| Pipeline : écriture dans Gold | Refusé |

Ces résultats constituent les critères de validation et non des résultats déjà obtenus.

## 6. Conclusion

Les tests réalisés ont permis d'identifier une surpermission liée à l'utilisation de la clé du compte de stockage.

La correction effective des permissions individuelles nécessite une configuration Entra ID, RBAC et ACL, qui n'a pas pu être déployée dans l'environnement Azure utilisé.

Les résultats des tests positifs et négatifs devront être complétés après cette configuration.