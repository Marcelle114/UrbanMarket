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

-- 2. TODO : mart.v_top_produits_mois
--    pour chaque mois : produit, catégorie, quantité nette, CA et rang du produit dans le mois
--    indice : RANK() OVER (PARTITION BY ... ORDER BY ...)

-- 3. TODO : mart.v_parts_canal
--    pour chaque mois : CA du web et des magasins, et part de chacun en %
