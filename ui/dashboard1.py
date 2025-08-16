import streamlit as st
import pandas as pd
import plotly.express as px
from database.crud import list_projects, fetch_kpis_for_project
from utils.helpers import safe_text
from services import data_processing, visualization

def render():
    st.markdown('<div class="header">Performance Dashboard</div>', unsafe_allow_html=True)
    
    projects = list_projects()
    if not projects:
        st.info("Create projects first in Project Setup")
        return
        
    project = st.selectbox("Select Project", projects, format_func=lambda x: safe_text(x.name))
    kpis = fetch_kpis_for_project(project.id)
    
    if not kpis:
        st.info("No KPIs configured for this project")
        return
    
    st.markdown('<div class="section">', unsafe_allow_html=True)
    
    # Process data
    kpi_data, overall_pct, target_total, achieved_total = data_processing.calculate_kpi_metrics(kpis)
    
    # Summary Metrics
    st.subheader("Project Overview")
    cols = st.columns(3)
    cols[0].metric("Total KPIs", len(kpis))
    cols[1].metric("Overall Progress", f"{overall_pct:.1f}%", 
                  delta=f"{achieved_total}/{target_total}")
    cols[2].metric("Completed KPIs", 
                  f"{sum(1 for d in kpi_data if d['Progress'] >= 100)}/{len(kpi_data)}")
    
    # Progress Visualization
    st.markdown("---")
    cols = st.columns([2, 1])
    with cols[0]:
        st.subheader("Progress by KPI")
        df = pd.DataFrame(kpi_data)
        df["KPI_Label"] = df["KPI"]
        fig = visualization.create_progress_chart(df)
        st.plotly_chart(fig, use_container_width=True)
    
    with cols[1]:
        st.subheader("Performance Highlights")
        top_df = df.sort_values("Progress", ascending=False).head(5)
        if not top_df.empty:
            st.write("**Top Performers**")
            for _, row in top_df.iterrows():
                st.progress(int(row["Progress"]), 
                           text=f"{row['KPI_Label']} - {row['Progress']:.1f}%")
        
        low_df = df[df["Progress"] < 100].sort_values("Progress").head(3)
        if not low_df.empty:
            st.write("**Needs Attention**")
            for _, row in low_df.iterrows():
                st.progress(int(row["Progress"]), 
                           text=f"{row['KPI_Label']} - {row['Progress']:.1f}%")
    
    # Detailed KPI Table
    st.markdown("---")
    st.subheader("Detailed KPI Progress")
    st.dataframe(df.drop(columns=["KPI_Label"]), use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

