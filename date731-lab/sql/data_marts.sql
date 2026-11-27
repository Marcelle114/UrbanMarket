-- Data marts UrbanMarket : des vues prêtes à l'emploi pour la BI
CREATE SCHEMA IF NOT EXISTS mart;

-- 1. Pour Sophie : CA mensuel par magasin, comparé au même mois de l'année précédente (fourni)
CREATE OR REPLACE VIEW mart.v_ca_mensuel_magasin AS
WITH ca AS (
    SELECT d.annee, d.mois, d.nom_mois, m.id_magasin, m.nom AS magasin, m.region, m.canal,
           SUM(f.montant) AS ca, COUNT(*) AS nb_ventes
    FROM dwh.fait_ventes f
    JOIN dwh.dim_date d    ON d.cle_date = f.cle_date
    JOIN dwh.dim_magasin m ON m.id_magasin = f.id_magasin
    GROUP BY d.annee, d.mois, d.nom_mois, m.id_magasin, m.nom, m.region, m.canal
)
SELECT c.*, p.ca AS ca_annee_precedente,
       ROUND(((c.ca - p.ca) / NULLIF(p.ca, 0) * 100)::numeric, 1) AS evolution_pct
FROM ca c
LEFT JOIN ca p ON p.id_magasin = c.id_magasin AND p.mois = c.mois AND p.annee = c.annee - 1;


-- 2. Top produits par mois : quantité nette, CA et rang
CREATE OR REPLACE VIEW mart.v_top_produits_mois AS
SELECT
    d.annee,
    d.mois,
    d.nom_mois,
    p.id_produit,
    p.nom AS produit,
    p.categorie,
    SUM(
        CASE
            WHEN f.est_retour THEN -f.quantite
            ELSE f.quantite
        END
    ) AS quantite_nette,
    SUM(f.montant) AS ca,
    RANK() OVER (
        PARTITION BY d.annee, d.mois
        ORDER BY SUM(f.montant) DESC
    ) AS rang
FROM dwh.fait_ventes f
JOIN dwh.dim_date d
    ON d.cle_date = f.cle_date
JOIN dwh.dim_produit p
    ON p.id_produit = f.id_produit
GROUP BY
    d.annee, d.mois, d.nom_mois,
    p.id_produit, p.nom, p.categorie;


-- 3. Répartition du CA entre le Web et les magasins
CREATE OR REPLACE VIEW mart.v_parts_canal AS
WITH ca_mensuel AS (
    SELECT
        d.annee,
        d.mois,
        d.nom_mois,
        SUM(CASE WHEN m.canal = 'WEB' THEN f.montant ELSE 0 END) AS ca_web,
        SUM(CASE WHEN m.canal <> 'WEB' THEN f.montant ELSE 0 END) AS ca_magasins
    FROM dwh.fait_ventes f
    JOIN dwh.dim_date d
        ON d.cle_date = f.cle_date
    JOIN dwh.dim_magasin m
        ON m.id_magasin = f.id_magasin
    GROUP BY d.annee, d.mois, d.nom_mois
)
SELECT
    annee,
    mois,
    nom_mois,
    ca_web,
    ca_magasins,
    ca_web + ca_magasins AS ca_total,
    ROUND(
        (100.0 * ca_web / NULLIF(ca_web + ca_magasins, 0))::numeric,
        2
    ) AS part_web_pct,
    ROUND(
        (100.0 * ca_magasins / NULLIF(ca_web + ca_magasins, 0))::numeric,
        2
    ) AS part_magasins_pct
FROM ca_mensuel;
