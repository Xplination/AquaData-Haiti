import streamlit as st
import pandas as pd
import plotly.express as px

# Page Configuration
st.set_page_config(page_title="AquaData Haiti", page_icon="💧", layout="wide")

st.title("💧 AquaData Haiti: Surface & Groundwater Monitor")
st.markdown("**MARNDR / SNRE Hydrological Registry — Springs & Borehole Infrastructure**")

# Load Dataset
@st.cache_data
def load_data():
    df = pd.read_csv("water_sources.csv")
    def evaluate_risk(row):
        if row['Conductivity_uS_cm'] > 1000 or row['pH'] > 8.5 or row['pH'] < 6.5:
            return "High Risk / Highly Mineralized"
        elif row['Conductivity_uS_cm'] > 500:
            return "Moderate Risk"
        else:
            return "Optimal Potability"
    
    df['Water_Quality_Status'] = df.apply(evaluate_risk, axis=1)
    return df

df = load_data()

# Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Monitored Sites", len(df))
col2.metric("Springs vs. Wells", f"{len(df[df['Type']=='Spring'])} S / {len(df[df['Type']!='Spring'])} W")
col3.metric("Avg pH Level", f"{df['pH'].mean():.2f}")
col4.metric("High Risk / Mineralized Sites", len(df[df['Water_Quality_Status'] == "High Risk / Highly Mineralized"]))

st.divider()

# Sidebar Filters
st.sidebar.header("Filter Options")
selected_type = st.sidebar.multiselect(
    "Filter Infrastructure Type:",
    options=df['Type'].unique(),
    default=df['Type'].unique()
)

selected_status = st.sidebar.multiselect(
    "Filter Quality Status:",
    options=df['Water_Quality_Status'].unique(),
    default=df['Water_Quality_Status'].unique()
)

filtered_df = df[(df['Type'].isin(selected_type)) & (df['Water_Quality_Status'].isin(selected_status))]

# Tabs for Registry & Analytics
tab1, tab2 = st.tabs(["📋 Survey Registry", "📊 Interactive Quality Analytics"])

with tab1:
    st.subheader("Field Infrastructure Survey Registry")
    st.dataframe(filtered_df, use_container_width=True)
    
    high_risk = filtered_df[filtered_df['Water_Quality_Status'] == "High Risk / Highly Mineralized"]
    if not high_risk.empty:
        st.error("⚠️ **High Mineralization / Anomaly Alert:**")
        for _, row in high_risk.iterrows():
            st.write(f"- **{row['Source_Name']} ({row['Type']} in {row['Location']})**: Conductivity = {row['Conductivity_uS_cm']} µS/cm | pH = {row['pH']}")

with tab2:
    st.subheader("Conductivity (Salinity) Distribution by Site")
    fig = px.scatter(
        filtered_df,
        x="Discharge_or_Depth",
        y="Conductivity_uS_cm",
        color="Water_Quality_Status",
        symbol="Type",
        hover_name="Source_Name",
        labels={"Discharge_or_Depth": "Discharge (L/s) / Depth (m)", "Conductivity_uS_cm": "Conductivity (µS/cm)"},
        title="Mineralization vs. Water Source Depth / Flow"
    )
    st.plotly_chart(fig, use_container_width=True)
