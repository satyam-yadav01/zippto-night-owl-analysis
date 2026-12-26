"""Run with streamlit run stage5/app.py."""
import streamlit as st
from streamlit.components.v1 import html
from package_app import dashboard
st.set_page_config(page_title='Zippto | Night Owl',page_icon='🌙',layout='wide',initial_sidebar_state='collapsed')
st.markdown('<style>.stMainBlockContainer{padding:0!important;max-width:none!important}header[data-testid="stHeader"]{display:none}.stApp{background:#f3f5f9}</style>',unsafe_allow_html=True)
html(dashboard(),height=1320,scrolling=True)
