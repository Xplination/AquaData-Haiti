import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="AquaData Haiti", page_icon="💧", layout="wide")

st.title("💧 AquaData Haiti: Surface & Groundwater Monitor")
st.markdown("**MARNDR / SNRE Hydrological Registry & DINEPA Field Escalation Prototype**")

# Approximate GPS coordinates for Cul-de-Sac / Petion-Ville / Kenscoff sites
SITE_COORDS = {
    "Dumay": (18.580, -72.230),
    "Campeche": (18.575, -72.215),
    "Sce. Madame": (18.560, -72.190),
    "Zabette": (18.590, -72.240),
    "Puantes": (18.610, -72.280),
    "Freres": (18.530, -72.265),
    "Usine Nadal 1": (18.572, -72.225),
    "Jean Theart": (18.605, -72.255),
    "HASCO Sibert B3": (18.595, -72.245),
    "HASCO Sibert A7": (18.592, -72.242),
    "HASCO Lamartiniere 3": (18.585, -72.235),
    "HASCO Duvivier": (18.588, -72.260),
    "Gustave Placide": (18.578, -72.250),
    "HASCO Vaudreuil 3": (18.570, -72.210),
    "Coop Boutin": (18.568, -72.205),
    "Play Ball": (18.565, -72.275),
    "SNG P1": (18.615, -72.270),
    "Chambrun": (18.582, -72.200),
}

@st.cache_data
def load_data():
    df = pd.read_csv("water_sources.csv")

    def evaluate_risk(row):
        if row["Conductivity_uS_cm"] > 1000 or row["pH"] > 8.5 or row["pH"] < 6.5:
            return "High Risk / Highly Mineralized"
        elif row["Conductivity_uS_cm"] > 500:
            return "Moderate Risk"
        return "Optimal Potability"

    df["Water_Quality_Status"] = df.apply(evaluate_risk, axis=1)
    df["lat"] = df["Source_Name"].map(lambda s: SITE_COORDS.get(s, (18.58, -72.23))[0])
    df["lon"] = df["Source_Name"].map(lambda s: SITE_COORDS.get(s, (18.58, -72.23))[1])
    return df

df = load_data()

# Top Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Monitored Sites", len(df))
col2.metric("Springs vs. Wells", f"{len(df[df['Type']=='Spring'])} S / {len(df[df['Type']!='Spring'])} W")
col3.metric("Avg pH Level", f"{df['pH'].mean():.2f}")
col4.metric("High Risk / Mineralized Sites", len(df[df["Water_Quality_Status"] == "High Risk / Highly Mineralized"]))

st.divider()

# Sidebar Filters
st.sidebar.header("Filter Options")
selected_type = st.sidebar.multiselect(
    "Filter Infrastructure Type:",
    options=df["Type"].unique(),
    default=df["Type"].unique(),
)
selected_status = st.sidebar.multiselect(
    "Filter Quality Status:",
    options=df["Water_Quality_Status"].unique(),
    default=df["Water_Quality_Status"].unique(),
)

filtered_df = df[(df["Type"].isin(selected_type)) & (df["Water_Quality_Status"].isin(selected_status))]

tab1, tab2, tab3 = st.tabs([
    "📋 Survey Registry & Map",
    "📊 Chemical & Flow Analytics",
    "🚨 Field Diagnostic & DINEPA Escalation",
])

with tab1:
    st.subheader("Cul-de-Sac Watershed Spatial Distribution")
    st.map(filtered_df[["lat", "lon"]])

    st.subheader("Field Infrastructure Survey Registry")
    st.dataframe(filtered_df.drop(columns=["lat", "lon"]), use_container_width=True)

    high_risk = filtered_df[filtered_df["Water_Quality_Status"] == "High Risk / Highly Mineralized"]
    if not high_risk.empty:
        st.error("⚠️ **High Mineralization / Anomaly Alert:**")
        for _, row in high_risk.iterrows():
            st.write(
                f"- **{row['Source_Name']} ({row['Type']} in {row['Location']})**: "
                f"Conductivity = {row['Conductivity_uS_cm']} µS/cm | pH = {row['pH']}"
            )

with tab2:
    st.subheader("Conductivity (Salinity) vs. Flow Rate / Well Depth")
    fig = px.scatter(
        filtered_df,
        x="Discharge_or_Depth",
        y="Conductivity_uS_cm",
        color="Water_Quality_Status",
        symbol="Type",
        hover_name="Source_Name",
        labels={
            "Discharge_or_Depth": "Discharge (L/s) / Well Depth (m)",
            "Conductivity_uS_cm": "Conductivity (µS/cm)",
        },
        title="Mineralization vs. Water Source Depth / Flow",
    )
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("Field Diagnostic & DINEPA Response Simulator")
    st.caption("Models hydrologist field checks (pH, conductivity, turbidity, visual risks) and DINEPA escalation pathways.")

    c1, c2 = st.columns(2)
    with c1:
        site_name = st.text_input("Water Point Name", "Source Vaudreuil Nord")
        department = st.selectbox("Department / Region", ["Ouest (Cul-de-Sac)", "Nord (Grand Nord)", "Artibonite", "Sud"])
        ph_val = st.slider("Measured pH", 4.5, 10.5, 7.2, 0.1)
        cond_val = st.number_input("Conductivity (µS/cm)", min_value=50.0, max_value=6000.0, value=420.0, step=10.0)
    with c2:
        turbidity = st.selectbox("Visual Turbidity", ["Clear", "Slightly Cloudy", "High Turbidity / Muddy"])
        near_latrine = st.checkbox("Latrine or wastewater within 30m")
        flood_zone = st.checkbox("Located in flood-prone zone (zone inondable)")
        hth_days = st.slider("Regional HTH (Chlorine) Autonomy (Days Left)", 0, 30, 12)

    if st.button("Run Field & Escalation Assessment", type="primary"):
        critical = cond_val > 1000 or ph_val < 6.5 or ph_val > 8.5 or turbidity == "High Turbidity / Muddy" or near_latrine
        moderate = cond_val > 500 or turbidity == "Slightly Cloudy" or flood_zone

        if critical:
            st.error(f"🚨 **CRITICAL / DO NOT DRINK — {site_name}**")
            st.markdown(
                "**DINEPA Escalation Protocol Triggered:**\n"
                "1. **CPE → TEPAC:** Immediate on-site containment & emergency incident report.\n"
                "2. **URD → OREPA / DRU:** Request mobile shock-chlorination team.\n"
                f"3. **Lab Verification:** Send sample to regional lab ({'Université de Limonade' if department == 'Nord (Grand Nord)' else 'Central Water Quality Lab'})."
            )
        elif moderate:
            st.warning(f"⚠️ **MODERATE RISK / MONITOR — {site_name}**")
            st.markdown(
                "**Recommended Action:** Log in *Bassin Versant* archive, schedule TEPAC follow-up check, and verify household chlorination."
            )
        else:
            st.success(f"✅ **OPTIMAL POTABILITY — {site_name}**")
            st.markdown("**Recommended Action:** Archive baseline reading in *Bassin Versant* dossier; no emergency escalation required.")

        if hth_days <= 5:
            st.warning(f"🧪 **Supply Chain Alert:** Departmental HTH chlorine stock is at **{hth_days} days** of autonomy—trigger warehouse reorder.")
