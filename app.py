
import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Fest Analytics Pro", page_icon="🎪", layout="wide")

st.markdown("""
<style>
.main-title{font-size:2.4rem;font-weight:800;margin-bottom:.2rem}
.subtitle{color:#B8B8C7;font-size:1rem;margin-bottom:1.5rem}
.kpi-card{background:linear-gradient(135deg,#1E1E2F,#252545);padding:1.1rem;border-radius:18px;border:1px solid rgba(124,58,237,.35);box-shadow:0 8px 24px rgba(0,0,0,.25)}
.kpi-title{color:#B8B8C7;font-size:.85rem}
.kpi-value{font-size:1.75rem;font-weight:800;color:#FAFAFA}
.kpi-help{color:#8F8FA3;font-size:.78rem}
.alert-box{background:rgba(255,193,7,.12);border:1px solid rgba(255,193,7,.35);padding:.9rem;border-radius:14px;margin-bottom:.7rem}
.success-box{background:rgba(46,204,113,.12);border:1px solid rgba(46,204,113,.35);padding:.9rem;border-radius:14px;margin-bottom:.7rem}
.event-card{background:#1E1E2F;border-radius:16px;padding:1rem;border:1px solid rgba(255,255,255,.08);margin-bottom:.8rem}
.small-muted{color:#B8B8C7;font-size:.82rem}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🎪 Fest Analytics Pro")
    st.caption("SQL + Analytics + Dashboard")
    st.divider()
    st.subheader("Database Login")
    host = st.text_input("Host", "localhost")
    user = st.text_input("User", "root")
    password = st.text_input("password", type="password")
    database = st.text_input("Database", "fest_analytics_db")
    st.divider()
    page = st.radio("Navigation", [
        "🏠 Executive Dashboard",
        "🎓 College Analytics",
        "🎪 Event Analytics",
        "👥 Coordinator Analytics",
        "📌 Follow-up Tracker",
        "📈 Outreach Funnel",
        "⚡ SQL Query Runner"
    ])

@st.cache_data(ttl=60)
def run_query(query, host, user, password, database):
    conn = mysql.connector.connect(host=host, user=user, password=password, database=database)
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def safe_query(query):
    try:
        return run_query(query, host, user, password, database)
    except Exception as e:
        st.error(f"Database connection/query error: {e}")
        st.info("Check sidebar login details.")
        st.stop()

def money(x): return f"₹{int(x):,}"

def kpi_card(title, value, help_text=""):
    st.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-title">{title}</div>
      <div class="kpi-value">{value}</div>
      <div class="kpi-help">{help_text}</div>
    </div>
    """, unsafe_allow_html=True)

def header(title, cap=""):
    st.markdown(f"<div class='main-title'>{title}</div>", unsafe_allow_html=True)
    if cap: st.markdown(f"<div class='subtitle'>{cap}</div>", unsafe_allow_html=True)

if page == "🏠 Executive Dashboard":
    header("Executive Dashboard", "Outreach progress, revenue, event health, and action alerts.")

    kpi = safe_query("""
        SELECT
        (SELECT COUNT(*) FROM colleges) total_colleges,
        (SELECT COUNT(*) FROM colleges WHERE status!='Not Contacted') contacted_colleges,
        (SELECT COUNT(*) FROM colleges WHERE status='Registered') registered_colleges,
        (SELECT COUNT(*) FROM registrations) total_registrations,
        (SELECT COUNT(*) FROM registrations WHERE payment_status='Paid') paid_registrations,
        (SELECT COALESCE(SUM(e.fee),0) FROM registrations r JOIN events e ON r.event_id=e.event_id WHERE r.payment_status='Paid') total_revenue,
        (SELECT COUNT(*) FROM followups WHERE remarks IN ('Follow-up required','Waiting for reply')) pending_followups;
    """).iloc[0]

    contacted = int(kpi.contacted_colleges)
    registered = int(kpi.registered_colleges)
    conversion = (registered/contacted*100) if contacted else 0
    health = round(
        min(int(kpi.total_registrations)/700*35,35) +
        min(int(kpi.total_revenue)/200000*35,35) +
        min(conversion/40*20,20) +
        max(10-int(kpi.pending_followups)/20,0)
    )

    c1,c2,c3,c4,c5 = st.columns(5)
    with c1: kpi_card("Total Colleges", int(kpi.total_colleges), "Outreach DB")
    with c2: kpi_card("Registrations", int(kpi.total_registrations), "All events")
    with c3: kpi_card("Revenue", money(kpi.total_revenue), "Paid only")
    with c4: kpi_card("Conversion", f"{conversion:.1f}%", "Registered/contacted")
    with c5: kpi_card("Health Score", f"{health}/100", "Overall status")

    left,right = st.columns([2,1])
    with left:
        st.subheader("📈 Daily Registration Trend")
        trend = safe_query("SELECT registration_date, COUNT(*) registrations FROM registrations GROUP BY registration_date ORDER BY registration_date;")
        st.plotly_chart(px.line(trend, x="registration_date", y="registrations", markers=True), use_container_width=True)
    with right:
        st.subheader("🎯 Fest Health Gauge")
        fig = go.Figure(go.Indicator(mode="gauge+number", value=health, number={"suffix":"/100"},
            gauge={"axis":{"range":[0,100]}, "bar":{"color":"#7C3AED"},
                   "steps":[{"range":[0,40],"color":"#3B1D1D"},{"range":[40,75],"color":"#3B351D"},{"range":[75,100],"color":"#183B2A"}]}))
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("⚠ Action Alerts")
    low_events = safe_query("""
        SELECT e.event_name, COUNT(r.reg_id) registrations, e.capacity,
        ROUND(COUNT(r.reg_id)*100.0/e.capacity,2) fill_percentage
        FROM events e LEFT JOIN registrations r ON e.event_id=r.event_id
        GROUP BY e.event_id,e.event_name,e.capacity HAVING fill_percentage<50 ORDER BY fill_percentage;
    """)
    a1,a2,a3 = st.columns(3)
    with a1:
        st.markdown(f"<div class='alert-box'>⚠ <b>{len(low_events)} events</b> below 50% capacity.</div>" if len(low_events) else "<div class='success-box'>✅ Events have healthy registrations.</div>", unsafe_allow_html=True)
    with a2:
        st.markdown(f"<div class='alert-box'>📌 <b>{int(kpi.pending_followups)}</b> follow-ups pending.</div>" if int(kpi.pending_followups) else "<div class='success-box'>✅ No pending follow-ups.</div>", unsafe_allow_html=True)
    with a3:
        st.markdown("<div class='success-box'>✅ Dashboard is connected to MySQL.</div>", unsafe_allow_html=True)

    st.subheader("📊 Outreach Funnel")
    funnel = safe_query("SELECT status, COUNT(*) count FROM colleges GROUP BY status ORDER BY FIELD(status,'Not Contacted','Contacted','Interested','Registered','Not Interested');")
    st.plotly_chart(px.funnel(funnel, x="count", y="status"), use_container_width=True)

elif page == "🎓 College Analytics":
    header("College Analytics", "City, college type, and top colleges.")
    city = safe_query("SELECT c.city, COUNT(r.reg_id) registrations FROM colleges c LEFT JOIN registrations r ON c.college_id=r.college_id GROUP BY c.city ORDER BY registrations DESC;")
    c1,c2 = st.columns([1.4,1])
    with c1: st.plotly_chart(px.bar(city, x="city", y="registrations", text="registrations", title="City-wise Registrations"), use_container_width=True)
    with c2:
        ctype = safe_query("SELECT type, COUNT(*) colleges FROM colleges GROUP BY type;")
        st.plotly_chart(px.pie(ctype, names="type", values="colleges", hole=.45, title="College Type Distribution"), use_container_width=True)
    st.subheader("Top Participating Colleges")
    top = safe_query("""SELECT c.college_name,c.city,c.type,COUNT(r.reg_id) registrations
        FROM colleges c LEFT JOIN registrations r ON c.college_id=r.college_id
        GROUP BY c.college_id,c.college_name,c.city,c.type ORDER BY registrations DESC LIMIT 10;""")
    st.dataframe(top, use_container_width=True, hide_index=True)
    st.subheader("Colleges Needing Follow-up")
    follow = safe_query("SELECT college_name,city,contact_person,phone,status FROM colleges WHERE status IN ('Contacted','Interested') ORDER BY status,city;")
    st.dataframe(follow, use_container_width=True, hide_index=True)

elif page == "🎪 Event Analytics":
    header("Event Analytics", "Popularity, revenue, capacity fill, and event health cards.")
    event_data = safe_query("""
        SELECT e.event_name,e.category,e.fee,e.capacity,COUNT(r.reg_id) registrations,
        ROUND(COUNT(r.reg_id)*100.0/e.capacity,2) fill_percentage,
        COALESCE(SUM(CASE WHEN r.payment_status='Paid' THEN e.fee ELSE 0 END),0) revenue
        FROM events e LEFT JOIN registrations r ON e.event_id=r.event_id
        GROUP BY e.event_id,e.event_name,e.category,e.fee,e.capacity ORDER BY registrations DESC;
    """)
    c1,c2 = st.columns(2)
    with c1: st.plotly_chart(px.bar(event_data, x="event_name", y="registrations", color="category", text="registrations", title="Event Popularity"), use_container_width=True)
    with c2: st.plotly_chart(px.bar(event_data.sort_values("revenue", ascending=False), x="event_name", y="revenue", color="category", title="Revenue Per Event"), use_container_width=True)
    st.subheader("Event Health Cards")
    cols = st.columns(2)
    for i,row in event_data.iterrows():
        risk = "🟢 Healthy" if row.fill_percentage>=75 else ("🟡 Needs Push" if row.fill_percentage>=50 else "🔴 Low Participation Risk")
        with cols[i%2]:
            st.markdown(f"<div class='event-card'><h4>{row.event_name} <span class='small-muted'>({row.category})</span></h4><div class='small-muted'>Registrations: <b>{int(row.registrations)}</b> / {int(row.capacity)}</div><div class='small-muted'>Revenue: <b>{money(row.revenue)}</b> | {risk}</div></div>", unsafe_allow_html=True)
            st.progress(min(float(row.fill_percentage)/100,1.0))
    st.dataframe(event_data, use_container_width=True, hide_index=True)

elif page == "👥 Coordinator Analytics":
    header("Coordinator Analytics", "Leaderboard, calls, follow-ups, and conversion rate.")
    coord = safe_query("""
        SELECT co.name,co.calls_done,co.followups_done,COUNT(r.reg_id) registrations_converted,
        ROUND(COUNT(r.reg_id)*100.0/NULLIF(co.calls_done,0),2) conversion_rate
        FROM coordinators co LEFT JOIN registrations r ON co.coord_id=r.referral_coord
        GROUP BY co.coord_id,co.name,co.calls_done,co.followups_done ORDER BY registrations_converted DESC;
    """)
    c1,c2 = st.columns(2)
    with c1: st.plotly_chart(px.bar(coord,x="name",y="registrations_converted",text="registrations_converted",title="Registrations Converted"), use_container_width=True)
    with c2: st.plotly_chart(px.bar(coord.sort_values("conversion_rate",ascending=False),x="name",y="conversion_rate",text="conversion_rate",title="Conversion Rate"), use_container_width=True)
    coord["rank"] = coord["registrations_converted"].rank(method="dense", ascending=False).astype(int)
    st.dataframe(coord[["rank","name","calls_done","followups_done","registrations_converted","conversion_rate"]], use_container_width=True, hide_index=True)

elif page == "📌 Follow-up Tracker":
    header("Follow-up Tracker", "Pending follow-ups and response distribution.")
    pending = safe_query("""SELECT f.next_followup_date,c.college_name,c.city,co.name coordinator,f.response,f.remarks
        FROM followups f JOIN colleges c ON f.college_id=c.college_id JOIN coordinators co ON f.coord_id=co.coord_id
        WHERE f.remarks IN ('Follow-up required','Waiting for reply') ORDER BY f.next_followup_date;""")
    response = safe_query("SELECT response, COUNT(*) count FROM followups GROUP BY response ORDER BY count DESC;")
    c1,c2 = st.columns([1.3,1])
    with c1: st.dataframe(pending, use_container_width=True, hide_index=True)
    with c2: st.plotly_chart(px.pie(response,names="response",values="count",hole=.45,title="Response Summary"), use_container_width=True)

elif page == "📈 Outreach Funnel":
    header("Outreach Funnel", "Pipeline and priority colleges to contact.")
    funnel = safe_query("SELECT status,COUNT(*) count FROM colleges GROUP BY status ORDER BY FIELD(status,'Not Contacted','Contacted','Interested','Registered','Not Interested');")
    st.plotly_chart(px.funnel(funnel,x="count",y="status",title="College Outreach Conversion Funnel"), use_container_width=True)
    priority = safe_query("""
        SELECT c.college_name,c.city,c.status,COUNT(f.followup_id) followup_count,MAX(f.next_followup_date) latest_followup_date,
        CASE WHEN c.status='Interested' THEN 90 WHEN c.status='Contacted' THEN 70 WHEN c.status='Not Contacted' THEN 50 ELSE 30 END + COUNT(f.followup_id)*3 priority_score
        FROM colleges c LEFT JOIN followups f ON c.college_id=f.college_id
        WHERE c.status IN ('Interested','Contacted','Not Contacted')
        GROUP BY c.college_id,c.college_name,c.city,c.status ORDER BY priority_score DESC LIMIT 15;
    """)
    st.subheader("Priority Colleges to Contact Today")
    st.dataframe(priority, use_container_width=True, hide_index=True)

elif page == "⚡ SQL Query Runner":
    header("SQL Query Runner", "Run live SQL queries on your MySQL database.")
    samples = {
        "Show colleges":"SELECT * FROM colleges LIMIT 10;",
        "Top colleges":"SELECT c.college_name,c.city,COUNT(r.reg_id) registrations FROM registrations r JOIN colleges c ON r.college_id=c.college_id GROUP BY c.college_id,c.college_name,c.city ORDER BY registrations DESC LIMIT 10;",
        "Event revenue":"SELECT e.event_name,SUM(CASE WHEN r.payment_status='Paid' THEN e.fee ELSE 0 END) revenue FROM events e LEFT JOIN registrations r ON e.event_id=r.event_id GROUP BY e.event_id,e.event_name ORDER BY revenue DESC;",
        "Coordinator performance":"SELECT co.name,co.calls_done,COUNT(r.reg_id) registrations_converted,ROUND(COUNT(r.reg_id)*100.0/NULLIF(co.calls_done,0),2) conversion_rate FROM coordinators co LEFT JOIN registrations r ON co.coord_id=r.referral_coord GROUP BY co.coord_id,co.name,co.calls_done ORDER BY registrations_converted DESC;"
    }
    selected = st.selectbox("Choose a sample query", list(samples.keys()))
    query = st.text_area("SQL Query", samples[selected], height=220)
    if st.button("Run Query", type="primary"):
        result = safe_query(query)
        st.success(f"Query executed successfully. Rows returned: {len(result)}")
        st.dataframe(result, use_container_width=True, hide_index=True)
