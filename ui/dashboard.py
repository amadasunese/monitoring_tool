import streamlit as st
import pandas as pd
import plotly.express as px
from database.crud import list_projects, fetch_kpis_for_project, get_measurements_for_kpi
from utils.helpers import safe_text
from services import data_processing, visualization

def render_gender_chart(measurements, kpi_name):
    """Render gender breakdown chart for disaggregated KPIs"""
    if not measurements:
        return None
        
    gender_data = []
    for m in measurements:
        if m.male_value is not None or m.female_value is not None:
            if m.period:
                period = m.period
            else:
                period = m.quarter
                
            if m.male_value is not None:
                gender_data.append({"Gender": "Male", "Value": m.male_value, "Period": period})
            if m.female_value is not None:
                gender_data.append({"Gender": "Female", "Value": m.female_value, "Period": period})
    
    if not gender_data:
        return None
    
    df = pd.DataFrame(gender_data)
    fig = px.bar(
        df, 
        x="Period", 
        y="Value", 
        color="Gender",
        barmode="group",
        title=f"Gender Breakdown for {safe_text(kpi_name)}",
        color_discrete_map={
            "Male": "#1f77b4", 
            "Female": "#ff7f0e"
        }
    )
    fig.update_layout(
        showlegend=True,
        xaxis_title="Period",
        yaxis_title="Value",
        legend_title="Gender"
    )
    return fig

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
    
    # Gender Summary Card
    gender_kpis = [k for k in kpis if k.is_gender_disaggregated]
    if gender_kpis:
        gender_data = []
        for kpi in gender_kpis:
            measurements = get_measurements_for_kpi(kpi.id)
            for m in measurements:
                gender_data.append({
                    "KPI": safe_text(kpi.name),
                    "Male": m.male_value or 0,
                    "Female": m.female_value or 0
                })
        
        if gender_data:
            gender_df = pd.DataFrame(gender_data)
            # Only sum numeric columns
            gender_summary = gender_df.sum(numeric_only=True)

            st.markdown("---")
            st.subheader("Gender Distribution Summary")

            total = gender_summary.sum()
            male = gender_summary.get("Male", 0)
            female = gender_summary.get("Female", 0)

            cols = st.columns(4)
            cols[0].metric("Total", f"{int(total)}")
            cols[1].metric("Male", f"{int(male)}", f"{male/total*100:.1f}%" if total else "0%")
            cols[2].metric("Female", f"{int(female)}", f"{female/total*100:.1f}%" if total else "0%")

            fig = px.pie(
                names=["Male", "Female"],
                values=[male, female],
                title="Overall Gender Distribution",
                color_discrete_map={
                    "Male": "#1f77b4",
                    "Female": "#ff7f0e",
                }
            )
            st.plotly_chart(fig, use_container_width=True)


    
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
    
    # Detailed KPI Table with Gender Breakdown
    st.markdown("---")
    st.subheader("Detailed KPI Progress")
    
    # Create display dataframe
    display_df = df.drop(columns=["KPI_Label"])
    
    # Add gender columns if any KPI has disaggregated data
    if any(kpi.is_gender_disaggregated for kpi in kpis):
        gender_cols = ["Male", "Female"]
        for col in gender_cols:
            display_df[col] = None
            
        # Fill gender data where available
        for idx, row in display_df.iterrows():
            kpi = next((k for k in kpis if safe_text(k.name) == row["KPI"]), None)
            if kpi and kpi.is_gender_disaggregated:
                measurements = get_measurements_for_kpi(kpi.id)
                if measurements:
                    male = sum(m.male_value or 0 for m in measurements)
                    female = sum(m.female_value or 0 for m in measurements)
                    display_df.at[idx, "Male"] = male
                    display_df.at[idx, "Female"] = female
    
    # Configure columns
    column_config = {
        "Progress": st.column_config.ProgressColumn(
            format="%.1f%%",
            min_value=0,
            max_value=100,
        )
    }
    
    # Display table
    st.dataframe(
        display_df, 
        use_container_width=True,
        column_config=column_config
    )
    
    # Gender Breakdown Charts
    gender_kpis = [k for k in kpis if k.is_gender_disaggregated]
    if gender_kpis:
        st.markdown("---")
        st.subheader("Gender Disaggregated KPIs")
        
        for kpi in gender_kpis:
            with st.expander(f"Gender Breakdown: {safe_text(kpi.name)}", expanded=True):
                measurements = get_measurements_for_kpi(kpi.id)
                if measurements:
                    fig = render_gender_chart(measurements, kpi.name)
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("No gender-disaggregated data available")
                else:
                    st.info("No measurements recorded for this KPI")
    
    st.markdown('</div>', unsafe_allow_html=True)