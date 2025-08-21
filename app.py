import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(page_title="Roadmaps", layout="wide")

# --- Hide Streamlit chrome ---
st.markdown("""
<style>
[data-testid="stHeader"], footer, .st-emotion-cache-1dp5vir, .st-emotion-cache-12fmjuu {
    display: none !important;
}
.block-container {
    padding-top: 0rem;
    padding-bottom: 0rem;
    padding-left: 1rem;
    padding-right: 1rem;
}
</style>
""", unsafe_allow_html=True)

# --------------------------- HELPERS ---------------------------
def week_to_date(year: int, s: int) -> datetime:
    jan1 = datetime(year, 1, 1)
    start = jan1 + timedelta(days=(7 - jan1.weekday()) % 7)
    return start + timedelta(weeks=s-1)

def df_from_items(year, items, palette):
    rows = []
    for it in items:
        rows.append({
            "Proyecto": it["name"],
            "Inicio": week_to_date(year, it["start"]),
            "Fin": week_to_date(year, it["end"]),
            "Color": palette.get(it.get("color","default"), palette["default"]),
            "Desc": it.get("desc",""),
        })
    return pd.DataFrame(rows)

def make_figure(df, show_weeks):
    fig = px.timeline(
        df, x_start="Inicio", x_end="Fin", y="Proyecto",
        color="Proyecto", color_discrete_sequence=df["Color"],
        hover_data={"Desc":True,"Inicio":True,"Fin":True,"Proyecto":False}
    )
    fig.update_yaxes(autorange="reversed")
    # Show/hide weekly ticks
    if show_weeks:
        year = df["Inicio"].min().year
        ticks = [week_to_date(year, s) for s in range(1,53)]
        ticktext = [f"S{s:02d}" for s in range(1,53)]
        fig.update_xaxes(tickmode="array", tickvals=ticks, ticktext=ticktext, tickfont=dict(size=9))
    fig.update_layout(
        margin=dict(l=0,r=0,t=0,b=0),
        height=500,
        showlegend=False,
        xaxis=dict(showgrid=False)
    )
    return fig

# --------------------------- DATA ---------------------------
PALETTE = {"default":"#2f88c7","orange":"#f48a2a","purple":"#7a2c8d"}

done_items = [
    {"name":"ACC Template", "start":5, "end":11, "color":"orange"},
    {"name":"ACC Folder Sync", "start":12, "end":15},
    {"name":"Asset tracking on the cloud", "start":5, "end":15},
    {"name":"RVT Automations", "start":5, "end":52},
    {"name":"RVT Template", "start":20, "end":52, "color":"purple"},
    {"name":"Workstation ↔ Twinmotion Sync", "start":40, "end":46},
    {"name":"Team Management Automations", "start":47, "end":52},
    {"name":"ACC Cache", "start":49, "end":51},
]
doing_items = [
    {"name":"RVT Template (continuidad)", "start":29,"end":45,"color":"orange"},
    {"name":"Tilt-Up Wall Automation", "start":29,"end":34},
    {"name":"Plans Checklist by person", "start":34,"end":42},
    {"name":"Model Checker Automation", "start":41,"end":45},
    {"name":"AR App Promociones/Assets", "start":46,"end":52},
    {"name":"Revit Certified Professional", "start":29,"end":45},
    {"name":"Presupuesto Paramétrico", "start":29,"end":52},
]
next_items = [
    {"name":"Presupuesto Paramétrico (v2)", "start":1,"end":16,"color":"orange"},
    {"name":"Tablas Comparativas", "start":7,"end":24},
    {"name":"3D Printing", "start":1,"end":6},
    {"name":"Point Cloud", "start":1,"end":7},
    {"name":"Generative Design", "start":5,"end":14},
    {"name":"RVT Template v2", "start":7,"end":14},
    {"name":"Building Connect (In-House)", "start":16,"end":24},
    {"name":"Steel Ton Mgmt / Tekla", "start":1,"end":19},
]

df_done  = df_from_items(2025, done_items, PALETTE)
df_doing = df_from_items(2025, doing_items, PALETTE)
df_next  = df_from_items(2026, next_items, PALETTE)

# --------------------------- UI ---------------------------
top_cols = st.columns([3,2])
with top_cols[0]:
    view = st.segmented_control("", options=["✅ Hecho 2025","🚧 En curso 2025","🚀 Próximo 2026"], default="✅ Hecho 2025")
with top_cols[1]:
    show_weeks = st.toggle("Mostrar semanas S01–S52", value=True)

# Select dataframe
if "Hecho" in view:
    df = df_done
elif "En curso" in view:
    df = df_doing
else:
    df = df_next

# Filter projects
projects = st.multiselect("Filtrar proyectos", options=list(df["Proyecto"].unique()), default=list(df["Proyecto"].unique()))
df = df[df["Proyecto"].isin(projects)]

# Chart
fig = make_figure(df, show_weeks)
st.plotly_chart(fig, use_container_width=True, config={"displaylogo":False})
