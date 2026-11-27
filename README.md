# UrbanMarket | Data Lake & Business Intelligence

**DATE731 — Architecture Data Lake et plateformes décisionnelles**  
**EPSI · Bloc 3 · Novembre 2026**

Projet réalisé par **Marcelle Batupe et Mylene Karat**  
Enseignant : **Ali Zahaf**

---

## Le projet

UrbanMarket est une enseigne de distribution qui s'appuie sur un réseau de magasins physiques et un canal de vente en ligne. Ses données proviennent de plusieurs systèmes : ventes en magasin, e-commerce, référentiels clients et produits, magasins, stocks et événements web.

L'objectif du projet est de concevoir une plateforme de données capable de centraliser ces informations, d'en améliorer la qualité, de les organiser pour les usages métier et de fournir des indicateurs utiles au pilotage commercial.

Le travail couvre la chaîne de valorisation de la donnée, de l'ingestion à la restitution décisionnelle, ainsi que la sécurité, la qualité, la gouvernance et la supervision.

## Architecture de données

Le prototype s'appuie sur une organisation en trois zones, inspirée de l'architecture médaillon :

```text
SOURCES MÉTIER
  Caisses · E-commerce · ERP · CRM · Stocks · Web
                     │
                     ▼
              ┌─────────────┐
              │   BRONZE    │  Données brutes historisées
              └──────┬──────┘
                     ▼
              ┌─────────────┐
              │   SILVER    │  Nettoyage · Typage · Contrôles
              │             │  Déduplication · Quarantaine
              └──────┬──────┘
                     ▼
              ┌─────────────┐
              │    GOLD     │  Modèle dimensionnel
              │             │  Jeux de données décisionnels
              └──────┬──────┘
                     ▼
              RESTITUTION / ANALYSE
```

| Zone | Rôle | Principes |
|---|---|---|
| **Bronze** | Accueillir les données sources | Conservation des données brutes et traçabilité des ingestions |
| **Silver** | Fiabiliser les données | Nettoyage, typage, déduplication, contrôles et gestion des rejets |
| **Gold** | Préparer les données métier | Modèle dimensionnel et jeux de données destinés à l'analyse |

L'architecture logique cible Azure est documentée dans le dossier de conception. Elle est distinguée des composants effectivement exécutés dans le prototype.

## Accès rapide aux livrables PDF

Les rapports PDF sont regroupés à la racine du dépôt dans **[`rendus-pdf/`](rendus-pdf/)** pour être accessibles directement depuis la page d'accueil.

| Travail pratique | Rapport |
|---|---|
| TP1 — Besoins métier et organisation du Data Lake | [Ouvrir le PDF](rendus-pdf/TP1.pdf) |
| TP2 — Formats, performances et partitionnement | [Ouvrir le PDF](rendus-pdf/TP2.pdf) |
| TP3 — Modélisation décisionnelle et restitution | [Ouvrir le PDF](rendus-pdf/TP3.pdf) |
| TP4 — Sécurité et RGPD | [Ouvrir le PDF](rendus-pdf/TP4.pdf) |
| TP5 — Gouvernance, qualité et supervision | [Ouvrir le PDF](rendus-pdf/TP5.pdf) |
| TP6 — Revue et défense d'architecture | [Ouvrir le PDF](rendus-pdf/TP6.pdf) |
| Matrice complémentaire | [Ouvrir le PDF](rendus-pdf/matrice.pdf) |

## Travaux pratiques

### TP1 — Des besoins métier au Data Lake

Mise en place du socle de données et des zones Bronze, Silver et Gold : identification des sources, organisation des données, ingestion des données brutes, règles de transformation Bronze vers Silver, gestion des anomalies et des données rejetées.

**Livrables :** matrice usages → exigences → composants, règles de passage, organisation du lake et scripts de transformation.

### TP2 — Formats, performances et partitionnement

Comparaison des formats et des stratégies de stockage au moyen des scripts de banc d'essai. Les expériences couvrent CSV, JSON, Parquet compressé, Delta, les stratégies de partitionnement et le phénomène des petits fichiers.

**Livrables :** scripts d'expérimentation, résultats mesurés et tableau de décision. Les valeurs chiffrées doivent être lues dans le rapport TP2 et ses annexes.

### TP3 — Modélisation décisionnelle et restitution

Construction d'un modèle dimensionnel destiné à faciliter l'analyse des ventes, avec une table de faits et des dimensions permettant d'étudier l'activité par date, magasin, produit et client.

La restitution commerciale présente notamment le chiffre d'affaires, l'évolution par rapport à N-1, le panier moyen, les performances régionales, les ventes par magasin et par canal ainsi que les produits les plus vendus.

### TP4 — Sécurité et conformité RGPD

Travaux consacrés à la protection des données et à la maîtrise des accès : analyse des autorisations, pseudonymisation HMAC-SHA256, préparation d'un export partenaire, scénario de droit à l'effacement et documentation des limites des tests réalisés.

### TP5 — Gouvernance, qualité et supervision

Mise en place du catalogue de données, de contrôles qualité et d'éléments de supervision.

Résultats du prototype documentés :
- 20 jeux de données référencés dans le catalogue ;
- zéro alerte de catalogue lors du dernier contrôle exécuté ;
- 12 règles de qualité exécutées, dont trois règles ajoutées ;
- démonstration isolée du blocage d'une publication lorsqu'une anomalie bloquante est détectée ;
- suivi des volumes, du nombre de fichiers et des petits fichiers ;
- consultation des métriques du compte de stockage Azure.

### TP6 — Revue d'architecture et feuille de route

Revue de l'architecture au regard des besoins métier, de la sécurité, de la qualité, de la disponibilité, des performances, des coûts, de l'évolutivité et de l'exploitabilité. Le dossier identifie les risques, les SPOF, les limites et les actions d'amélioration.

## Tableau de bord — Pilotage commercial

Le tableau de bord permet de consulter les principaux indicateurs commerciaux d'UrbanMarket.

### Vue générale

![Tableau de bord UrbanMarket — Indicateurs principaux](date731-lab/docs/annexes/captures/tableau1.PNG)

*Chiffre d'affaires, évolution par rapport à N-1 et panier moyen.*

### Analyse temporelle et géographique

![Évolution du chiffre d'affaires et analyse régionale](date731-lab/docs/annexes/captures/tableau2.PNG)

*Comparaison du chiffre d'affaires mensuel avec N-1 et répartition par région.*

### Performance des magasins

![Chiffre d'affaires des magasins par mois](date731-lab/docs/annexes/captures/tableau3.PNG)

*Comparaison mensuelle du chiffre d'affaires des magasins.*

### Analyse par canal et par produit

![Répartition du chiffre d'affaires par canal et top produits](date731-lab/docs/annexes/captures/tableau4.PNG)

*Contribution des magasins et du web, et principaux produits vendus.*

## Supervision Azure

Les métriques du compte de stockage `stumarket01` ont été consultées dans Azure Monitor.

### Capacité utilisée

![Métrique Azure — Used capacity](date731-lab/docs/annexes/captures/M1.PNG)

La capture présente une capacité moyenne de **38,2 MiB** sur la période affichée.

### Transactions

![Métrique Azure — Transactions](date731-lab/docs/annexes/captures/M2.PNG)

La capture présente **302 transactions** sur la période affichée.

Ces métriques sont des observations ponctuelles de supervision et ne constituent pas, à elles seules, une mesure exhaustive des performances ou de la disponibilité de la plateforme.

## Organisation du dépôt

| Chemin | Contenu |
|---|---|
| [`rendus-pdf/`](rendus-pdf/) | Rapports TP1 à TP6 et matrice PDF |
| [`date731-lab/scripts/`](date731-lab/scripts/) | Scripts Python des traitements et expérimentations |
| [`date731-lab/docs/`](date731-lab/docs/) | Documentation, preuves TP4 et catalogue HTML |
| [`date731-lab/docs/annexes/captures/`](date731-lab/docs/annexes/captures/) | Captures du tableau de bord et métriques Azure |
| [`date731-lab/catalogue.yaml`](date731-lab/catalogue.yaml) | Référentiel de métadonnées et de gouvernance |
| [`date731-lab/requirements.txt`](date731-lab/requirements.txt) | Dépendances Python du projet |

## Exécution du prototype

Les scripts sont regroupés dans `date731-lab/scripts/`. Les commandes doivent être exécutées depuis le dossier `date731-lab`, dans un environnement Python disposant des dépendances du projet.

Exemples de traitements TP5 :

```bash
python scripts/tp5_catalogue.py
python scripts/tp5_controles_qualite.py
python scripts/tp5_supervision.py
```

Certains traitements nécessitent les données produites aux étapes précédentes et une configuration locale adaptée.

## Sécurité et limites

Les fichiers contenant des secrets, clés d'accès ou mots de passe réels ne doivent jamais être publiés sur GitHub. Le fichier `.env.exemple` est un modèle de configuration, tandis que le fichier `.env` réel doit rester local et ignoré par Git. Le fichier Docker Compose contient des identifiants de démonstration destinés à l'environnement local : ils ne doivent pas être réutilisés pour un service exposé ou un environnement partagé. Les valeurs de démonstration doivent être remplacées par des variables d'environnement avant toute utilisation hors du cadre local.

Le projet est un prototype pédagogique et une proposition d'architecture cible, pas une plateforme de production entièrement déployée. La revue TP6 signale notamment les preuves restant à compléter sur les expériences TP2, les autorisations par identité, ainsi que la formalisation et le test de la reprise après incident.

---

**UrbanMarket — DATE731**  
*De la donnée brute à l'aide à la décision.*
