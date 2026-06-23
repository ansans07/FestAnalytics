
# Fest Analytics Dashboard Pro

A polished SQL-powered analytics dashboard for college fest outreach and event management.

## Tech Stack
- MySQL
- SQL
- Python
- Pandas
- Streamlit
- Plotly

## Key Features
- Executive KPI dashboard
- Fest Health Score
- Outreach Funnel
- Action Alerts
- Event health cards with progress bars
- Revenue and registration trends
- City-wise and college-wise analytics
- Coordinator leaderboard
- Follow-up tracker
- Priority colleges to contact
- SQL Query Runner
- Dark dashboard theme

## How to Run

```bash
pip3 install -r requirements.txt
mysql -u root -p < sql/schema.sql
python src/load_data.py
streamlit run app.py
```

Enter in the sidebar:

```text
Host: localhost
User: root
Password: your MySQL password
Database: fest_analytics_db
```

## Resume Line

Built a SQL-powered Fest Analytics Dashboard using MySQL, Python, Pandas, Streamlit, and Plotly to track outreach performance, registrations, revenue, event health, coordinator conversion rates, and pending follow-ups through an interactive analytics dashboard.

## Interview Talking Points
- Designed relational tables with primary keys and foreign keys.
- Loaded CSV outreach data into MySQL using Python.
- Wrote SQL queries using joins, group by, aggregations, and conversion metrics.
- Built a multi-page dashboard with KPIs, charts, funnel analytics, and SQL query runner.
- Added actionable insights like low participation alerts, follow-up tracking, event health cards, and priority colleges.
