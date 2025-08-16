import streamlit as st
import pandas as pd
from datetime import datetime
from database.crud import (
    list_projects, fetch_kpis_for_project, 
    add_measurement, get_recent_measurements
)
from utils.helpers import safe_text
from ui.components import kpi_selection_card

def render_gender_inputs():
    """Render gender disaggregation input fields"""
    st.subheader("Gender Disaggregation")
    cols = st.columns(3)
    male = cols[0].number_input("Male", min_value=0.0, value=0.0, step=1.0)
    female = cols[1].number_input("Female", min_value=0.0, value=0.0, step=1.0)
    total = male + female
    
    st.metric("Total Achievement", total)
    
    return total, male, female

def render():
    st.markdown('<div class="header">Data Collection</div>', unsafe_allow_html=True)
    
    projects = list_projects()
    if not projects:
        st.info("Create projects first in Project Setup")
        return
    
    project = st.selectbox("Select Project", projects, format_func=lambda x: safe_text(x.name))
    kpi = kpi_selection_card(project)
    
    if not kpi:
        return
    
    st.markdown('<div class="section">', unsafe_allow_html=True)
    
    # Measurement Input
    if kpi.frequency == "Monthly":
        period = st.date_input("Month", value=datetime.today())
        period_key = period.strftime("%Y-%m")
        quarter_key = None
    else:
        cols = st.columns(2)
        q_year = cols[0].selectbox("Year", [2024, 2025, 2026], index=1)
        q_quarter = cols[1].selectbox("Quarter", ["Q1", "Q2", "Q3", "Q4"])
        period_key = None
        quarter_key = f"{q_quarter}-{q_year}"
    
    # Gender disaggregation handling
    if kpi.is_gender_disaggregated:
        total_value, male_value, female_value = render_gender_inputs()
    else:
        total_value = st.number_input("Achieved Value", min_value=0.0, value=0.0, step=1.0)
        male_value = female_value = None
    
    if st.button("Save Measurement", type="primary"):
        m = add_measurement(
            kpi.id, 
            period_key, 
            quarter_key, 
            float(total_value),
            male_value=male_value,
            female_value=female_value,
            # other_value=other_value
        )
        st.success(f"✅ Measurement saved for {safe_text(period_key or quarter_key)}")
    
    # Recent Measurements Table with gender breakdown
    st.markdown("---")
    st.subheader("Recent Measurements")

    recent = get_recent_measurements(limit=30)
    
    if recent:
        data = []
        for r in recent:
            row = {
                "Project": safe_text(r.kpi.activity.objective.thematic_area.project.name),
                "KPI": safe_text(r.kpi.name),
                "Period": safe_text(r.period or r.quarter),
                "Total": r.value,
                "Unit": safe_text(r.kpi.unit),
                "Recorded": r.entered_on.strftime("%Y-%m-%d %H:%M")
            }
            
            # Add gender columns if disaggregated
            if r.kpi.is_gender_disaggregated:
                row["Male"] = r.male_value
                row["Female"] = r.female_value
            
            data.append(row)
        
        # Configure columns for gender data
        column_config = {
            "Recorded": st.column_config.DatetimeColumn(),
            "Total": st.column_config.NumberColumn(),
        }
        
        # Add gender column configs if needed
        if any(r.kpi.is_gender_disaggregated for r in recent):
            gender_config = {
                "Male": st.column_config.NumberColumn(),
                "Female": st.column_config.NumberColumn(),
            }
            column_config.update(gender_config)
        
        st.dataframe(
            pd.DataFrame(data), 
            height=300,
            use_container_width=True,
            column_config=column_config
        )
    else:
        st.info("No measurements recorded yet")
    
    st.markdown('</div>', unsafe_allow_html=True)