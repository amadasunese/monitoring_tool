import plotly.express as px

def create_progress_chart(data):
    fig = px.bar(
        data.sort_values("Progress"),
        x="KPI_Label", y="Progress", 
        color="Progress", 
        color_continuous_scale="Blues",
        text="Progress",
        height=400
    )
    fig.update_traces(texttemplate='%{y:.1f}%', textposition='outside')
    fig.update_layout(
        yaxis_range=[0, 110], 
        xaxis_tickangle=-45,
        xaxis_title="KPI",
        yaxis_title="Progress (%)",
        coloraxis_showscale=False
    )
    return fig