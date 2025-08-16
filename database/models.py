from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, engine, Boolean
from sqlalchemy.orm import relationship, joinedload
from database.base import Base
from datetime import datetime


class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, nullable=True)
    thematic_areas = relationship("ThematicArea", back_populates="project")

class ThematicArea(Base):
    __tablename__ = "thematic_areas"
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    name = Column(String, nullable=False)
    project = relationship("Project", back_populates="thematic_areas")
    objectives = relationship("Objective", back_populates="thematic_area")

class Objective(Base):
    __tablename__ = "objectives"
    id = Column(Integer, primary_key=True)
    thematic_area_id = Column(Integer, ForeignKey("thematic_areas.id"))
    name = Column(String, nullable=False)
    thematic_area = relationship("ThematicArea", back_populates="objectives")
    activities = relationship("Activity", back_populates="objective")

class Activity(Base):
    __tablename__ = "activities"
    id = Column(Integer, primary_key=True)
    objective_id = Column(Integer, ForeignKey("objectives.id"))
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    objective = relationship("Objective", back_populates="activities")
    kpis = relationship("KPI", back_populates="activity")

class KPI(Base):
    __tablename__ = "kpis"
    id = Column(Integer, primary_key=True)
    activity_id = Column(Integer, ForeignKey("activities.id"))
    name = Column(String, nullable=False)
    unit = Column(String, nullable=True)
    frequency = Column(String, nullable=False, default="Monthly")
    activity = relationship("Activity", back_populates="kpis")
    target = relationship("Target", uselist=False, back_populates="kpi")
    is_gender_disaggregated = Column(Boolean, default=False)
    measurements = relationship("Measurement", back_populates="kpi", cascade="all, delete-orphan")

class Target(Base):
    __tablename__ = "targets"
    id = Column(Integer, primary_key=True)
    kpi_id = Column(Integer, ForeignKey("kpis.id"))
    target_value = Column(Float, nullable=False)
    kpi = relationship("KPI", back_populates="target")

class Measurement(Base):
    __tablename__ = "measurements"
    id = Column(Integer, primary_key=True)
    kpi_id = Column(Integer, ForeignKey("kpis.id"))
    period = Column(String, nullable=True)
    quarter = Column(String, nullable=True)
    value = Column(Float, nullable=False)
    male_value = Column(Float, nullable=True)
    female_value = Column(Float, nullable=True)
    entered_on = Column(DateTime, default=lambda: datetime.utcnow())

    kpi = relationship("KPI", back_populates="measurements")
    
    # Import here to avoid circular dependency
    from datetime import datetime


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    role = Column(String, default="user")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String, nullable=False)
    details = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    user = relationship("User")