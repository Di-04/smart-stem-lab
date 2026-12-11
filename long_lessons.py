import json
from pathlib import Path
import streamlit as st
LECTURES=json.loads((Path(__file__).parent/'lectures.json').read_text(encoding='utf-8'))
def render_lecture(i,lang):
    ru=lang=='Русский'
    x=LECTURES[i]
    body=x['ru' if ru else 'kk']
    st.markdown('### '+('Развёрнутая лекция' if ru else 'Кеңейтілген дәріс'))
    st.caption('Авторский учебный конспект · теория, расчёты, примеры, PBL и источники' if ru else 'Авторлық оқу конспектісі · теория, есептеу, мысал, PBL және дереккөздер')
    st.markdown(body)
    st.markdown('**Для дальнейшего изучения:**' if ru else '**Қосымша оқу:**')
    for name,url in x['sources']:
        st.markdown(f'- [{name}]({url})')
    doc=body+'\n\n'+'\n'.join(f'{n}: {u}' for n,u in x['sources'])
    st.download_button('Скачать конспект (Markdown)' if ru else 'Конспектіні жүктеу (Markdown)',doc.encode('utf-8'),f'lecture_{i+1}_{"ru" if ru else "kk"}.md',mime='text/markdown',key=f'lecture_download_{i}')
    st.divider()
    st.markdown('### '+('Уроки и задания курса' if ru else 'Курс сабақтары мен тапсырмалары'))
