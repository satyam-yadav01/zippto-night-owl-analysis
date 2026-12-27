from pathlib import Path
import os,urllib.error
import streamlit as st
import streamlit.components.v1 as components
from package_app import dashboard
from gemini_client import Budget,generate
st.set_page_config(page_title='Zippto | Night Owl',page_icon='🌙',layout='wide',initial_sidebar_state='collapsed')
st.markdown('<style>.stMainBlockContainer{padding:0!important;max-width:none!important}header[data-testid="stHeader"]{display:none}.stApp{background:#f3f5f9}</style>',unsafe_allow_html=True)
@st.cache_resource
def budget():
    return Budget()
def setting(name,default=''):
    try:return st.secrets.get(name,os.getenv(name,default))
    except FileNotFoundError:return os.getenv(name,default)
key=setting('GEMINI_API_KEY').strip()
if not key:
    components.html(dashboard(),height=1320,scrolling=True)
else:
    component=components.declare_component('ollie',path=str(Path(__file__).resolve().parent/'bridge'))
    reply=st.session_state.get('ollie_reply',{})
    request=st.session_state.get('zippto_ollie')
    if isinstance(request,dict) and isinstance(request.get('id'),str) and request['id']!=reply.get('id'):
        result={'id':request['id'][:80]}
        try:
            result['answer']=generate(key,setting('GEMINI_MODEL','gemini-3.5-flash'),request,budget())
        except urllib.error.HTTPError as e:
            result['error']='Gemini HTTP '+str(e.code)
        except Exception:
            result['error']='Gemini unavailable or response rejected'
        st.session_state.ollie_reply=result
    component(reply=st.session_state.get('ollie_reply',{}),key='zippto_ollie')
