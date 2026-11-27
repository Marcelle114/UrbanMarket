# UrbanMarket

**DATE731 — Architecture Data Lake et plateformes décisionnelles**  

Projet réalisé par **Marcelle Batupe et Mylene Karat**  
Enseignant : **Ali Zahaf**

---

## 1. Présentation du projet

UrbanMarket est une enseigne de distribution qui s'appuie sur un réseau de magasins physiques et un canal de vente en ligne. Ses données proviennent de plusieurs systèmes.

L'objectif de ce projet est de concevoir une plateforme de données capable de centraliser ces informations, d'en améliorer la qualité, de les organiser pour les usages métier et de fournir des indicateurs utiles au pilotage commercial.

Le travail couvre l'ensemble de la chaîne de valorisation de la donnée : de l'ingestion des sources jusqu'à la restitution décisionnelle, en passant par la sécurité, la qualité, la gouvernance et la supervision.

## 2. Vue d'ensemble de l'architecture

Le prototype repose sur une organisation en trois zones, inspirée de l'architecture médaillon :

```text
 SOURCES MÉTIER
 ┌──────────┬───────────┬──────────┬──────────┐
 │  Caisses │ E-commerce│   ERP    │   CRM    │
 └────┬─────┴─────┬─────┴────┬─────┴────┬─────┘
      └───────────┴──────────┴──────────┘
                       │
                       ▼
              ┌─────────────────┐
              │      BRONZE     │
              │ Données brutes  │
              │ historisées     │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │      SILVER     │
              │ Nettoyage       │
              │ Déduplication   │
              │ Contrôles       │
              │ Quarantaine     │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │       GOLD      │
              │ Modèle en étoile│
              │ Jeux décisionnels│
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │   RESTITUTION   │
              │ Tableau de bord │
              │ Indicateurs KPI │
              └─────────────────┘
```

| Zone | Fonction | Principes appliqués |
|---|---|---|
| **Bronze** | Accueillir les données sources | Conservation des données brutes et traçabilité des ingestions |
| **Silver** | Fiabiliser les données | Nettoyage, typage, déduplication, contrôles et gestion des rejets |
| **Gold** | Préparer les données métier | Modèle dimensionnel et jeux de données destinés à l'analyse |

L'architecture logique cible Azure est documentée dans le dossier de conception. Elle doit être distinguée de l'environnement effectivement utilisé pour exécuter le prototype.

## 3. Travaux réalisés — TP1 à TP6

### TP1 — Des besoins métier à l'organisation du Data Lake

Mise en place du socle de données et des zones Bronze, Silver et Gold.

Travaux principaux :
- Identification des sources métier et des usages.
- Organisation des données par zone et domaine.
- Ingestion et conservation des données brutes.
- Définition et application de règles de transformation Bronze vers Silver.
- Gestion des anomalies et des données rejetées.

**Livrables :** matrice usages → exigences → composants, règles de passage, organisation du lake et scripts de transformation.

### TP2 — Formats, performances et partitionnement

Étude des formats de stockage et des stratégies d'organisation des données.

Les comparaisons doivent permettre d'évaluer les compromis entre taille de stockage, temps de lecture, temps d'écriture, nombre de fichiers et coût opérationnel.

**Livrables :** résultats des expériences, tableau comparatif et justification des choix de formats et de partitionnement.

### TP3 — Modélisation décisionnelle et restitution

Construction d'un modèle dimensionnel destiné à faciliter l'analyse des ventes.

Le modèle repose sur une table de faits et des dimensions permettant d'étudier l'activité selon plusieurs axes : date, magasin, produit et client.

La restitution commerciale permet notamment de suivre :
- le chiffre d'affaires ;
- l'évolution du chiffre d'affaires par rapport à N-1 ;
- le panier moyen ;
- les performances par région ;
- les ventes par magasin et par canal ;
- les produits les plus vendus.

### TP4 — Sécurité et conformité RGPD

Travaux consacrés à la protection des données et à la maîtrise des accès.

Principaux sujets traités :
- Analyse des autorisations et des accès au stockage.
- Pseudonymisation par HMAC-SHA256.
- Préparation de données destinées à un usage partenaire.
- Mise en œuvre d'un scénario de droit à l'effacement.
- Identification des limites des tests d'accès et des contrôles restant à démontrer.

Les preuves disponibles et les limites des tests sont présentées dans le dossier TP4.

### TP5 — Gouvernance, qualité et supervision

Mise en place d'éléments de gouvernance et de suivi opérationnel.

Résultats du prototype :
- 20 jeux de données référencés dans le catalogue ;
- aucune alerte de catalogue lors du dernier contrôle ;
- 12 règles de qualité exécutées, dont trois règles ajoutées ;
- un test isolé démontrant le blocage d'une publication en présence d'une anomalie bloquante ;
- suivi du nombre de fichiers, des volumes et des petits fichiers ;
- consultation des métriques du compte de stockage Azure.

### TP6 — Revue d'architecture et feuille de route

Synthèse des travaux précédents et analyse de l'architecture selon plusieurs critères : besoins métier, sécurité, qualité, disponibilité, performance, coûts, évolutivité et exploitabilité.

Le dossier final présente également :
- les risques et points uniques de défaillance (SPOF) ;
- les limites de l'architecture actuelle ;
- les mesures correctives prioritaires ;
- une feuille de route d'amélioration ;
- la préparation de la soutenance.

## 5. Tableau de bord — Pilotage commercial

Le tableau de bord permet de consulter les principaux indicateurs commerciaux d'UrbanMarket.

### Vue générale

![Tableau de bord UrbanMarket — Indicateurs principaux](date731-lab/docs/annexes/captures/tableau1.PNG)

*Vue synthétique : chiffre d'affaires, évolution par rapport à N-1 et panier moyen.*

### Analyse temporelle et géographique

![Évolution du chiffre d'affaires et analyse régionale](date731-lab/docs/annexes/captures/tableau2.PNG)

*Comparaison du chiffre d'affaires mensuel avec N-1 et répartition du chiffre d'affaires par région.*

### Performance des magasins

![Chiffre d'affaires des magasins par mois](date731-lab/docs/annexes/captures/tableau3.PNG)

*Comparaison mensuelle du chiffre d'affaires des différents magasins.*

### Analyse par canal et par produit

![Répartition du chiffre d'affaires par canal et top produits](date731-lab/docs/annexes/captures/tableau4.PNG)

*Contribution des magasins et du web au chiffre d'affaires, ainsi que les produits les plus vendus.*

## 6. Supervision Azure

Les métriques du compte de stockage `stumarket01` ont été consultées depuis Azure Monitor.

### Capacité utilisée

![Métrique Azure — Used capacity](date731-lab/docs/annexes/captures/M1.PNG)

La capture présente la capacité moyenne utilisée sur la période affichée. La valeur indiquée dans la légende est de **38,2 MiB**.

### Transactions

![Métrique Azure — Transactions](date731-lab/docs/annexes/captures/M2.PNG)

La capture présente le nombre total de transactions sur la période affichée : **302 transactions**.

Ces métriques constituent des observations ponctuelles de supervision. Elles ne doivent pas être interprétées comme une mesure exhaustive des performances de toute la plateforme.

## 7. Gouvernance et qualité des données

Le catalogue `catalogue.yaml` centralise les informations de gouvernance des jeux de données.

Les contrôles couvrent notamment :
- la cohérence des références entre les ventes et les dimensions ;
- la présence des dates nécessaires ;
- le suivi de la fraîcheur ;
- le suivi des données incomplètes ;
- la traçabilité des résultats des contrôles.

Le test de blocage illustre le principe suivant : une anomalie définie comme bloquante doit empêcher la publication du jeu de données concerné.

## 8. Sécurité et gestion des informations sensibles

Les fichiers contenant des secrets, clés d'accès ou mots de passe ne doivent jamais être publiés dans le dépôt.

Les variables sensibles sont conservées hors du code source, dans l'environnement local. Un éventuel fichier `.env.example` ne contient que des noms de variables et des valeurs fictives.

Les éléments de sécurité documentent également les écarts entre les tests réalisés et les mécanismes qui restent à déployer ou à démontrer, notamment les autorisations par identité et la reprise après incident.

## 9. Limites et améliorations identifiées

Le projet constitue un prototype pédagogique et une proposition d'architecture cible. Il ne doit pas être présenté comme une plateforme de production entièrement déployée.

Les principaux axes d'amélioration identifiés sont :
- compléter et joindre les preuves des expériences TP2 ;
- finaliser la documentation de la matrice métier TP1 ;
- renforcer la séparation des accès avec des identités et autorisations adaptées ;
- formaliser et tester les procédures de sauvegarde et de reprise ;
- consolider les indicateurs de fraîcheur et les engagements de service ;
- poursuivre l'optimisation des fichiers et des coûts ;
- valider les propriétaires de données et les règles de gouvernance.

