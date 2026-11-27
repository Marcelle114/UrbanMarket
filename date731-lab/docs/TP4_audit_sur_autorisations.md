cat > docs/TP4_audit_sur_autorisations.md <<'EOF'
# TP4 — Audit des surautorisations

## 1. Objectif

Identifier les accès trop larges sur le Data Lake UrbanMarket et proposer des corrections selon le principe du moindre privilège.

## 2. Constats et preuves

| N° | Constat | Preuve observée | Risque |
|---|---|---|---|
| 1 | L'authentification par Account Key permet de lister, lire et écrire dans Bronze, Silver et Gold. | `tp4_tester_acces.py` : OK pour les trois opérations sur les trois zones. | Accès global aux données et absence de séparation effective des droits par utilisateur. |
| 2 | Avec cette même authentification, le test peut lire le dossier partenaire et le dossier décisionnel. | `tp4_tester_acl.py` : les deux dossiers sont accessibles. | Le test avec Account Key ne permet pas de vérifier les restrictions ACL propres à une identité Entra ID. |
| 3 | L'isolation entre les données analytiques et les données CRM n'a pas pu être vérifiée avec une identité analyste dédiée. | Aucun test réalisé avec une identité Entra ID analyste. | Risque à vérifier : un analyste pourrait accéder à des données CRM si ses droits sont trop larges. |

## 3. Mesures correctives recommandées

| N° | Mesure | Résultat attendu | État |
|---|---|---|---|
| 1 | Remplacer l'Account Key par des identités Entra ID ou des identités managées. | Authentification nominative et contrôlable. | Non appliqué |
| 2 | Attribuer les rôles RBAC au périmètre minimal nécessaire. | Chaque service accède uniquement aux zones nécessaires à sa mission. | Non appliqué |
| 3 | Limiter l'accès du partenaire au dossier `gold/partage/fournisseur_alpha/` avec des ACL adaptées. | Lecture du seul dossier de partage autorisé. | Non appliqué |
| 4 | Limiter les analystes à `silver/analytique/`, sans accès à `silver/crm/`. | Séparation des données analytiques et des données CRM. | Non appliqué |
| 5 | Utiliser une identité managée pour les traitements automatisés. | Suppression des secrets d'authentification dans les pipelines. | Non appliqué |

## 4. Limites de l'audit

Les tests ont été exécutés avec l'authentification par Account Key sur le compte Azure `stumarket01`.

Cette authentification donne un accès étendu aux données et ne permet pas de démontrer le fonctionnement des restrictions RBAC et ACL associées à des identités Entra ID distinctes.

La configuration Entra ID, les attributions RBAC et les ACL ciblées n'ont donc pas été déployées ni validées dans Azure dans le cadre de ces tests.

## 5. Conclusion

L'audit met en évidence une surautorisation liée à l'utilisation de l'Account Key : les zones Bronze, Silver et Gold sont accessibles en lecture et en écriture avec cette authentification.

Les mesures correctives sont définies, mais leur déploiement reste à réaliser. Le principe du moindre privilège devra être vérifié au moyen de tests effectués avec des identités distinctes et des droits réellement appliqués.
EOF