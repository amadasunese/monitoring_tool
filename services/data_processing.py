def calculate_kpi_metrics(kpis):
    kpi_data = []
    target_total = 0
    achieved_total = 0

    for kpi in kpis:
        target_val = kpi.target.target_value if kpi.target else 0
        achieved = sum(m.value for m in kpi.measurements) if kpi.measurements else 0
        pct = (achieved / target_val * 100) if target_val > 0 else 0
        
        kpi_info = {
            "Activity": safe_text(kpi.activity.name),
            "KPI": safe_text(kpi.name),
            "Unit": safe_text(kpi.unit),
            "Target": target_val,
            "Achieved": achieved,
            "Progress": min(100, pct),
            "kpi_object": kpi
        }
        
        kpi_data.append(kpi_info)
        target_total += target_val
        achieved_total += achieved

    overall_pct = (achieved_total / target_total * 100) if target_total > 0 else 0

    return kpi_data, overall_pct, target_total, achieved_total


# Import here to avoid circular dependency
from utils.helpers import safe_text