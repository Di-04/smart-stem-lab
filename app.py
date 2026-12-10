import os, io, json, urllib.request, re
from pathlib import Path
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from model import train,predict,reference,evaluate,FEATURES
from core import init,register,login,save,results,detect_color
from content import MODULES
BASE=Path(__file__).parent
st.set_page_config(page_title='Smart STEM Lab',page_icon='🧪',layout='wide')
st.markdown('<style>.stApp{background:linear-gradient(130deg,#f5faff,#fff 60%)}[data-testid="stSidebar"]{background:#e9f2ff}h1,h2,h3{color:#153b78}.stButton>button{border-radius:12px}.stMetric{background:white;border:1px solid #dce8f8;padding:14px;border-radius:14px}</style>',unsafe_allow_html=True)
def secret(k):
    try: return st.secrets.get(k,os.getenv(k,''))
    except Exception: return os.getenv(k,'')
init(secret('TEACHER_PASSWORD'))
@st.cache_resource
def get_model(): return train()
model=get_model()
if 'account' not in st.session_state: st.session_state.account=None
st.sidebar.title('🧪 Smart STEM Lab')
st.sidebar.caption('Сафина Диана · 7M01525 STEM')
account=st.session_state.account
if not account:
    with st.sidebar.expander('Аккаунтқа кіру / тіркелу',expanded=True):
        mode=st.radio('Әрекет',['Кіру','Тіркелу'],horizontal=True)
        with st.form('auth'):
            user=st.text_input('Логин (латын әріптері)'); pw=st.text_input('Құпиясөз',type='password'); ok=st.form_submit_button(mode)
        if ok:
            if mode=='Тіркелу':
                if register(user,pw): st.session_state.account=login(user,pw); st.rerun()
                else: st.error('Логин бос емес немесе талапқа сай емес. 3–32 таңба, құпиясөз 8–128 таңба.')
            else:
                a=login(user,pw)
                if a: st.session_state.account=a; st.rerun()
                else: st.error('Логин немесе құпиясөз қате.')
    st.sidebar.info('Қонақ режимі: зертхананы сынауға болады, нәтижелер сақталмайды.')
else:
    st.sidebar.success(f'{account[0]} · {account[1]}')
    if st.sidebar.button('Шығу'): st.session_state.account=None; st.session_state.pop('chat',None); st.rerun()
nav=['Басты бет','Теория','STEM жобалар','Виртуалды зертхана','3D / VR Lab','Тест','Computer Vision','ЖИ көмекші','Модельді тексеру','Жеке кабинет']
if account and account[1]=='teacher': nav.append('Оқытушы аналитикасы')
page=st.sidebar.radio('Бөлім',nav)
module=st.sidebar.selectbox('Оқу модулі',list(MODULES)); item=MODULES[module]
def store(kind,mod,score,total,detail=''):
    if account: save(account[0],kind,mod,score,total,detail); st.caption('Нәтиже жеке кабинетке сақталды.')
    else: st.caption('Қонақ режимі: нәтиже сақталған жоқ.')
def pump(x): return 'Қосулы' if x else 'Өшірулі'
def analyze(m,t,answer=None):
    p=predict(model,m,t); r=reference(m,t)
    a,b,c=st.columns(3); a.metric('Модель',pump(p)); b.metric('Эталон',pump(r)); c.metric('Салыстыру','Сәйкес' if p==r else 'Қате')
    st.write(f'Оқу шегі: {45 if t>=30 else 35}% · өлшенген ылғалдылық: {m}%')
    if p!=r: st.warning('Модель шекке жақын жағдайда қателесті. Эталонды қолданып, осы аймақтан қосымша дерек жинау қажет.')
    if answer is not None:
        correct=int(answer==r); st.success('Шешім дұрыс!') if correct else st.warning('Шекті қайта есептеп, осы тапсырманы қайтала.')
        store('Зертхана','Ақылды жылыжай',correct,1,f'Ылғал={m}, t={t}, шешім={answer}, ML={p}, эталон={r}')
if page=='Басты бет':
    st.title('Smart STEM Lab'); st.subheader('Smart технологияларды STEM жобалары арқылы оқыту')
    st.write('Теориядан инженерлік тәжірибеге: датчиктер, автоматтандыру, IoT, машиналық оқыту және компьютерлік көру.')
    a,b,c=st.columns(3); a.metric('Оқу модулі',len(MODULES)); b.metric('ML тексеру дерегі',100); c.metric('Оқу форматы','STEM')
    for name,data in MODULES.items():
        with st.expander(name): st.write(data['theory']); st.write('**Жоба:** '+data['project'])
    st.info('Прототип. Деректер синтетикалық; нақты оқу экспериментінің нәтижелері емес. Бүйірлік мәзірден бөлімді таңдаңыз.')
    st.caption('Демо: сервер қайта құрылғанда аккаунттар мен нәтижелер жойылуы мүмкін. Жеке деректерді енгізбеңіз.')
elif page=='Теория':
    st.title('📘 '+module); st.write(item['theory']); st.markdown('**Оқу нәтижесі:** Smart жүйенің кіріс деректерін, өңдеу алгоритмін және шығыс әрекетін түсіндіру.'); st.code('Датчик → Контроллер → Шешім → Атқарушы құрылғы',language=None)
    if st.button('Теорияны оқып аяқтадым'): store('Теория',module,1,1)
elif page=='STEM жобалар':
    st.title('🛠 '+module); st.write(item['project']); st.markdown('**STEM байланысы:** Science — құбылысты түсіндіру; Technology — датчик пен код; Engineering — жүйені жобалау; Mathematics — шек, өлшем және салыстыру.')
    with st.form('project_'+module):
        hypothesis=st.text_area('Болжам'); method=st.text_area('Тәжірибе жоспары және өлшеу'); conclusion=st.text_area('Нәтиже және қорытынды'); submit=st.form_submit_button('Жобаны сақтау')
    if submit:
        if all(x.strip() for x in (hypothesis,method,conclusion)):
            st.success('Жоба жазбасы қабылданды. Мазмұнды оқытушы бағалайды.'); store('Жоба',module,0,0,json.dumps({'Болжам':hypothesis,'Жоспар':method,'Қорытынды':conclusion},ensure_ascii=False))
        else: st.warning('Үш өрісті де толтыр.')
elif page=='Виртуалды зертхана':
    st.title('🌱 Ақылды жылыжай · симуляция'); st.write('Температура мен ылғалдылықты өзгертіп, сорғының күйін болжа. Модельдің жауабын эталонмен салыстыр.')
    with st.form('lab'):
        m=st.slider('Топырақ ылғалдылығы (%)',0,100,40); t=st.slider('Температура (°C)',15,40,32); ans=st.radio('Сенің шешімің',['Өшірулі','Қосулы'],horizontal=True); go=st.form_submit_button('Тәжірибені орындау')
    if go: analyze(m,t,int(ans=='Қосулы'))
    st.subheader('Ақылды үй · логикалық симуляция'); dark=st.checkbox('Қараңғы'); motion=st.checkbox('Қозғалыс бар'); st.metric('Шам күйі', 'Қосулы' if dark and motion else 'Өшірулі'); st.caption('Логикалық AND ережесі (ML емес).')
elif page=='3D / VR Lab':
    st.title('🥽 3D виртуалды жылыжай'); st.write('WASD және тышқан арқылы қозғалыс; сорғыны қолмен ауыстырып, жүйені зертте. Бұл бөлек визуалды симуляция, датчик өлшемдерімен автоматты синхрондалмайды.')
    components.html((BASE/'vr.html').read_text(encoding='utf-8'),height=470,scrolling=False)
    st.download_button('3D зертхананы бөлек HTML ретінде ашу',(BASE/'vr.html').read_bytes(),'vr.html','text/html'); st.caption('A-Frame CDN интернетті қажет етеді. Гарнитура режимі WebXR қолдайтын браузер мен HTTPS қажет етеді; гарнитурада тексерілген жоқ.')
elif page=='Тест':
    st.title('📝 Білімді тексеру · '+module)
    with st.form('quiz_'+module):
        answers=[st.radio(f'{i+1}. {q}',opts,index=None,key=f'{module}_{i}') for i,(q,opts,correct) in enumerate(item['questions'])]; go=st.form_submit_button('Тестті аяқтау')
    if go:
        if None in answers: st.warning('Барлық сұраққа жауап бер.')
        else:
            score=sum(a==opts[c] for a,(q,opts,c) in zip(answers,item['questions'])); st.metric('Ұпай',f'{score}/{len(answers)}'); store('Тест',module,score,len(answers))
            for a,(q,opts,c) in zip(answers,item['questions']): st.write(('✅' if a==opts[c] else '❌')+' '+q+' — '+opts[c])
elif page=='Computer Vision':
    st.title('📷 Визуалды білім тексеру'); st.write('Камераға адамды емес, бір түсті карточка немесе затты көрсет. Сурет сақталмайды; нәтиже ғана жазылады. Қызыл — тоқтау, жасыл — іске қосу, көк — су белгісі (осы оқу тапсырмасында).')
    task=st.selectbox('Тапсырма',['Сорғы іске қосылғанын көрсететін түс','Тоқтау белгісінің түсі','Су белгісінің түсі']); target={'Сорғы іске қосылғанын көрсететін түс':'Жасыл','Тоқтау белгісінің түсі':'Қызыл','Су белгісінің түсі':'Көк'}[task]
    source=st.radio('Дерек көзі',['Камера','Файл'],horizontal=True); f=st.camera_input('Карточканы кадр ортасына орналастыр') if source=='Камера' else st.file_uploader('PNG/JPG',type=['png','jpg','jpeg'])
    if f and st.button('Түсті тексеру'):
        try:
            color,scores=detect_color(io.BytesIO(f.getvalue())); st.metric('Анықталған түс',color); st.bar_chart(pd.Series(scores,name='Пиксель үлесі'))
            if color=='Белгісіз': st.warning('Түс сенімді анықталмады. Жарықты өзгертіп қайтала; балл қойылмайды.')
            else:
                ok=int(color==target); st.success('Дұрыс!') if ok else st.warning('Белгілердің мағынасын қайта қара.'); store('CV','Робототехника және Computer Vision',ok,1,color)
        except Exception: st.error('Суретті оқу мүмкін болмады.')
elif page=='ЖИ көмекші':
    st.title('🤖 STEM зерттеу кеңесшісі'); st.write('Көмекші дайын жауаптың орнына зерттеу қадамдарын ұсынады. Жеке мәліметтер енгізбе.')
    key=secret('GEMINI_API_KEY'); model_id=secret('GEMINI_MODEL'); enabled=bool(key and model_id and re.fullmatch(r'[A-Za-z0-9._-]+',model_id)); st.caption('Gemini API режимі' if enabled else 'Офлайн режим: тақырыптық әдістемелік кеңестер (генеративті ЖИ емес).')
    if 'chat' not in st.session_state: st.session_state.chat=[]
    for role,msg in st.session_state.chat:
        with st.chat_message(role): st.write(msg)
    if q:=st.chat_input('Сұрағыңды жаз'):
        st.session_state.chat.append(('user',q)); answer=''
        if enabled:
            try:
                payload={'system_instruction':{'parts':[{'text':'Сен қазақ тілінде STEM оқу көмекшісісің. Қауіпсіз тәжірибе, жетекші сұрақ және нақты кеңес ұсын. Дерек ойдан шығарма. Модуль: '+module+'; '+item['theory']}]},'contents':[{'parts':[{'text':q[:3000]}]}],'generationConfig':{'temperature':0.4,'maxOutputTokens':700}}
                req=urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/'+model_id+':generateContent',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','x-goog-api-key':key}); out=json.load(urllib.request.urlopen(req,timeout=25)); answer=''.join(p.get('text','') for p in out['candidates'][0]['content']['parts'] if not p.get('thought'))
            except Exception: answer='Gemini қолжетімсіз. Офлайн кеңес: '
        if not answer or answer.endswith('Офлайн кеңес: '):
            hint='Алдымен кіріс пен шығыс деректерін анықта. '+item['project']+' Қандай параметрді тұрақты ұстайсың? Нәтижені қандай өлшеммен дәлелдейсің?'; answer+=hint
        st.session_state.chat.append(('assistant',answer)); st.rerun()
elif page=='Модельді тексеру':
    st.title('📊 ML зерттеу · шешім ағашы'); st.write('Кіріс: ылғалдылық (%) және температура (°C). Шығыс: 0 — өшіру, 1 — қосу. Эталон: 30 °C және жоғарыда 45%, әйтпесе 35% шегі. Деректер синтетикалық.')
    ev,metrics,cm=evaluate(model); a,b,c,d=st.columns(4)
    for col,(k,v) in zip((a,b,c,d),metrics.items()): col.metric(k,f'{v:.1%}')
    st.caption(f'Оқыту: {len(pd.read_csv(BASE/"data/train.csv"))} бірегей жазба; тәуелсіз тест: {len(ev)} жазба. Бірдей кіріс жұптары жоқ.')
    st.dataframe(pd.DataFrame(cm,index=['Эталон 0','Эталон 1'],columns=['Болжам 0','Болжам 1']),use_container_width=True); st.write('Қате мысалдар:'); st.dataframe(ev[~ev.correct],use_container_width=True)
    st.bar_chart(pd.Series({'Дұрыс':int(ev.correct.sum()),'Қате':int((~ev.correct).sum())}))
    st.download_button('Үш мысал CSV',(BASE/'data/demo.csv').read_bytes(),'demo.csv','text/csv'); st.download_button('Тәуелсіз тексеру нәтижесі',ev.to_csv(index=False).encode(),'evaluation.csv','text/csv')
    f=st.file_uploader('CSV жүктеу: moisture, temperature; pump (міндетті емес)',type=['csv'])
    if st.button('Үш үлгіні өңдеу') or f:
        try:
            df=pd.read_csv(f if f else BASE/'data/demo.csv'); assert 0<len(df)<=10000; df[FEATURES]=df[FEATURES].apply(pd.to_numeric); assert df.moisture.between(0,100).all() and df.temperature.between(15,40).all(); df['prediction']=model.predict(df[FEATURES]); df['reference']=[reference(m,t) for m,t in zip(df.moisture,df.temperature)]; df['match']=df.prediction==df.reference; st.dataframe(df,use_container_width=True); st.download_button('Өңделген CSV',df.to_csv(index=False).encode(),'predictions.csv','text/csv')
        except Exception: st.error('CSV бағандарын, сандық мәндерін және диапазондарын тексеріңіз.')
    st.subheader('Жаңа мысал'); m=st.number_input('Ылғалдылық',0,100,42); t=st.number_input('Температура',15,40,31)
    if st.button('Болжау'): analyze(m,t)
elif page in ('Жеке кабинет','Оқытушы аналитикасы'):
    st.title(page)
    if not account: st.info('Нәтижені сақтау және қарау үшін тіркеліңіз.')
    else:
        teacher=page=='Оқытушы аналитикасы' and account[1]=='teacher'; df=pd.DataFrame(results(None if teacher else account[0]))
        if df.empty: st.info('Әзірге нәтиже жоқ.')
        else:
            scored=df[df.total>0].copy(); st.metric('Жазбалар',len(df)); st.dataframe(df,use_container_width=True)
            if not scored.empty:
                scored['percent']=100*scored.score/scored.total; st.bar_chart(scored.groupby('module').percent.mean()); st.caption('Орташа тапсырма пайызы; зерттеу әсерінің дәлелі емес.')
            st.download_button('Нәтижелер CSV',df.to_csv(index=False).encode('utf-8-sig'),'results.csv','text/csv')
