import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Data Warehouse — Résultats Académiques",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Power BI-inspired executive styling (matching PPTX navy palette)
st.markdown(
    """
    <style>
        .main { background-color: #F4F6F9; }
        .block-container { padding-top: 1.4rem; padding-bottom: 1.5rem; }
        .kpi-card {
            background: #FFFFFF;
            border-radius: 10px;
            padding: 14px 18px;
            border-left: 5px solid #1E3A5F;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06);
        }
        .kpi-label {
            font-size: 0.78rem;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 4px;
            font-weight: 600;
        }
        .kpi-value {
            font-size: 1.65rem;
            font-weight: 700;
            color: #0F172A;
            line-height: 1.15;
        }
        .kpi-sub {
            font-size: 0.75rem;
            color: #475569;
            margin-top: 3px;
        }
        .header-bar {
            background: linear-gradient(90deg, #1E3A5F 0%, #2B6CB0 100%);
            padding: 16px 22px;
            border-radius: 10px;
            color: #FFFFFF;
            margin-bottom: 16px;
        }
        .header-bar h1 {
            margin: 0;
            font-size: 1.45rem;
            font-weight: 700;
            color: #FFFFFF;
        }
        .header-bar p {
            margin: 4px 0 0 0;
            font-size: 0.88rem;
            color: #E2E8F0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    students = pd.read_csv("Dim_Student.csv")
    courses = pd.read_csv("Dim_Course.csv")
    dates = pd.read_csv("Dim_Date.csv")
    grades = pd.read_csv("Fact_Grades.csv")

    students["student_type"] = students["first_name"].apply(
        lambda x: "Synthétique (Unknown)" if str(x).strip().lower() == "unknown" else "API (Connu)"
    )

    df = (
        grades.merge(students, on="student_key", how="left")
        .merge(courses, on="course_key", how="left")
        .merge(dates, on="date_key", how="left")
    )
    return students, courses, dates, grades, df


students, courses, dates, grades, df = load_data()

# Sidebar OLAP Filters (Slice & Dice)
st.sidebar.markdown("## Filtres OLAP")
st.sidebar.caption("Slice & Dice sur le schéma en étoile")

semesters = sorted(df["semester"].dropna().unique().tolist())
sel_sem = st.sidebar.multiselect("Semestre", semesters, default=semesters)

quarters = sorted(df["quarter"].dropna().unique().tolist())
sel_q = st.sidebar.multiselect("Trimestre (2023)", quarters, default=quarters, format_func=lambda q: f"T{int(q)}")

all_depts = sorted(df["department"].dropna().unique().tolist())
sel_depts = st.sidebar.multiselect("Département", all_depts, default=all_depts)

student_filter = st.sidebar.radio(
    "Type d'étudiant (Intégrité)",
    ["Tous (145)", "API (Connus — 100)", "Synthétique ('Unknown' — 45)"],
    index=0,
)

# Apply filters
fdf = df[
    df["semester"].isin(sel_sem)
    & df["quarter"].isin(sel_q)
    & df["department"].isin(sel_depts)
].copy()

if student_filter.startswith("API"):
    fdf = fdf[fdf["student_type"] == "API (Connu)"]
elif student_filter.startswith("Synthétique"):
    fdf = fdf[fdf["student_type"] == "Synthétique (Unknown)"]

# Header
st.markdown(
    """
    <div class="header-bar">
        <h1>Data Warehouse — Analyse des résultats académiques</h1>
        <p>Schéma en étoile (Fact_Grades, Dim_Student, Dim_Course, Dim_Date) • Reporting OLAP interactif • Année 2023</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if fdf.empty:
    st.warning("Aucune donnée ne correspond aux filtres sélectionnés.")
    st.stop()

# KPI Row
avg_gpa = fdf["grade_point"].mean()
n_grades = len(fdf)
n_courses = fdf["course_key"].nunique()
n_students_active = fdf["student_key"].nunique()
n_unknown_active = fdf.loc[fdf["student_type"] == "Synthétique (Unknown)", "student_key"].nunique()
orphan_fks = int(
    df["student_id"].isna().sum() + df["course_id"].isna().sum() + df["full_date"].isna().sum()
)
integrity = 100.0 if orphan_fks == 0 else max(0.0, 100.0 * (1 - orphan_fks / len(df)))

k1, k2, k3, k4, k5 = st.columns(5)
kpis = [
    (k1, "Moyenne Générale", f"{avg_gpa:.2f} / 4.00", f"Sur {n_grades} note(s)", "#1E3A5F"),
    (k2, "Notes (Faits)", f"{n_grades}", f"Fact_Grades : {len(grades)} total", "#2B6CB0"),
    (k3, "Cours Actifs", f"{n_courses}", f"Dim_Course : {len(courses)} total", "#2F855A"),
    (
        k4,
        "Étudiants (Filtre)",
        f"{n_students_active}",
        f"{n_unknown_active} 'Unknown' • {len(students)} en DW",
        "#B7791F",
    ),
    (k5, "Intégrité Réf.", f"{integrity:.0f}%", f"{orphan_fks} FK orpheline", "#2F855A"),
]
for col, label, val, sub, color in kpis:
    with col:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-left-color: {color};">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{val}</div>
                <div class="kpi-sub">{sub}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.write("")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(
    ["Vue d'ensemble", "Explorateur OLAP", "Qualité & Schéma en Étoile", "Export Data Mart"]
)

with tab1:
    c1, c2 = st.columns([1.45, 1])

    with c1:
        monthly = (
            fdf.groupby(["month", "month_name"], as_index=False)
            .agg(moyenne=("grade_point", "mean"), n=("grade_id", "count"))
            .sort_values("month")
        )
        fig_m = go.Figure()
        fig_m.add_trace(
            go.Bar(
                x=monthly["month_name"],
                y=monthly["moyenne"],
                text=[f"{v:.2f}" for v in monthly["moyenne"]],
                textposition="outside",
                marker_color="#2B6CB0",
                customdata=monthly["n"],
                hovertemplate="<b>%{x}</b><br>Moyenne: %{y:.2f}<br>Notes (n): %{customdata}<extra></extra>",
                name="Moyenne",
            )
        )
        fig_m.add_trace(
            go.Scatter(
                x=monthly["month_name"],
                y=monthly["moyenne"],
                mode="lines+markers",
                line=dict(color="#1E3A5F", width=2),
                marker=dict(size=6),
                name="Tendance",
                hoverinfo="skip",
            )
        )
        fig_m.update_layout(
            title="Évolution mensuelle des résultats (2023)",
            yaxis_title="Moyenne (grade_point)",
            yaxis_range=[0, 3.2],
            height=360,
            margin=dict(t=45, b=20, l=20, r=20),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            showlegend=False,
        )
        st.plotly_chart(fig_m, use_container_width=True)

    with c2:
        sem_df = (
            fdf.groupby("semester", as_index=False)
            .agg(moyenne=("grade_point", "mean"), n=("grade_id", "count"))
            .sort_values("semester")
        )
        sem_df["label"] = sem_df.apply(
            lambda r: f"{r['moyenne']:.2f}\n(n={int(r['n'])})", axis=1
        )
        fig_s = px.bar(
            sem_df,
            x="semester",
            y="moyenne",
            text="label",
            color="semester",
            color_discrete_sequence=["#1E3A5F", "#3182CE", "#7FB3D5"],
            title="Comparaison par semestre",
        )
        fig_s.update_traces(
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Moyenne: %{y:.2f}<extra></extra>",
        )
        fig_s.update_layout(
            yaxis_title="Moyenne (grade_point)",
            yaxis_range=[0, 3.1],
            xaxis_title="Semestre",
            height=360,
            margin=dict(t=45, b=20, l=20, r=20),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            showlegend=False,
        )
        st.plotly_chart(fig_s, use_container_width=True)

    c3, c4 = st.columns([1.3, 1])

    with c3:
        metric_choice = st.radio(
            "Classement des départements (Top 10 en volume)",
            ["Moyenne (grade_point)", "Nombre de notes (n)"],
            horizontal=True,
        )
        dept_df = (
            fdf.groupby("department", as_index=False)
            .agg(moyenne=("grade_point", "mean"), n=("grade_id", "count"))
            .sort_values(["n", "moyenne"], ascending=[False, False])
            .head(10)
        )
        y_col = "moyenne" if metric_choice.startswith("Moyenne") else "n"
        dept_df = dept_df.sort_values(y_col, ascending=True)
        fig_d = px.bar(
            dept_df,
            x=y_col,
            y="department",
            orientation="h",
            text=[f"{v:.2f}" if y_col == "moyenne" else f"{int(v)}" for v in dept_df[y_col]],
            color_discrete_sequence=["#2F855A"],
            custom_data=["n", "moyenne"],
        )
        fig_d.update_traces(
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Moyenne: %{customdata[1]:.2f}<br>Notes (n): %{customdata[0]}<extra></extra>",
        )
        fig_d.update_layout(
            xaxis_title=metric_choice,
            yaxis_title="",
            height=360,
            margin=dict(t=15, b=20, l=20, r=20),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        st.plotly_chart(fig_d, use_container_width=True)

    with c4:
        fig_h = px.histogram(
            fdf,
            x="grade_point",
            nbins=12,
            color="student_type",
            color_discrete_map={
                "API (Connu)": "#1E3A5F",
                "Synthétique (Unknown)": "#D69E2E",
            },
            title="Distribution des notes (Connus vs Unknown)",
            labels={"grade_point": "Note (grade_point)", "count": "Effectif"},
        )
        fig_h.update_layout(
            height=390,
            margin=dict(t=45, b=20, l=20, r=20),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title=""),
        )
        st.plotly_chart(fig_h, use_container_width=True)

with tab2:
    st.subheader("Explorateur OLAP (Roll-up / Drill-down)")
    dims = st.multiselect(
        "Choisir les axes de regroupement :",
        ["quarter", "month_name", "semester", "department", "student_type"],
        default=["semester", "department"],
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
        st.dataframe(olap, use_container_width=True, hide_index=True)
    else:
        st.info("Sélectionnez au moins une dimension pour afficher la table OLAP.")

with tab3:
    st.subheader("Qualité des données & Schéma en Étoile")
    q1, q2 = st.columns(2)
    with q1:
        summary_df = pd.DataFrame(
            [
                ("Dim_Student", "Dimension", len(students), "student_key (100 API + 45 Unknown)"),
                ("Dim_Course", "Dimension", len(courses), "course_key (50 cours)"),
                ("Dim_Date", "Dimension", len(dates), "date_key (80 dates — 2023)"),
                ("Fact_Grades", "Faits", len(grades), "grade_id + 3 FK valides (0 orpheline)"),
            ],
            columns=["Table", "Type", "Lignes", "Clé / Note"],
        )
        st.dataframe(summary_df, use_container_width=True, hide_index=True)
    with q2:
        type_df = (
            df.groupby("student_type", as_index=False)
            .agg(nb_notes=("grade_id", "count"), moyenne=("grade_point", "mean"))
        )
        fig_p = px.pie(
            type_df,
            names="student_type",
            values="nb_notes",
            color="student_type",
            color_discrete_map={
                "API (Connu)": "#1E3A5F",
                "Synthétique (Unknown)": "#D69E2E",
            },
            title="Impact des 45 profils 'Unknown' sur Fact_Grades",
            hole=0.45,
        )
        fig_p.update_layout(height=280, margin=dict(t=40, b=10, l=10, r=10))
        st.plotly_chart(fig_p, use_container_width=True)

    st.info(
        "58 notes sur 100 référencent 45 student_id absents de /students (IDs 101 à 200). "
        "L'ajout de 45 membres synthétiques 'Unknown' dans Dim_Student préserve 100 % des faits "
        "sans inventer d'identités ni modifier l'API source."
    )

with tab4:
    st.subheader("Export du Data Mart filtré (DM_Academic)")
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
    st.dataframe(export_df, use_container_width=True, hide_index=True)
    csv_bytes = export_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Télécharger le CSV filtré (DM_Academic_filtered.csv)",
        data=csv_bytes,
        file_name="DM_Academic_filtered.csv",
        mime="text/csv",
    )