import streamlit as st
from database.crud import (
    create_project, list_projects, add_thematic_area, 
    add_objective, add_activity, add_kpi, set_target
)
from utils.helpers import safe_text
from database.base import get_session
from database.models import ThematicArea, KPI, Objective, Activity

def render():
    st.markdown('<div class="header">Project Configuration</div>', unsafe_allow_html=True)
    
    with st.expander("Create New Project", expanded=True):
        with st.form("project_form", clear_on_submit=True):
            cols = st.columns([3, 1])
            pname = cols[0].text_input("Project Name*", placeholder="Enter project name")
            pdesc = st.text_area("Description", placeholder="Project overview and objectives")
            submitted = cols[1].form_submit_button("Create")
            
            if submitted:
                if not pname.strip():
                    st.error("Project name is required")
                else:
                    try:
                        p = create_project(pname.strip(), pdesc.strip())
                        st.success(f"✅ Project '{safe_text(p.name)}' created")
                    except Exception as e:
                        st.error(f"Error: {safe_text(e)}")

    st.markdown('<div class="section">', unsafe_allow_html=True)
    projects = list_projects()
    if not projects:
        st.info("No projects found. Create your first project above.")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    project = st.selectbox("Select Project", projects, format_func=lambda x: safe_text(x.name))
    
    # Thematic Area Management
    with st.expander("Thematic Areas", expanded=True):
        with st.form("add_area"):
            ta_name = st.text_input("Thematic Area Name*", placeholder="e.g., Education, Healthcare")
            if st.form_submit_button("Add Thematic Area"):
                if ta_name.strip():
                    t = add_thematic_area(project.id, ta_name.strip())
                    st.success(f"Added: {safe_text(t.name)}")
                else:
                    st.error("Name required")

    # List thematic areas
    with get_session() as s:
        tas = s.query(ThematicArea).filter(ThematicArea.project_id==project.id).all()
    
    if tas:
        ta_sel = st.selectbox("Select Thematic Area", tas, format_func=lambda x: safe_text(x.name))
        
        # Objectives
        with st.expander("Objectives", expanded=True):
            with st.form("add_objective"):
                obj_name = st.text_input("Objective Name*", placeholder="Specific measurable objective")
                if st.form_submit_button("Add Objective"):
                    if obj_name.strip():
                        o = add_objective(ta_sel.id, obj_name.strip())
                        st.success(f"Added: {safe_text(o.name)}")
                    else:
                        st.error("Objective name required")
        
        # List objectives
        with get_session() as s:
            objs = s.query(Objective).filter(Objective.thematic_area_id==ta_sel.id).all()
        
        if objs:
            obj_sel = st.selectbox("Select Objective", objs, format_func=lambda x: safe_text(x.name))
            
            # Activities
            with st.expander("Activities", expanded=True):
                with st.form("add_activity"):
                    act_name = st.text_input("Activity Name*", placeholder="Specific action or task")
                    act_desc = st.text_area("Activity Description", placeholder="Details about the activity")
                    if st.form_submit_button("Add Activity"):
                        if act_name.strip():
                            a = add_activity(obj_sel.id, act_name.strip(), act_desc.strip())
                            st.success(f"Added: {safe_text(a.name)}")
                        else:
                            st.error("Activity name required")
            
            # List activities
            with get_session() as s:
                acts = s.query(Activity).filter(Activity.objective_id==obj_sel.id).all()
            
            if acts:
                act_sel = st.selectbox("Select Activity", acts, format_func=lambda x: safe_text(x.name))
                
                with st.expander("Key Performance Indicators", expanded=True):
                    with st.form("add_kpi"):
                        kpi_name = st.text_input("KPI Name*", placeholder="Measurable indicator")
                        unit = st.text_input("Unit", placeholder="e.g., people, %, units")
                        freq = st.selectbox("Frequency", ["Monthly", "Quarterly"])
                        
                        # Add gender disaggregation toggle
                        gender_disaggregated = st.checkbox(
                            "Require gender disaggregation", 
                            help="Collect male/female breakdown for this KPI"
                        )
                        
                        target_val = st.number_input("Target Value*", min_value=0.0, value=0.0)
                        
                        if st.form_submit_button("Add KPI & Target"):
                            if kpi_name.strip():
                                k = add_kpi(
                                    act_sel.id, 
                                    kpi_name.strip(), 
                                    unit.strip(), 
                                    freq,
                                    gender_disaggregated
                                )
                                set_target(k.id, float(target_val))
                                st.success(f"Added KPI: {safe_text(k.name)}")
                            else:
                                st.error("KPI name required")
    
    st.markdown('</div>', unsafe_allow_html=True)