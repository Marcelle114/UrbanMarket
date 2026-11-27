import os
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

st.set_page_config(page_title="UrbanMarket | Pilotage des ventes", page_icon="📊", layout="wide")
st.title("📊 UrbanMarket")
st.caption("Tableau de bord décisionnel — Pilotage des ventes | Sophie")

url = os.getenv("DATABASE_URL")
if not url:
    keys = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    vals = [os.getenv(k, d) for k, d in zip(keys, ["localhost", "5432", "urbanmarket", "urban", ""])]
    if vals[4]:
        url = f"postgresql+psycopg2://{vals[3]}:{vals[4]}@{vals[0]}:{vals[1]}/{vals[2]}"
if not url:
    st.error("Connexion non configurée. Définis DB_PASSWORD selon docker/docker-compose.yml.")
    st.stop()

@st.cache_resource
def engine_for(u):
    return create_engine(u, pool_pre_ping=True)

engine = engine_for(url)

@st.cache_data(ttl=60)
def filters():
    with engine.connect() as c:
        y = pd.read_sql(text("SELECT DISTINCT annee FROM mart.v_ca_mensuel_magasin ORDER BY annee"), c)
        ch = pd.read_sql(text("SELECT DISTINCT canal FROM dwh.dim_magasin WHERE canal IS NOT NULL ORDER BY canal"), c)
    return y.annee.astype(int).tolist(), ch.canal.tolist()

try:
    years, channels = filters()
except SQLAlchemyError as e:
    st.error("Connexion PostgreSQL impossible ou vues indisponibles.")
    st.code(str(e))
    st.stop()

with st.sidebar:
    st.header("Filtres")
    sel_years = st.multiselect("Année", years, default=years[-1:] if years else [])
    sel_channels = st.multiselect("Canal", channels, default=channels)

if not sel_years or not sel_channels:
    st.info("Sélectionne au moins une année et un canal.")
    st.stop()

p={"years":sel_years,"channels":sel_channels}
q_month=text("""SELECT annee, mois, nom_mois, SUM(ca) ca,
 SUM(COALESCE(ca_annee_precedente,0)) ca_n1, SUM(nb_ventes) nb_ventes
 FROM mart.v_ca_mensuel_magasin
 WHERE annee = ANY(:years) AND canal = ANY(:channels)
 GROUP BY annee,mois,nom_mois ORDER BY annee,mois""")
q_region=text("""SELECT region,SUM(ca) ca FROM mart.v_ca_mensuel_magasin
 WHERE annee=ANY(:years) AND canal=ANY(:channels) GROUP BY region ORDER BY ca DESC""")
q_matrix=text("""SELECT magasin,annee,mois,SUM(ca) ca FROM mart.v_ca_mensuel_magasin
 WHERE annee=ANY(:years) AND canal=ANY(:channels)
 GROUP BY magasin,annee,mois ORDER BY magasin,annee,mois""")
q_top=text("""SELECT annee,nom_mois,produit,categorie,quantite_nette,ca,rang
 FROM mart.v_top_produits_mois WHERE annee=ANY(:years)
 ORDER BY annee DESC,mois DESC,rang LIMIT 100""")
q_channel=text("""SELECT annee,nom_mois,ca_web,ca_magasins FROM mart.v_parts_canal
 WHERE annee=ANY(:years) ORDER BY annee,mois""")

try:
    with engine.connect() as c:
        monthly=pd.read_sql(q_month,c,params=p)
        regional=pd.read_sql(q_region,c,params=p)
        matrix=pd.read_sql(q_matrix,c,params=p)
        top=pd.read_sql(q_top,c,params={"years":sel_years})
        channel=pd.read_sql(q_channel,c,params={"years":sel_years})
except SQLAlchemyError as e:
    st.error("Erreur de lecture des data marts.")
    st.code(str(e))
    st.stop()

ca=float(monthly.ca.sum()) if not monthly.empty else 0
n1=float(monthly.ca_n1.sum()) if not monthly.empty else 0
n=int(monthly.nb_ventes.sum()) if not monthly.empty else 0
evol=(ca-n1)/n1*100 if n1 else None
basket=ca/n if n else 0
a,b,c=st.columns(3)
a.metric("Chiffre d'affaires",f"{ca:,.2f} €".replace(","," "))
b.metric("Évolution vs N-1","—" if evol is None else f"{evol:+.1f} %")
c.metric("Panier moyen",f"{basket:,.2f} €".replace(","," "))

st.divider()
left,right=st.columns([1.6,1])
with left:
    st.subheader("CA et CA N-1 par mois")
    if not monthly.empty:
        monthly["période"]=monthly.annee.astype(str)+"-"+monthly.mois.astype(str).str.zfill(2)
        melted=monthly.melt(id_vars=["période"],value_vars=["ca","ca_n1"],var_name="série",value_name="CA (€)")
        melted["série"]=melted["série"].map({"ca":"CA","ca_n1":"CA N-1"})
        fig=px.line(melted,x="période",y="CA (€)",color="série",markers=True)
        fig.update_layout(hovermode="x unified",margin=dict(l=10,r=10,t=20,b=10))
        st.plotly_chart(fig,use_container_width=True)
    else: st.info("Aucune donnée.")
with right:
    st.subheader("CA par région")
    if not regional.empty:
        fig=px.bar(regional,x="region",y="ca",labels={"region":"Région","ca":"CA (€)"})
        st.plotly_chart(fig,use_container_width=True)
    else: st.info("Aucune donnée.")

st.divider()
st.subheader("Magasins × mois")
if not matrix.empty:
    matrix["période"]=matrix.annee.astype(str)+"-"+matrix.mois.astype(str).str.zfill(2)
    pivot=matrix.pivot_table(index="magasin",columns="période",values="ca",aggfunc="sum",fill_value=0)
    st.dataframe(pivot.style.format("{:,.2f} €"),use_container_width=True)
else: st.info("Aucune donnée.")

left,right=st.columns(2)
with left:
    st.subheader("Répartition du CA par canal")
    if not channel.empty:
        totals={"Web":float(channel.ca_web.sum()),"Magasins":float(channel.ca_magasins.sum())}
        if "WEB" not in sel_channels: totals["Web"]=0
        if "MAGASIN" not in sel_channels: totals["Magasins"]=0
        df=pd.DataFrame({"Canal":list(totals.keys()),"CA":list(totals.values())})
        df=df[df.CA>0]
        if not df.empty:
            fig=px.pie(df,names="Canal",values="CA",hole=.5)
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("Aucune donnée pour ces filtres.")
    else: st.info("Aucune donnée.")
with right:
    st.subheader("Top produits par mois")
    if not top.empty: st.dataframe(top,use_container_width=True,hide_index=True)
    else: st.info("Aucune donnée.")

st.caption("Source : PostgreSQL — schémas dwh et mart. Données actualisées au rechargement.")
