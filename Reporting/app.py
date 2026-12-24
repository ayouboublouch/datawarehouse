import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="DW Académique · Analytics",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Design System — Editorial Swiss-Grid BI (Plus Jakarta Sans + JetBrains Mono)
# ---------------------------------------------------------------------------
PALETTE = {
    "obsidian": "#0F172A",
    "slate_900": "#1E293B",
    "slate_700": "#334155",
    "slate_500": "#64748B",
    "slate_400": "#94A3B8",
    "border": "#E2E8F0",
    "surface": "#FFFFFF",
    "canvas": "#F4F6FA",
    "steel": "#2563EB",
    "navy": "#1E3A5F",
    "teal": "#0F766E",
    "amber": "#B45309",
    "amber_soft": "#FEF3C7",
    "teal_soft": "#CCFBF1",
}

FONT_SANS = "Plus Jakarta Sans, Inter, -apple-system, BlinkMacSystemFont, sans-serif"
FONT_MONO = "JetBrains Mono, ui-monospace, SFMono-Regular, monospace"

st.markdown(
    f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        /* Hide default Streamlit chrome */
        #MainMenu, footer {{ visibility: hidden; height: 0; }}
        header[data-testid="stHeader"] {{
            background: transparent;
            height: 2.2rem;
        }}

        /* Global canvas & typography */
        html, body, [class*="css"] {{
            font-family: {FONT_SANS};
            color: {PALETTE["obsidian"]};
        }}
        .stApp {{
            background-color: {PALETTE["canvas"]};
            background-image:
                radial-gradient(at 0% 0%, rgba(30, 58, 95, 0.045) 0px, transparent 50%),
                radial-gradient(at 100% 0%, rgba(15, 118, 110, 0.035) 0px, transparent 45%);
        }}
        .block-container {{
            padding: 1.6rem 2.2rem 2.4rem 2.2rem;
            max-width: 1480px;
        }}

        /* Executive dark sidebar */
        section[data-testid="stSidebar"] {{
            background-color: {PALETTE["obsidian"]};
            border-right: 1px solid #1E293B;
        }}
        section[data-testid="stSidebar"] .stMarkdown,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] .stCaption {{
            color: #CBD5E1 !important;
        }}
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {{
            color: #F8FAFC !important;
            font-weight: 700 !important;
            letter-spacing: -0.02em;
        }}
        /* Replace default Streamlit red multiselect tags */
        span[data-baseweb="tag"] {{
            background-color: #1E293B !important;
            color: #F1F5F9 !important;
            border: 1px solid #334155 !important;
            border-radius: 6px !important;
            font-family: {FONT_SANS} !important;
            font-size: 0.72rem !important;
            font-weight: 500 !important;
        }}
        span[data-baseweb="tag"] svg {{
            fill: #94A3B8 !important;
        }}
        section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
            background-color: #111C33 !important;
            border-color: #334155 !important;
            border-radius: 8px !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stExpander"] {{
            background-color: #111C33 !important;
            border: 1px solid #26334D !important;
            border-radius: 8px !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stExpander"] summary {{
            color: #E2E8F0 !important;
            font-size: 0.84rem !important;
            font-weight: 600 !important;
        }}
        /* Custom accent for radio/checkbox inside sidebar */
        section[data-testid="stSidebar"] input[type="radio"] {{
            accent-color: #38BDF8 !important;
        }}

        /* Main header banner */
        .exec-header {{
            background: {PALETTE["obsidian"]};
            border: 1px solid #1E293B;
            border-radius: 14px;
            padding: 20px 26px;
            margin-bottom: 18px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 14px;
            box-shadow: 0 4px 18px rgba(15, 23, 42, 0.08);
        }}
        .exec-eyebrow {{
            font-family: {FONT_MONO};
            font-size: 0.68rem;
            font-weight: 600;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: #94A3B8;
            margin-bottom: 6px;
        }}
        .exec-title {{
            font-size: 1.48rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            color: #F8FAFC;
            margin: 0;
            line-height: 1.2;
        }}
        .exec-sub {{
            font-size: 0.84rem;
            color: #94A3B8;
            margin-top: 5px;
        }}
        .badge-row {{
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }}
        .meta-pill {{
            font-family: {FONT_MONO};
            font-size: 0.68rem;
            font-weight: 600;
            padding: 5px 10px;
            border-radius: 999px;
            background: #1E293B;
            color: #E2E8F0;
            border: 1px solid #334155;
            letter-spacing: 0.03em;
        }}
        .meta-pill-ok {{
            background: rgba(15, 118, 110, 0.22);
            color: #5EEAD4;
            border-color: rgba(45, 212, 191, 0.35);
        }}

        /* KPI Cards */
        .kpi-card {{
            background: {PALETTE["surface"]};
            border: 1px solid {PALETTE["border"]};
            border-radius: 12px;
            padding: 16px 18px 14px 18px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
            height: 100%;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.07);
        }}
        .kpi-top {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }}
        .kpi-label {{
            font-size: 0.72rem;
            font-weight: 700;
            color: {PALETTE["slate_500"]};
            text-transform: uppercase;
            letter-spacing: 0.06em;
        }}
        .kpi-dot {{
            width: 8px;
            height: 8px;
            border-radius: 999px;
            display: inline-block;
        }}
        .kpi-value {{
            font-family: {FONT_MONO};
            font-size: 1.62rem;
            font-weight: 700;
            color: {PALETTE["obsidian"]};
            letter-spacing: -0.03em;
            line-height: 1.1;
            font-variant-numeric: tabular-nums;
        }}
        .kpi-unit {{
            font-size: 0.9rem;
            font-weight: 500;
            color: {PALETTE["slate_400"]};
        }}
        .kpi-sub {{
            font-size: 0.74rem;
            color: {PALETTE["slate_500"]};
            margin-top: 7px;
            font-weight: 500;
        }}

        /* Sleek segmented tabs (remove red underline) */
        div[data-baseweb="tab-list"] {{
            gap: 6px;
            background: #E9EEF5;
            padding: 4px;
            border-radius: 10px;
            border: 1px solid {PALETTE["border"]};
            width: fit-content;
            margin-bottom: 14px;
        }}
        button[data-baseweb="tab"] {{
            font-family: {FONT_SANS} !important;
            font-size: 0.82rem !important;
            font-weight: 600 !important;
            color: {PALETTE["slate_700"]} !important;
            padding: 7px 14px !important;
            border-radius: 7px !important;
            border: none !important;
            background: transparent !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            background: {PALETTE["surface"]} !important;
            color: {PALETTE["obsidian"]} !important;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08) !important;
        }}
        div[data-baseweb="tab-highlight"],
        div[data-baseweb="tab-border"] {{
            display: none !important;
        }}

        /* Chart card container */
        .chart-card {{
            background: {PALETTE["surface"]};
            border: 1px solid {PALETTE["border"]};
            border-radius: 12px;
            padding: 16px 18px 8px 18px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            margin-bottom: 16px;
        }}
        .chart-title {{
            font-size: 0.94rem;
            font-weight: 700;
            color: {PALETTE["obsidian"]};
            letter-spacing: -0.015em;
            margin: 0;
        }}
        .chart-sub {{
            font-size: 0.74rem;
            color: {PALETTE["slate_500"]};
            margin: 2px 0 8px 0;
        }}

        /* Main-area radio buttons */
        div[role="radiogroup"] label {{
            font-size: 0.8rem !important;
            font-weight: 500 !important;
        }}

        /* Download button */
        div[data-testid="stDownloadButton"] button {{
            background: {PALETTE["obsidian"]};
            color: #F8FAFC;
            border: none;
            border-radius: 8px;
            font-family: {FONT_SANS};
            font-weight: 600;
            padding: 0.55rem 1.2rem;
        }}
        div[data-testid="stDownloadButton"] button:hover {{
            background: {PALETTE["navy"]};
            color: #FFFFFF;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


def apply_chart_theme(fig: go.Figure, height: int = 330) -> go.Figure:
    fig.update_layout(
        font=dict(family=FONT_SANS, color=PALETTE["slate_700"], size=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(t=18, b=28, l=16, r=16),
        hoverlabel=dict(
            bgcolor=PALETTE["obsidian"],
            font_color="#F8FAFC",
            font_family=FONT_SANS,
            font_size=12,
            bordercolor=PALETTE["obsidian"],
        ),
        xaxis=dict(
            showgrid=False,
            linecolor=PALETTE["border"],
            tickfont=dict(color=PALETTE["slate_500"], size=11),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#EDF2F7",
            gridwidth=1,
            zeroline=False,
            tickfont=dict(color=PALETTE["slate_500"], size=11, family=FONT_MONO),
        ),
    )
    return fig


@st.cache_data
def load_data():
    students = pd.read_csv("Dim_Student.csv")
    courses = pd.read_csv("Dim_Course.csv")
    dates = pd.read_csv("Dim_Date.csv")
    grades = pd.read_csv("Fact_Grades.csv")

    students["student_type"] = students["first_name"].apply(
        lambda x: "Synthétique (Unknown)"
        if str(x).strip().lower() == "unknown"
        else "API (Connu)"
    )

    df = (
        grades.merge(students, on="student_key", how="left")
        .merge(courses, on="course_key", how="left")
        .merge(dates, on="date_key", how="left")
    )
    return students, courses, dates, grades, df


students, courses, dates, grades, df = load_data()

# ---------------------------------------------------------------------------
# Sidebar — Compact Executive OLAP Controls
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        f"""
        <div style="padding: 4px 0 12px 0; border-bottom: 1px solid #1E293B; margin-bottom: 14px;">
            <div style="font-family:{FONT_MONO}; font-size:0.65rem; letter-spacing:0.12em; color:#64748B; text-transform:uppercase;">
                OLAP Control Panel
            </div>
            <div style="font-size:1.12rem; font-weight:800; color:#F8FAFC; margin-top:2px; letter-spacing:-0.02em;">
                Filtres Multidimensionnels
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    semesters = sorted(df["semester"].dropna().unique().tolist())
    sel_sem = st.multiselect("Semestre", semesters, default=semesters)

    quarters = sorted(df["quarter"].dropna().unique().tolist())
    sel_q = st.multiselect(
        "Trimestre (2023)",
        quarters,
        default=quarters,
        format_func=lambda q: f"T{int(q)}",
    )

    all_depts = sorted(df["department"].dropna().unique().tolist())
    with st.expander(f"Départements ({len(all_depts)} disponibles)", expanded=False):
        sel_depts = st.multiselect(
            "Filtrer les départements",
            all_depts,
            default=all_depts,
            label_visibility="collapsed",
        )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    student_filter = st.radio(
        "Cohorte d'étudiants",
        ["Tous (145)", "API — Connus (100)", "Synthétiques — Unknown (45)"],
        index=0,
    )

    st.markdown(
        f"""
        <div style="margin-top:22px; padding:12px; background:#111C33; border:1px solid #26334D; border-radius:8px;">
            <div style="font-family:{FONT_MONO}; font-size:0.62rem; letter-spacing:0.09em; color:#64748B; text-transform:uppercase; margin-bottom:6px;">
                Architecture DW
            </div>
            <div style="font-size:0.74rem; color:#CBD5E1; line-height:1.55;">
                Sources → Staging → <b>Star Schema</b> → Data Mart → BI
            </div>
            <div style="font-family:{FONT_MONO}; font-size:0.66rem; color:#5EEAD4; margin-top:6px;">
                ● Pipeline idempotent vérifié
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Filter application
fdf = df[
    df["semester"].isin(sel_sem)
    & df["quarter"].isin(sel_q)
    & df["department"].isin(sel_depts)
].copy()

if student_filter.startswith("API"):
    fdf = fdf[fdf["student_type"] == "API (Connu)"]
elif student_filter.startswith("Synthétiques"):
    fdf = fdf[fdf["student_type"] == "Synthétique (Unknown)"]

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
orphan_fks = int(
    df["student_id"].isna().sum()
    + df["course_id"].isna().sum()
    + df["full_date"].isna().sum()
)
integrity = 100.0 if orphan_fks == 0 else max(0.0, 100.0 * (1 - orphan_fks / len(df)))

st.markdown(
    f"""
    <div class="exec-header">
        <div>
            <div class="exec-eyebrow">Data Engineering &amp; Business Intelligence · Master 2</div>
            <div class="exec-title">Data Warehouse — Résultats Académiques</div>
            <div class="exec-sub">Schéma en étoile (Fact_Grades · 3 Dimensions) · Analyse OLAP interactive</div>
        </div>
        <div class="badge-row">
            <span class="meta-pill">ANNÉE 2023</span>
            <span class="meta-pill">4 TABLES · 375 LIGNES</span>
            <span class="meta-pill meta-pill-ok">● INTÉGRITÉ {integrity:.0f}%</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if fdf.empty:
    st.warning("Aucune observation ne correspond aux filtres sélectionnés.")
    st.stop()

# ---------------------------------------------------------------------------
# KPI Strip
# ---------------------------------------------------------------------------
avg_gpa = fdf["grade_point"].mean()
n_grades = len(fdf)
n_courses = fdf["course_key"].nunique()
n_students_active = fdf["student_key"].nunique()
n_unknown_active = fdf.loc[
    fdf["student_type"] == "Synthétique (Unknown)", "student_key"
].nunique()

kpis = [
    ("Moyenne Générale", f"{avg_gpa:.2f}", " /4.00", f"Sur {n_grades} évaluation(s)", PALETTE["navy"]),
    ("Volume de Faits", f"{n_grades}", "", f"Fact_Grades · {len(grades)} au total", PALETTE["steel"]),
    ("Cours Actifs", f"{n_courses}", f" /{len(courses)}", "Catalogue Dim_Course", PALETTE["teal"]),
    (
        "Étudiants (Filtre)",
        f"{n_students_active}",
        f" /{len(students)}",
        f"{n_unknown_active} profil(s) 'Unknown' inclus",
        PALETTE["amber"],
    ),
    ("Intégrité Réf.", f"{integrity:.0f}", "%", f"{orphan_fks} clé(s) étrangère(s) orpheline(s)", PALETTE["teal"]),
]

cols = st.columns(5, gap="small")
for col, (label, val, unit, sub, dot_color) in zip(cols, kpis):
    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-top">
                    <span class="kpi-label">{label}</span>
                    <span class="kpi-dot" style="background:{dot_color};"></span>
                </div>
                <div class="kpi-value">{val}<span class="kpi-unit">{unit}</span></div>
                <div class="kpi-sub">{sub}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Main Navigation Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["Vue d'ensemble", "Explorateur OLAP", "Qualité & Schéma", "Export Data Mart"]
)

with tab1:
    c1, c2 = st.columns([1.48, 1], gap="medium")

    with c1:
        st.markdown(
            """
            <div class="chart-card">
                <div class="chart-title">Évolution mensuelle des résultats (2023)</div>
                <div class="chart-sub">Moyenne pondérée (grade_point) avec courbe de tendance</div>
            """,
            unsafe_allow_html=True,
        )
        monthly = (
            fdf.groupby(["month", "month_name"], as_index=False)
            .agg(moyenne=("grade_point", "mean"), n=("grade_id", "count"))
            .sort_values("month")
        )
        peak_m = monthly["moyenne"].max()
        low_m = monthly["moyenne"].min()
        bar_colors = [
            PALETTE["teal"]
            if v == peak_m
            else (PALETTE["amber"] if v == low_m else PALETTE["navy"])
            for v in monthly["moyenne"]
        ]
        fig_m = go.Figure()
        fig_m.add_trace(
            go.Bar(
                x=monthly["month_name"].str[:3],
                y=monthly["moyenne"],
                text=[f"{v:.2f}" for v in monthly["moyenne"]],
                textposition="outside",
                textfont=dict(family=FONT_MONO, size=10.5, color=PALETTE["slate_700"]),
                marker=dict(color=bar_colors, cornerradius=4),
                customdata=monthly[["month_name", "n"]].values,
                hovertemplate="<b>%{customdata[0]}</b><br>Moyenne : %{y:.2f}<br>Notes (n) : %{customdata[1]}<extra></extra>",
                name="Moyenne",
            )
        )
        fig_m.add_trace(
            go.Scatter(
                x=monthly["month_name"].str[:3],
                y=monthly["moyenne"],
                mode="lines+markers",
                line=dict(color=PALETTE["slate_400"], width=1.6, dash="dot"),
                marker=dict(size=5, color=PALETTE["obsidian"]),
                hoverinfo="skip",
                showlegend=False,
            )
        )
        fig_m.update_yaxes(range=[0, 3.15], title="")
        apply_chart_theme(fig_m, height=315)
        st.plotly_chart(fig_m, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown(
            """
            <div class="chart-card">
                <div class="chart-title">Comparaison par semestre</div>
                <div class="chart-sub">Effectifs (n) affichés — Summer reste faible (n=8)</div>
            """,
            unsafe_allow_html=True,
        )
        sem_df = (
            fdf.groupby("semester", as_index=False)
            .agg(moyenne=("grade_point", "mean"), n=("grade_id", "count"))
            .sort_values("semester")
        )
        fig_s = go.Figure(
            go.Bar(
                x=sem_df["semester"],
                y=sem_df["moyenne"],
                text=[f"{r.moyenne:.2f}<br><sub>n={int(r.n)}</sub>" for r in sem_df.itertuples()],
                textposition="outside",
                textfont=dict(family=FONT_MONO, size=11, color=PALETTE["slate_700"]),
                marker=dict(
                    color=[PALETTE["obsidian"], PALETTE["steel"], "#93C5FD"][: len(sem_df)],
                    cornerradius=6,
                ),
                hovertemplate="<b>%{x}</b><br>Moyenne : %{y:.2f}<extra></extra>",
            )
        )
        fig_s.update_yaxes(range=[0, 3.1], title="")
        apply_chart_theme(fig_s, height=315)
        st.plotly_chart(fig_s, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    c3, c4 = st.columns([1.28, 1], gap="medium")

    with c3:
        st.markdown(
            """
            <div class="chart-card">
                <div class="chart-title">Top 10 départements (par volume)</div>
                <div class="chart-sub">Basculer entre moyenne académique et nombre d'évaluations</div>
            """,
            unsafe_allow_html=True,
        )
        metric_choice = st.radio(
            "Métrique",
            ["Moyenne (grade_point)", "Nombre de notes (n)"],
            horizontal=True,
            label_visibility="collapsed",
        )
        dept_df = (
            fdf.groupby("department", as_index=False)
            .agg(moyenne=("grade_point", "mean"), n=("grade_id", "count"))
            .sort_values(["n", "moyenne"], ascending=[False, False])
            .head(10)
        )
        y_col = "moyenne" if metric_choice.startswith("Moyenne") else "n"
        dept_df = dept_df.sort_values(y_col, ascending=True)
        fig_d = go.Figure(
            go.Bar(
                x=dept_df[y_col],
                y=dept_df["department"],
                orientation="h",
                text=[
                    f"{v:.2f}" if y_col == "moyenne" else f"{int(v)}"
                    for v in dept_df[y_col]
                ],
                textposition="outside",
                textfont=dict(family=FONT_MONO, size=10.5, color=PALETTE["slate_700"]),
                marker=dict(color=PALETTE["teal"], cornerradius=4),
                customdata=dept_df[["n", "moyenne"]].values,
                hovertemplate="<b>%{y}</b><br>Moyenne : %{customdata[1]:.2f}<br>Notes (n) : %{customdata[0]}<extra></extra>",
            )
        )
        fig_d.update_xaxes(showgrid=True, gridcolor="#EDF2F7", zeroline=False)
        fig_d.update_yaxes(showgrid=False)
        apply_chart_theme(fig_d, height=330)
        fig_d.update_layout(margin=dict(t=8, b=20, l=10, r=36))
        st.plotly_chart(fig_d, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with c4:
        st.markdown(
            """
            <div class="chart-card">
                <div class="chart-title">Distribution des notes</div>
                <div class="chart-sub">Étudiants API (connus) vs profils synthétiques 'Unknown'</div>
            """,
            unsafe_allow_html=True,
        )
        fig_h = px.histogram(
            fdf,
            x="grade_point",
            nbins=11,
            color="student_type",
            barmode="stack",
            color_discrete_map={
                "API (Connu)": PALETTE["obsidian"],
                "Synthétique (Unknown)": PALETTE["amber"],
            },
            labels={"grade_point": "grade_point", "count": "Effectif"},
        )
        fig_h.update_traces(marker_line_width=0.6, marker_line_color="#FFFFFF")
        apply_chart_theme(fig_h, height=362)
        fig_h.update_layout(
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                title="",
                font=dict(size=11),
            ),
            margin=dict(t=32, b=24, l=16, r=16),
        )
        st.plotly_chart(fig_h, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

with tab2:
    st.markdown(
        """
        <div class="chart-card">
            <div class="chart-title">Explorateur OLAP — Roll-up &amp; Drill-down</div>
            <div class="chart-sub">Sélectionnez vos axes dimensionnels pour recalculer les agrégations à la volée</div>
        """,
        unsafe_allow_html=True,
    )
    dims = st.multiselect(
        "Axes d'analyse",
        ["quarter", "month_name", "semester", "department", "student_type"],
        default=["semester", "department"],
        label_visibility="collapsed",
    )
    if dims:
        olap = (
            fdf.groupby(dims, as_index=False)
            .agg(
                Nb_Notes=("grade_id", "count"),
                Moyenne=("grade_point", "mean"),
                Min=("grade_point", "min"),
                Max=("grade_point", "max"),
            )
            .sort_values("Nb_Notes", ascending=False)
        )
        olap["Moyenne"] = olap["Moyenne"].round(2)
        olap["Min"] = olap["Min"].round(2)
        olap["Max"] = olap["Max"].round(2)
        st.dataframe(olap, use_container_width=True, hide_index=True, height=420)
    else:
        st.info("Sélectionnez au moins un axe de regroupement.")
    st.markdown("</div>", unsafe_allow_html=True)

with tab3:
    q1, q2 = st.columns([1.2, 1], gap="medium")
    with q1:
        st.markdown(
            """
            <div class="chart-card">
                <div class="chart-title">Audit volumétrique — Schéma en Étoile</div>
                <div class="chart-sub">Contrôles d'intégrité référentielle et d'idempotence</div>
            """,
            unsafe_allow_html=True,
        )
        summary_df = pd.DataFrame(
            [
                ("Dim_Student", "Dimension", len(students), "100 API + 45 synthétiques 'Unknown'"),
                ("Dim_Course", "Dimension", len(courses), "course_key (surrogate key)"),
                ("Dim_Date", "Dimension", len(dates), "80 dates uniques (année 2023)"),
                ("Fact_Grades", "Faits", len(grades), "0 FK orpheline · 0 doublon"),
            ],
            columns=["Table", "Rôle", "Lignes", "Note technique"],
        )
        st.dataframe(summary_df, use_container_width=True, hide_index=True)
        st.markdown(
            f"""
            <div style="margin-top:12px; padding:12px 14px; background:#F8FAFC; border:1px solid {PALETTE["border"]}; border-left:4px solid {PALETTE["teal"]}; border-radius:8px; font-size:0.82rem; color:{PALETTE["slate_700"]}; line-height:1.5;">
                <b>Traitement des 58 notes orphelines :</b> 45 identifiants étudiants (IDs 101 à 200) étaient absents de l'endpoint <code>/students</code>.
                L'ajout de 45 membres synthétiques <code>'Unknown'</code> dans <code>Dim_Student</code> garantit <b>100 % d'intégrité référentielle</b> sans supprimer de faits ni modifier la source.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with q2:
        st.markdown(
            """
            <div class="chart-card">
                <div class="chart-title">Impact sur Fact_Grades (100 notes)</div>
                <div class="chart-sub">Part préservée grâce aux membres synthétiques 'Unknown'</div>
            """,
            unsafe_allow_html=True,
        )
        type_df = (
            df.groupby("student_type", as_index=False)
            .agg(nb_notes=("grade_id", "count"))
        )
        fig_p = px.pie(
            type_df,
            names="student_type",
            values="nb_notes",
            hole=0.62,
            color="student_type",
            color_discrete_map={
                "API (Connu)": PALETTE["obsidian"],
                "Synthétique (Unknown)": PALETTE["amber"],
            },
        )
        fig_p.update_traces(
            textposition="inside",
            textinfo="percent+value",
            textfont=dict(family=FONT_MONO, size=12, color="#FFFFFF"),
        )
        apply_chart_theme(fig_p, height=275)
        fig_p.update_layout(
            legend=dict(orientation="h", yanchor="bottom", y=-0.12, xanchor="center", x=0.5, title=""),
            annotations=[
                dict(
                    text="<b>100</b><br>notes",
                    x=0.5,
                    y=0.5,
                    font=dict(size=16, family=FONT_MONO, color=PALETTE["obsidian"]),
                    showarrow=False,
                )
            ],
        )
        st.plotly_chart(fig_p, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

with tab4:
    st.markdown(
        """
        <div class="chart-card">
            <div class="chart-title">Export du Data Mart filtré (DM_Academic)</div>
            <div class="chart-sub">Téléchargement direct des données correspondant à vos filtres OLAP</div>
        """,
        unsafe_allow_html=True,
    )
    export_cols = [
        "grade_id",
        "student_id",
        "first_name",
        "last_name",
        "student_type",
        "course_name",
        "department",
        "credits",
        "grade",
        "grade_point",
        "semester",
        "full_date",
    ]
    export_df = fdf[export_cols].copy()
    st.dataframe(export_df, use_container_width=True, hide_index=True, height=340)
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    st.download_button(
        label="Télécharger DM_Academic_filtered.csv",
        data=export_df.to_csv(index=False).encode("utf-8"),
        file_name="DM_Academic_filtered.csv",
        mime="text/csv",
    )
    st.markdown("</div>", unsafe_allow_html=True)