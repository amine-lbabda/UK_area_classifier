import streamlit as st

st.set_page_config(layout="wide")

st.title("Welcome to UK area portal !")

overview = st.Page(
    "pages/prediction.py", title="Prediction", icon=":material/analytics:"
)
dashboard = st.Page(
    "pages/dashboard.py", title="dashboard", icon=":material/analytics:"
)
pg = st.navigation([overview, dashboard])

pg.run()
