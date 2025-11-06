
import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="SANTECIE – Foch : Éligibilité des actes", page_icon="✅", layout="wide")

# Header with logos
c1, c2, c3 = st.columns([1,3,1])
with c1:
    st.image("logo_foch.png", use_column_width=True)
with c2:
    st.markdown("<h1 style='text-align:center;'>SANTECIE – Foch : Éligibilité des actes</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:gray;'>Version web de consultation et export des règles d'éligibilité par service</p>", unsafe_allow_html=True)
with c3:
    st.image("logo_santecie.jpg", use_column_width=True)

st.divider()

st.markdown("""
**Mode d'emploi :**
1. Téléversez le fichier Excel d'éligibilité (un onglet par service).
2. Filtrez par **Service**, **Soin / Acte** et **Éligibilité**.
3. Consultez la fiche ou le tableau, puis **exportez** si besoin.
""")

@st.cache_data
def load_normalized_from_excel(file_bytes: bytes) -> pd.DataFrame:
    xls = pd.ExcelFile(BytesIO(file_bytes))
    frames = []
    for sheet in xls.sheet_names:
        try:
            df = pd.read_excel(xls, sheet_name=sheet)
            frames.append(normalize_sheet(df, sheet))
        except Exception as e:
            st.warning(f"Feuille '{sheet}' ignorée ({e})")
    if not frames:
        return pd.DataFrame(columns=["Service", "Soin / Acte", "Commentaires", "Éligibilité"])
    return pd.concat(frames, ignore_index=True)

def normalize_sheet(df: pd.DataFrame, service_name: str) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    out = pd.DataFrame(index=df.index)
    out["Service"] = service_name
    # Acte column
    acte_col = None
    for c in df.columns:
        if str(c).lower().startswith("acte"):
            acte_col = c
            break
    if acte_col is None:
        acte_col = df.columns[0]
    out["Soin / Acte"] = df[acte_col].astype(str).str.strip()
    # Comments
    comment_cols = [c for c in df.columns if "comment" in str(c).lower() or "condition" in str(c).lower()]
    if comment_cols:
        comments = df[comment_cols].astype(str)
        comments = comments.applymap(lambda x: "" if str(x).strip().lower() in {"nan", "none"} else str(x).strip())
        out["Commentaires"] = comments.apply(lambda r: " | ".join([x for x in r if x]), axis=1)
    else:
        out["Commentaires"] = ""
    # Eligibility
    elig_col = None
    for c in df.columns:
        cl = str(c).lower()
        if "élig" in cl or "elig" in cl:
            elig_col = c
            break
    if elig_col and elig_col in df.columns:
        elig_raw = df[elig_col].astype(str).str.strip().str.lower()
        def map_elig(x):
            if ("non" in x and "élig" in x) or ("non" in x and "elig" in x):
                return "Non éligible"
            if "élig" in x or "elig" in x:
                return "Éligible"
            if x in {"oui", "yes"}:
                return "Éligible"
            if x in {"non", "no"}:
                return "Non éligible"
            return "À confirmer"
        out["Éligibilité"] = elig_raw.map(map_elig)
    else:
        comments_lower = out["Commentaires"].str.lower().fillna("")
        out["Éligibilité"] = comments_lower.apply(
            lambda x: "Non éligible" if ("non " in x or x.strip() == "non") and "oui" not in x
            else ("Éligible" if "oui" in x and "non" not in x else "À confirmer")
        )
    out = out[out["Soin / Acte"].str.len() > 0]
    return out

# Data source
default_csv_path = "santecie_eligibilite_norm.csv"
uploaded = st.file_uploader("Téléverser le fichier Excel (.xlsx)", type=["xlsx"])

if uploaded is not None:
    data = load_normalized_from_excel(uploaded.read())
else:
    try:
        data = pd.read_csv(default_csv_path)
    except Exception:
        data = pd.DataFrame(columns=["Service", "Soin / Acte", "Commentaires", "Éligibilité"])

# Sidebar filters
with st.sidebar:
    st.header("Filtres")
    services = sorted([s for s in data["Service"].dropna().unique()])
    service = st.selectbox("Service", options=["(Tous)"] + services)
    subset = data if service == "(Tous)" else data[data["Service"] == service]
    soins = sorted(subset["Soin / Acte"].dropna().unique().tolist())
    soin = st.selectbox("Soin / Acte", options=["(Tous)"] + soins)
    elig_options = ["(Tous)", "Éligible", "Non éligible", "À confirmer"]
    elig_filter = st.selectbox("Éligibilité", options=elig_options)
    search = st.text_input("Recherche texte (acte/commentaire)")

# Apply filters
df = data.copy()
if service != "(Tous)":
    df = df[df["Service"] == service]
if soin != "(Tous)":
    df = df[df["Soin / Acte"] == soin]
if elig_filter != "(Tous)":
    df = df[df["Éligibilité"] == elig_filter]
if search:
    s = search.lower().strip()
    df = df[df.apply(lambda r: s in str(r["Soin / Acte"]).lower() or s in str(r["Commentaires"]).lower(), axis=1)]

# Display
st.subheader("Résultats")
if df.empty:
    st.info("Aucun résultat pour ces filtres.")
else:
    if len(df) == 1:
        r = df.iloc[0]
        st.markdown(f"### 🏥 {r['Service']} — **{r['Soin / Acte']}**")
        badge = "🟢 **Éligible**" if r["Éligibilité"] == "Éligible" else ("🔴 **Non éligible**" if r["Éligibilité"] == "Non éligible" else "🟡 **À confirmer**")
        st.markdown(badge)
        if str(r["Commentaires"]).strip():
            st.markdown("**Commentaires**")
            st.write(str(r["Commentaires"]))
    st.dataframe(df.reset_index(drop=True), use_container_width=True)

    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Exporter la sélection (CSV)", data=csv_bytes, file_name="selection_eligibilite.csv", mime="text/csv")

st.caption("© Hôpital Foch x SANTECIE — Usage interne.")
