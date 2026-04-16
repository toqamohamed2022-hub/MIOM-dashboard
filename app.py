import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="MIOM Dashboard", layout="wide")

# ===================== THEME =====================
st.markdown("""
<style>

/* ===== DARK BACKGROUND ===== */
.stApp {
    background: linear-gradient(135deg,
        #050b1a 0%,
        #0b1f3a 35%,
        #4c1d95 70%,
        #0f766e 100%
    );
}

/* ===== GLOBAL FONT ===== */
html, body, [class*="css"] {
    font-family: "Times New Roman", serif;
}

/* ===== MAIN TITLE ===== */
.main-title {
    text-align: center;
    font-size: 48px;
    font-weight: 900;
    color: white;
    margin-bottom: 20px;
    letter-spacing: 2px;
}

/* ===== HEADINGS ===== */
h1, h2, h3 {
    color: #ffffff !important;
    font-weight: 800;
}

/* ===== KPI (TEXT ENLARGED ONLY) ===== */
.kpi {
    background: linear-gradient(135deg,
        #1e3a8a,
        #4f46e5,
        #7c3aed,
        #14b8a6
    );
    padding: 18px 10px;
    border-radius: 18px;
    color: white;
    text-align: center;
    box-shadow: 0 12px 30px rgba(0,0,0,0.35);
}

/* ICON BIG */
.kpi span {
    font-size: 55px;
    display: block;
    margin-bottom: 5px;
}

/* NUMBER VERY BIG */
.kpi h2 {
    font-size: 88px;
    margin: 0;
    font-weight: 900;
    line-height: 1;
}

/* TEXT BIGGER */
.kpi p {
    font-size: 26px;
    font-weight: 800;
    margin-top: 5px;
}

/* ===== CHARTS ===== */
div[data-testid="stPlotlyChart"] {
    background: #e0f7fa;
    border-radius: 22px;
    padding: 15px;
    box-shadow: 0px 15px 40px rgba(0,0,0,0.25);
}

/* ===== FOOTER BIGGER ===== */
.footer {
    text-align: center;
    font-size: 16px;
    color: rgba(255,255,255,0.85);
    font-family: "Times New Roman", serif;
    padding: 25px;
    font-weight: 600;
    letter-spacing: 0.5px;
}

</style>
""", unsafe_allow_html=True)

# ===================== TITLE =====================
st.markdown("<div class='main-title'>MIOM DASHBOARD</div>", unsafe_allow_html=True)

# ===================== LOAD DATA =====================
df = pd.read_excel("miom.xlsx")

# ===================== CLEAN =====================
excluded_keywords = [
    "timestamp", "email", "phone", "رقم الهاتف", "الاسم",
    "parent", "campus", "medical", "برجاء", "Please specify"
]

df = df.drop(columns=[
    col for col in df.columns
    if any(k in col.lower() for k in excluded_keywords)
])

# ===================== AUTO DETECT =====================
faculty_col = [c for c in df.columns if "faculty" in c.lower() or "الكلية" in c]
year_col = [c for c in df.columns if "year" in c.lower() or "الفرقة" in c]
gender_col = [c for c in df.columns if "gender" in c.lower() or "النوع" in c]
nat_col = [c for c in df.columns if "nationality" in c.lower() or "الجنسية" in c]
dis_col = [c for c in df.columns if "special" in c.lower() or "disabilities" in c.lower()]
team_col = [c for c in df.columns if "team" in c.lower() or "committee" in c.lower()]
dept_col = [c for c in df.columns if "department" in c.lower() or "قسم" in c]
first_time_col = [c for c in df.columns if "miom" in c.lower() or "joined" in c.lower()]

# ===================== FILTERS =====================
st.sidebar.header("🎛 Filters")

filtered_df = df.copy()

if faculty_col:
    f = st.sidebar.multiselect("Faculty", df[faculty_col[0]].dropna().unique())
    if f:
        filtered_df = filtered_df[filtered_df[faculty_col[0]].isin(f)]

if year_col:
    y = st.sidebar.multiselect("Academic Year", df[year_col[0]].dropna().unique())
    if y:
        filtered_df = filtered_df[filtered_df[year_col[0]].isin(y)]

# ===================== KPIs =====================
faculty_count = filtered_df[faculty_col[0]].nunique() if faculty_col else 0

if first_time_col:
    col = filtered_df[first_time_col[0]].astype(str).str.lower()
    new_answer = "لا، هذه مشاركتي الأولى - no, it's my first time"
    new_ratio = round((col == new_answer.lower()).sum() / len(col) * 100, 1) if len(col) > 0 else 0
else:
    new_ratio = 0

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="kpi">
        <span>👥</span>
        <h2>{len(filtered_df)}</h2>
        <p>Total Members</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi">
        <span>🎓</span>
        <h2>{faculty_count}</h2>
        <p>Faculties</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi">
        <span>🆕</span>
        <h2>{new_ratio}%</h2>
        <p>New Participants</p>
    </div>
    """, unsafe_allow_html=True)

# ===================== COLORS =====================
palette = [
    "#1e3a8a",
    "#4f46e5",
    "#7c3aed",
    "#06b6d4",
    "#14b8a6",
    "#f59e0b",
    "#ef4444"
]

# ===================== PIE =====================
def plot_pie(data, title):
    counts = data.value_counts()

    fig = px.pie(
        values=counts.values,
        names=counts.index,
        hole=0.6,
        color_discrete_sequence=palette
    )

    fig.update_traces(
        textinfo="label+percent",
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Percent: %{percent}<extra></extra>",
        marker=dict(line=dict(color="white", width=2))
    )

    fig.update_layout(
        title=dict(text=title, y=0.95, x=0.5),
        margin=dict(t=60, b=20),
        font=dict(family="Times New Roman", size=14),
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

# ===================== BAR =====================
def plot_bar(data, title):
    counts = data.value_counts()
    percent = (counts / counts.sum() * 100).round(1)

    fig = px.bar(
        x=counts.index,
        y=percent,
        text=[f"{p}%" for p in percent],
        color=counts.index,
        color_discrete_sequence=palette
    )

    fig.update_traces(
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Count: %{customdata[0]}<br>Percent: %{y:.1f}%<extra></extra>",
        customdata=[[c] for c in counts.values]
    )

    fig.update_layout(
        title=title,
        yaxis_title="Percentage (%)",
        font=dict(family="Times New Roman", size=14)
    )

    st.plotly_chart(fig, use_container_width=True)

# ===================== DEMOGRAPHICS =====================
st.markdown("### 📊 Key Demographics")

col1, col2, col3 = st.columns(3)

with col1:
    if gender_col:
        st.markdown("### 👥 Gender")
        plot_pie(filtered_df[gender_col[0]], "Gender Distribution")

with col2:
    if nat_col:
        st.markdown("### 🌍 Nationality")
        plot_pie(filtered_df[nat_col[0]], "Nationality Distribution")

with col3:
    if dis_col:
        st.markdown("### ♿ Special Needs")
        plot_pie(filtered_df[dis_col[0]], "Special Needs Distribution")

# ===================== SECTIONS =====================
st.markdown("---")

if faculty_col:
    st.markdown("### 🎓 Faculty Distribution")
    plot_bar(filtered_df[faculty_col[0]], "Faculty Distribution")

st.markdown("---")

if year_col:
    st.markdown("### 🎓 Academic Year Distribution")
    plot_bar(filtered_df[year_col[0]], "Academic Year Distribution")

st.markdown("---")

if dept_col:
    st.markdown("### 🏢 Department Distribution")
    plot_pie(filtered_df[dept_col[0]], "Department Distribution")

st.markdown("---")

if team_col:
    st.markdown("### 👥 Committees Distribution")
    plot_bar(filtered_df[team_col[0]], "Committees Distribution")

# ===================== FOOTER =====================
st.markdown("""
<div class="footer">
This dashboard was developed by the MIOM Human Resources Team.
</div>
""", unsafe_allow_html=True)