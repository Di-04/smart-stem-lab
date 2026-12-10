import streamlit as st
import json
from pathlib import Path
BASE=Path(__file__).parent
DATA=json.loads((BASE/'ru.json').read_text())
D=DATA['dict']; RU_PROJECTS={int(k):v for k,v in DATA['projects'].items()}; RU_COURSES=DATA['courses']
def T(x):
    if st.session_state.get('language')!='Русский': return x
    if isinstance(x,list): return [T(i) for i in x]
    if not isinstance(x,str): return x
    if x in D:return D[x]
    for k,v in D.items():
        if len(k)>=8 and k in x: x=x.replace(k,v)
    return x
def install(lang):
    # Translation is applied at rendering call sites; no global Streamlit mutation.
    return None
