# 💧 AquaData Haiti

A web app I built with Python and Streamlit to track water quality across springs and wells in Haiti and simulate DINEPA field response protocols.

🔗 **Live App:** [https://aquadata-haiti.streamlit.app](https://aquadata-haiti.streamlit.app/#aqua-data-haiti-surface-and-groundwater-monitor)

---

### Why I Built This
After seeing my dad's hydrology fieldwork and learning how local water emergencies get reported in Haiti, I wanted to build a simple digital tool that puts historical water source data, maps, and emergency checklists in one place.

---

### What It Does
* **Water Source Map & Table:** Shows 18 springs and wells from the Cul-de-Sac watershed (using MARNDR / SNRE hydrological records), including pH, conductivity (µS/cm), temperature, and flow rate / well depth.
* **Automatic Risk Flags:** Checks each site's conductivity and pH to sort sources into *Optimal Potability*, *Moderate Risk*, or *High Risk / Highly Mineralized*.
* **Charts:** Compares conductivity against flow rate and well depth so patterns are easy to spot.
* **Field Check & DINEPA Escalation Simulator:** Lets you enter field readings (pH, conductivity, turbidity, nearby latrines, flood risk, and chlorine stock days left) to see if a source is safe or needs to be escalated (**CPE → TEPAC → URD → OREPA / DRU**) and sent to a regional lab.

---

### Built With
* Python (`streamlit`, `pandas`, `plotly`)
* Historical hydrological records from MARNDR / SNRE (*Bassin Versant 13 — Cul-de-Sac*)

---

### How to Run It Locally
```bash
git clone [https://github.com/Xplination/AquaData-Haiti.git](https://github.com/Xplination/AquaData-Haiti.git)
cd AquaData-Haiti
pip install -r requirements.txt
streamlit run app.py
