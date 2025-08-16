from database.base import get_session
from database.models import Project, ThematicArea, Objective, Activity, KPI, Target, Measurement, User, AuditLog
from sqlalchemy.orm import joinedload
from datetime import datetime

# User Management Functions
def create_user(username: str, email: str, hashed_password: str, 
               full_name: str = None, role: str = "user", is_active: bool = True):
    with get_session() as s:
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
            role=role,
            is_active=is_active
        )
        s.add(user)
        s.commit()
        s.refresh(user)
        return user

def get_user_by_username(session, username: str):
    return session.query(User).filter(User.username == username).first()

def get_user_by_id(user_id: int):
    with get_session() as s:
        return s.query(User).get(user_id)

def get_all_users():
    with get_session() as s:
        return s.query(User).order_by(User.username).all()

def update_user_status(user_id: int, is_active: bool):
    with get_session() as s:
        user = s.query(User).get(user_id)
        if user:
            user.is_active = is_active
            s.commit()
            s.refresh(user)
            return user
        return None

def update_user_role(user_id: int, new_role: str):
    with get_session() as s:
        user = s.query(User).get(user_id)
        if user:
            user.role = new_role
            s.commit()
            s.refresh(user)
            return user
        return None

def update_user_password(user_id: int, new_password: str):
    with get_session() as s:
        user = s.query(User).get(user_id)
        if user:
            user.hashed_password = get_password_hash(new_password)
            s.commit()
            s.refresh(user)
            return user
        return None

def update_last_login(user_id: int):
    with get_session() as s:
        user = s.query(User).get(user_id)
        if user:
            user.last_login = datetime.utcnow()
            s.commit()


# Audit Log Functions
def log_audit_event(user_id: int, action: str, details: str = None):
    with get_session() as s:
        log = AuditLog(
            user_id=user_id,
            action=action,
            details=details
        )
        s.add(log)
        s.commit()
        return log

def get_audit_logs(limit: int = 100):
    with get_session() as s:
        return (
            s.query(AuditLog)
            .options(joinedload(AuditLog.user))
            .order_by(AuditLog.timestamp.desc())
            .limit(limit)
            .all()
        )

# Project management Functions
def create_project(name, description=""):
    with get_session() as s:
        p = Project(name=name, description=description)
        s.add(p)
        s.commit()
        s.refresh(p)
        return p

def list_projects():
    with get_session() as s:
        return s.query(Project).order_by(Project.name).all()

def add_thematic_area(project_id, name):
    with get_session() as s:
        t = ThematicArea(project_id=project_id, name=name)
        s.add(t)
        s.commit()
        s.refresh(t)
        return t

def add_objective(thematic_area_id, name):
    with get_session() as s:
        o = Objective(thematic_area_id=thematic_area_id, name=name)
        s.add(o)
        s.commit()
        s.refresh(o)
        return o

def add_activity(objective_id, name, description=""):
    with get_session() as s:
        a = Activity(objective_id=objective_id, name=name, description=description)
        s.add(a)
        s.commit()
        s.refresh(a)
        return a

def add_kpi(activity_id, name, unit, frequency, is_gender_disaggregated):
    with get_session() as s:
        k = KPI(activity_id=activity_id, name=name, unit=unit, frequency=frequency, is_gender_disaggregated=is_gender_disaggregated)
        s.add(k)
        s.commit()
        s.refresh(k)
        return k

def set_target(kpi_id, target_value):
    with get_session() as s:
        t = s.query(Target).filter(Target.kpi_id==kpi_id).one_or_none()
        if t:
            t.target_value = target_value
        else:
            t = Target(kpi_id=kpi_id, target_value=target_value)
            s.add(t)
        s.commit()
        s.refresh(t)
        return t

def add_measurement(kpi_id, period, quarter, value, 
                   male_value=None, female_value=None, other_value=None):
    with get_session() as s:
        m = Measurement(
            kpi_id=kpi_id,
            period=period,
            quarter=quarter,
            value=value,
            male_value=male_value,
            female_value=female_value,
            # other_value=other_value
        )
        s.add(m)
        s.commit()
        s.refresh(m)
        return m
    
def fetch_kpis_for_project(project_id):
    with get_session() as s:
        kpis = (
            s.query(KPI)
            .options(
                joinedload(KPI.activity),
                joinedload(KPI.target),
                joinedload(KPI.measurements)
            )
            .join(Activity)
            .join(Objective)
            .join(ThematicArea)
            .filter(ThematicArea.project_id == project_id)
            .all()
        )
    return kpis

def get_recent_measurements(limit=30):
    with get_session() as s:
        measurements = (
            s.query(Measurement)
            .options(
                joinedload(Measurement.kpi)
                .joinedload(KPI.activity)
                .joinedload(Activity.objective)
                .joinedload(Objective.thematic_area)
                .joinedload(ThematicArea.project)
            )
            .order_by(Measurement.entered_on.desc())
            .limit(limit)
            .all()
        )
    return measurements


def get_measurements_for_kpi(kpi_id: int, limit: int = None, include_kpi_details: bool = False):
    """
    Retrieve measurements for a specific KPI
    
    Args:
        kpi_id: ID of the KPI to retrieve measurements for
        limit: Maximum number of measurements to return (optional)
        include_kpi_details: Whether to load KPI relationships (for display purposes)
        
    Returns:
        List of Measurement objects
    """
    with get_session() as s:
        query = s.query(Measurement)
        
        """load KPI relationships for display"""
        if include_kpi_details:
            query = query.options(
                joinedload(Measurement.kpi)
                .joinedload(KPI.activity)
                .joinedload(Activity.objective)
                .joinedload(Objective.thematic_area)
                .joinedload(ThematicArea.project)
            )
        
        # Filter by KPI ID and order by most recent
        query = query.filter(Measurement.kpi_id == kpi_id)
        query = query.order_by(Measurement.entered_on.desc())
        
        # Apply limit if specified
        if limit:
            query = query.limit(limit)
            
        return query.all()