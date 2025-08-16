import streamlit as st
import pandas as pd
import os
from database.crud import get_session, KPI
from utils.helpers import safe_text
from database.base import engine

def render():
    st.markdown('<div class="header">Export Center</div>', unsafe_allow_html=True)
    st.markdown('<div class="section">', unsafe_allow_html=True)
    
    # Database file download
    db_exists = os.path.exists("monitoring.db")
    if db_exists:
        with st.container():
            cols = st.columns([3, 1])
            cols[0].success("Database file exists: monitoring.db")
            with open("monitoring.db", "rb") as f:
                cols[1].download_button("Download Database", f, file_name="monitoring.db")
    
    # KPI Report
    st.subheader("Export KPI Data")
    if st.button("Generate Project Summary Report"):
        with get_session() as s:
            kpis_all = s.query(KPI).all()
            rows = []
            for k in kpis_all:
                target_val = k.target.target_value if k.target else None
                achieved = sum(m.value for m in k.measurements) if k.measurements else 0
                pct = (achieved / target_val * 100) if (target_val and target_val > 0) else None
                rows.append({
                    "Project": safe_text(k.activity.objective.thematic_area.project.name),
                    "Thematic Area": safe_text(k.activity.objective.thematic_area.name),
                    "Objective": safe_text(k.activity.objective.name),
                    "Activity": safe_text(k.activity.name),
                    "KPI": safe_text(k.name),
                    "Unit": safe_text(k.unit),
                    "Frequency": safe_text(k.frequency),
                    "Target": target_val,
                    "Achieved": achieved,
                    "Progress (%)": pct
                })
            
            df_export = pd.DataFrame(rows)
            csv = df_export.to_csv(index=False).encode("utf-8")
            
            st.download_button(
                label="Download CSV Report",
                data=csv,
                file_name="kpi_summary_report.csv",
                mime="text/csv"
            )
            st.success(f"Exported {len(df_export)} records")
            st.dataframe(df_export.head(10))
    
    st.markdown('</div>', unsafe_allow_html=True)