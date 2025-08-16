import streamlit as st
from utils.helpers import safe_text
from database.crud import fetch_kpis_for_project

def kpi_selection_card(project):
    """Enhanced KPI selection card with gender disaggregation indicator"""
    kpis = fetch_kpis_for_project(project.id)
    
    if not kpis:
        st.info("No KPIs defined for this project")
        return None
    
    st.subheader("Select KPI")
    
    """    
    Build selection options with gender indicator
    """    
    options = []
    for kpi in kpis:
        gender_icon = " ♀♂" if kpi.is_gender_disaggregated else ""
        label = (
            f"{safe_text(kpi.activity.name)} ➜ "
            f"{safe_text(kpi.name)} "
            f"({safe_text(kpi.unit or '')}){gender_icon}"
        )
        options.append((label, kpi))
    
    # Create selection
    sel = st.selectbox(
        "Choose KPI to measure", 
        options, 
        format_func=lambda x: x[0],
        label_visibility="collapsed"
    )
    
    kpi = sel[1] if sel else None
    
    if kpi:
        # Display KPI info
        cols = st.columns(3)
        cols[0].metric("Unit", safe_text(kpi.unit) or "-")
        cols[1].metric("Frequency", safe_text(kpi.frequency))
        cols[2].metric("Target", f"{kpi.target.target_value if kpi.target else 'N/A'}")
        
        # Show gender disaggregation status
        if kpi.is_gender_disaggregated:
            st.info("This KPI requires gender-disaggregated data collection")
    
    return kpi