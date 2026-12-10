import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import json,os,time,html,io
from pathlib import Path
import storage as db
from ai_tutor import ask
from model import train,predict,reference,evaluate,FEATURES
from core import detect_color
BASE=Path(__file__).parent
CAT=json.loads((BASE/'catalog.json').read_text()); COURSES=json.loads((BASE/'courses.json').read_text())
STAGES=['Зерттеу сұрағы','Гипотеза және жоспар','Прототип және әдіс','Дерек жинау','Талдау және сынақ','Қорытынды және қорғау']
GUIDE=['Өлшенетін сұрақ пен мәселені сипатта.','Гипотеза, тәуелсіз, тәуелді және бақылау айнымалыларын көрсет.','Жүйе сызбасы, құралдар, әдіс және қауіпсіздік шарттары.','Өлшемдер, бірліктер, қайталаулар және дерек көзі.','График, эталон, қате, шектеу және түсіндірме.','Сұраққа жауап, сандық дәлел, шектеу және келесі қадам.']
ROLES={'student':'Білім алушы','teacher':'Оқытушы','admin':'Әкімшілік'}
st.set_page_config(page_title='Smart STEM Lab | Academy',page_icon='🧪',layout='wide')
st.markdown("""<style>
.stApp{background:#f5f8fd;color:#17325b} [data-testid="stSidebar"]{background:#102b50;color:white} [data-testid="stSidebar"] *{color:inherit} [data-testid="stSidebar"] input{color:#17325b} [data-testid="stSidebar"] .stButton button{color:#17325b;background:#fff} [data-testid="stSidebar"] [data-baseweb="select"]{color:#17325b}
h1,h2,h3{color:#123568;letter-spacing:-.025em}.block-container{padding-top:2.5rem;max-width:1440px}.hero{background:linear-gradient(110deg,#123568,#2563eb);color:white;padding:34px;border-radius:22px;margin-bottom:24px}.hero h1{color:white;font-size:2.5rem;margin:0}.hero p{color:#e1eeff;font-size:1.05rem;max-width:800px}.eyebrow{color:#b9dbff;font-size:.8rem;letter-spacing:.12em;text-transform:uppercase}.stButton button{border-radius:10px;font-weight:600}.stMetric{background:white;border:1px solid #e0e8f5;padding:18px;border-radius:14px}.tile{border:1px solid #dfe7f4;background:#fff;padding:17px;border-radius:15px;min-height:145px}.tile h3{margin:7px 0;font-size:1.05rem}.tile small{color:#52719e}.tag{font-size:12px;font-weight:600;background:#e5eeff;padding:4px 9px;border-radius:20px;color:#1844a2}.foot{font-size:.8rem;color:#58708f}.stTabs [data-baseweb="tab-list"]{gap:10px}.stTabs [data-baseweb="tab"]{padding:10px}
</style>""",unsafe_allow_html=True)
def esc(x):return html.escape(str(x))
def hero(title,desc,eyebrow='SMART STEM ACADEMY  /  2026'):
    st.markdown(f'<div class="hero"><div class="eyebrow">{esc(eyebrow)}</div><h1>{esc(title)}</h1><p>{esc(desc)}</p></div>',unsafe_allow_html=True)
def tile(title,desc,tag='STEM'):
    st.markdown(f'<div class="tile"><span class="tag">{esc(tag)}</span><h3>{esc(title)}</h3><small>{esc(desc)}</small></div>',unsafe_allow_html=True)
try: db.init(); db.bootstrap_admin()
except Exception:
    st.error('Дерекқорға қосылу мүмкін емес. DATABASE_URL конфигурациясын әкімші тексеруі қажет.'); st.stop()
if 'email' not in st.session_state:st.session_state.email=None
from i18n import T, install
lang=st.sidebar.radio('Тіл / Язык',['Қазақша','Русский'],horizontal=True,key='language')
install(lang)
if lang=='Русский':
    from i18n import RU_PROJECTS,RU_COURSES
    CAT=[{**p,**RU_PROJECTS.get(p['id'],{})} for p in CAT]
    COURSES=RU_COURSES
    ROLES={k:T(v) for k,v in ROLES}
    STAGES=[T(v) for v in STAGES]; GUIDE=[T(v) for v in GUIDE]

def login_screen():
    left,right=st.columns([1.2,1],gap='large')
    with left:
        hero('Болашақты STEM арқылы жаса','Smart технологиялар, бағдарламалау, зерттеу және инженерлік жобалау — бір білім беру кеңістігінде.')
        c=st.columns(2)
        for col,num,label in zip(c,['50','30'],['STEM жоба','Оқу сабағы']):col.metric(label,num)
        for title,desc in [('🎓 Білім алушы','Жеке оқу маршруты, практика және жобалық портфолио.'),('👩‍🏫 Оқытушы','Топтар, тапсырмалар, зерттеу кезеңдерін тексеру.'),('🛡 Әкімшілік','Рөлдер, қолданушылар және оқу ортасын басқару.')]:
            tile(title,desc,'Жеке кабинет')
    with right:
        st.subheader('Қош келдіңіз!')
        t1,t2=st.tabs(['Кіру','Тіркелу'])
        with t1:
            with st.form('login'):
                e=st.text_input('Email / Gmail'); p=st.text_input('Құпиясөз',type='password'); go=st.form_submit_button('Платформаға кіру',type='primary',use_container_width=True)
            if go:
                a=db.authenticate(e,p)
                if not a:st.error('Email немесе құпиясөз дұрыс емес.')
                elif not a['active']:st.warning('Аккаунт әкімшінің растауын күтуде немесе өшірілген.')
                else:st.session_state.email=a['email'];st.rerun()
        with t2:
            role=st.selectbox('Рөл',list(ROLES),format_func=lambda x:ROLES[x])
            with st.form('signup'):
                e=st.text_input('Email',key='reg_email');n=st.text_input('Аты-жөні немесе оқу лақап аты');p=st.text_input('Құпиясөз (10+ таңба)',type='password',key='reg_pass')
                token=st.text_input('Иесінің бір реттік коды',type='password') if role=='admin' else ''
                consent=st.checkbox('Демо оқу ортасының дерек сақтау шарттарымен таныстым. Нақты жеке немесе құпия дерек енгізбеймін.')
                go=st.form_submit_button('Аккаунт ашу',type='primary',use_container_width=True)
            if go:
                if not consent:st.warning('Келісімді белгілеңіз.')
                else:
                    msg=db.signup(e,n,p,role,setup=token)
                    if msg=='ok':st.success('Тіркелдіңіз! Кіру бөліміне өтіңіз.' if role!='teacher' else 'Әкімші растағаннан кейін кіре аласыз.')
                    else:
                        if msg=='Бұл email бұрын тіркелген.':st.info(T('Бұл email бұрын тіркелген. Кіру бөлімінде бұрынғы құпиясөзді енгізіңіз.')); 
                        else:st.error(msg)
        st.caption('Email және құпиясөз арқылы кіру. Google OAuth және email растау әлі қосылмаған. Бұл зерттеу прототипі; нақты оқушының жеке деректерін пайдаланбаңыз.')
if not st.session_state.email:login_screen();st.stop()
a=db.account(st.session_state.email)
if not a or not a['active']:st.session_state.email=None;st.rerun()
email=a['email']; role=a['role']
st.sidebar.markdown('## 🧪 Smart STEM Lab')
st.sidebar.caption('ACADEMY · RESEARCH · INNOVATION')
st.sidebar.write(a['name']);st.sidebar.caption(ROLES[role]+' · '+(a['team'] or T('Топ бекітілмеген')))
pages=['Басты бет','Курстар','50 STEM жоба','Зерттеу күнделігі','Виртуалды зертханалар','CodeQuest STEM','Тесттер','Материалдар','ЖИ кеңесші','Портфолио','ML зерттеу']
if role in ('teacher','admin'):pages+=['Топтар және бақылау','Бағалау журналы']
if role=='admin':pages+=['Әкімшілік']
if st.session_state.get('jump') in pages:st.session_state.nav=st.session_state.pop('jump')
page=st.sidebar.radio('Оқу кеңістігі',pages,key='nav',format_func=T)
if st.sidebar.button('Шығу',use_container_width=True):
    saved_lang=st.session_state.get('language','Қазақша'); st.session_state.clear();st.session_state.language=saved_lang;st.rerun()
def jump(p):st.session_state.jump=p;st.rerun()
def ownwork():return db.query('SELECT * FROM works WHERE email=? ORDER BY project,stage',(email,))
def project(pid):return next(x for x in CAT if x['id']==int(pid))
def aid(section,context='',grading=False):
    with st.expander('✨ Осы бөлімнің ЖИ кеңесшісі'):
        q=st.text_area('Сұрақ немесе тексеруге арналған дәлел (жеке мәліметсіз)',key='ai_'+section,max_chars=2500)
        consent=st.checkbox('API қосылған болса, осы мәтінді Gemini-ге жіберуге келісемін.',key='consent_'+section)
        if st.button('Кеңес алу',key='ask_'+section):
            if not consent:st.warning('Алдымен келісімді белгілеңіз.')
            elif not q.strip():st.warning('Сұрақ жазыңыз.')
            else:
                with st.spinner('Талдау...'):response,online=ask(section,context,q,grading,lang)
                st.session_state['answer_'+section]=response
        if st.session_state.get('answer_'+section):st.markdown(st.session_state['answer_'+section])
        st.caption('ЖИ ұсынысы қорытынды баға емес. Мұғалім тексереді. API кілті болмаса офлайн әдістемелік кеңес.')
def work_rows():
    if role=='student':return ownwork()
    allowed={x['email'] for x in db.members(a)}
    return [r for r in db.query('SELECT * FROM works ORDER BY updated DESC') if r['email'] in allowed]
def safe_df(rows):st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
def add_material():
    with st.expander('＋ Материал / тапсырма / тест құру',expanded=False):
        kind=st.selectbox('Материал түрі',['lecture','assignment','test'],format_func=lambda x:{'lecture':'Лекция','assignment':'Тапсырма','test':'Тест'}[x])
        title=st.text_input('Атауы',max_chars=180)
        if kind=='test':
            count=st.number_input('Сұрақ саны',1,20,3)
            qs=[]
            for i in range(count):
                with st.container(border=True):
                    q=st.text_input(f'{i+1}. Сұрақ',key=f'newq{i}');opts=[st.text_input(f'{i+1}. Нұсқа {j+1}',key=f'newopt{i}_{j}') for j in range(3)];ans=st.radio('Дұрыс нұсқа',[0,1,2],format_func=lambda x:str(x+1),horizontal=True,key=f'newans{i}')
                    qs.append([q,opts,ans])
            body=json.dumps(qs,ensure_ascii=False)
        else:body=st.text_area('Мәтін (Markdown қолдайды)',height=220,max_chars=20000)
        group='';status='pending'
        if role=='admin':group=st.selectbox('Аудитория',['all']+[g['code'] for g in db.query('SELECT code FROM groups_v2')]);status='published'
        elif role=='teacher':
            gs=db.query('SELECT code FROM groups_v2 WHERE teacher=?',(email,));group=st.selectbox('Аудитория',['all']+[g['code'] for g in gs]);status='published'
        else:group=a['team']
        if st.button('Сақтау / жіберу',key='material_save'):
            valid=bool(title.strip() and body.strip())
            if kind=='test':valid=valid and all(q.strip() and all(o.strip() for o in opts) and len(set(opts))==3 for q,opts,i in qs)
            if not valid:st.warning('Атау мен барлық міндетті өрістерді толтырыңыз.')
            else:
                db.execute('INSERT INTO materials VALUES(?,?,?,?,?,?,?,?)',(db.uid(),email,group,kind,title,body,status,db.now()));st.success('Материал жарияланды.' if status=='published' else 'Материал мұғалімнің тексеруіне жіберілді.');st.rerun()
def quiz(title,questions,key,minutes=12):
    st.subheader(title)
    statekey='exam_'+key
    if statekey not in st.session_state:
        st.write(f'{len(questions)} сұрақ · {minutes} минут · автоматты тексеру')
        st.info('Камералық бақылау міндетті емес. Бет-әлпет, көз бағыты, эмоция немесе тұлға анықталмайды. Камера қолданылмаса балл кемімейді.')
        proctor=st.checkbox('Камерамен түсті карточка арқылы техникалық тексеруге келісемін.',key='pc_'+key)
        if st.button('Тестті бастау',type='primary',key='start_'+key):
            st.session_state[statekey]={'end':time.time()+minutes*60,'proctor':proctor,'check':'өткізілмеді','done':False};st.rerun()
        return
    exam=st.session_state[statekey]
    if exam['done']:
        st.metric('Нәтиже',f"{exam['score']}/{len(questions)}")
        if st.button('Қайта тапсыру',key='retry_'+key):del st.session_state[statekey];st.rerun()
        return
    remaining=max(0,int(exam['end']-time.time()))
    components.html(f'<div style="font:600 16px system-ui;color:#1844a2">Қалған уақыт: <span id="t"></span></div><script>let n={remaining};function tick(){{document.getElementById("t").textContent=Math.floor(n/60)+":"+String(n%60).padStart(2,"0");n=Math.max(0,n-1)}}tick();setInterval(tick,1000)</script>',height=34)
    if exam['proctor']:
        with st.expander('Камераның техникалық тексеруі'):
            st.write('Камераға жасыл карточка көрсетіңіз. Адамды түсірмеңіз. Сурет сақталмайды, тек техникалық тексеру нәтижесі жазылады.')
            f=st.camera_input('Жасыл карточка',key='cam_'+key)
            if f:
                try:
                    color,_=detect_color(io.BytesIO(f.getvalue()));exam['check']='карточка расталды' if color=='Жасыл' else 'қайта тексеру қажет';st.info(exam['check'])
                except Exception:exam['check']='камера қатесі'
    with st.form('quizform_'+key):
        answers=[st.radio(f'{i+1}. {q}',opts,index=None,key=f'qa_{key}_{i}') for i,(q,opts,c) in enumerate(questions)]
        submit=st.form_submit_button('Тестті аяқтау',type='primary')
    if submit or remaining<=0:
        expired=time.time()>exam['end'];score=0 if expired else sum(x==opts[c] for x,(q,opts,c) in zip(answers,questions))
        db.attempt(a,title,'test',score,len(questions),{'expired':expired,'camera_check':exam['check'],'answered':sum(x is not None for x in answers)})
        exam.update(done=True,score=score);st.rerun()
if page=='Басты бет':
    hero('Сәлем, '+a['name']+'!','Smart технологияларды зертте. Бағдарламала. STEM жобасын жасап, дәлелдермен қорға.')
    work=ownwork();attempts=db.query('SELECT * FROM attempts WHERE email=?',(email,))
    cols=st.columns(4)
    for c,n,label in zip(cols,[50,10,len({r['project'] for r in work}),len(attempts)],['STEM жобалар','Оқу курстары','Менің жобам','Тест нәтижелері']):c.metric(label,n)
    st.subheader('Оқу маршруты')
    for row in [[('📚 Теория және код','30 сабақ, 10 бағыт','Курстар'),('🚀 50 STEM жоба','IoT, ML, робот, экология, VR','50 STEM жоба'),('🧪 Виртуалды зертхана','Smart жүйелерді сынау','Виртуалды зертханалар')],[('🤖 CodeQuest STEM','Робот миссиялары және код','CodeQuest STEM'),('📝 Тест және практика','Таймер, автоматты тексеру','Тесттер'),('📊 Зерттеу портфолиосы','6 кезең, дәлелдер және мұғалім бағасы','Зерттеу күнделігі')]]:
        for c,(t,d,p) in zip(st.columns(3),row):
            with c:tile(t,d,'Оқу кеңістігі');st.button('Ашу →',key='home_'+p,on_click=lambda v=p:st.session_state.update(jump=v))
    aid('Басты бет','50 жоба, 10 курс. Қолданушыға оқу бағытын таңдауға көмектес.')
elif page=='Курстар':
    hero('Оқу академиясы','Теория → шағын тәжірибе → білімді тексеру.')
    cidx=st.selectbox('Курс бағыты',range(len(COURSES)),format_func=lambda i:COURSES[i]['title']);c=COURSES[cidx]
    st.subheader(c['title']);st.write(c['summary'])
    for i,(title,theory,practice) in enumerate(c['lessons']):
        with st.expander(f'{i+1:02d} · {title}',expanded=i==0):
            st.markdown(theory);st.info('Практика: '+practice)
            done=db.query('SELECT id FROM attempts WHERE email=? AND title=? AND kind=?',(email,c['title']+' / '+title,'lesson'))
            if done:st.success('Аяқталған')
            elif st.button('Сабақты аяқтадым',key=f'lesson{cidx}_{i}'):db.attempt(a,c['title']+' / '+title,'lesson',1,1,{});st.rerun()
    aid('Курс '+str(cidx),json.dumps(c,ensure_ascii=False))
elif page=='50 STEM жоба':
    st.info(T('PBL: мәселе → зерттеу сұрағы → тәжірибе → прототип → талдау → қорғау.'))
    hero('STEM жобалар каталогы','10 бағыт бойынша 50 зерттеу сценарийі. Әр жобаның сұрағы, құралдары, өлшемдері және нақты нәтижесі бар.')
    categories=['Барлығы']+list(dict.fromkeys(p['category'] for p in CAT))
    c1,c2,c3=st.columns([2,1,1]);search=c1.text_input('Жобаны іздеу');category=c2.selectbox('Бағыт',categories);level=c3.selectbox('Деңгей',['Барлығы','Бастапқы','Орта','Жоғары'])
    visible=[p for p in CAT if (category=='Барлығы' or p['category']==category) and (level=='Барлығы' or p['level']==level) and search.lower() in (' '.join(str(v) for v in p.values())).lower()]
    st.caption(f'{len(visible)} жоба табылды')
    for i in range(0,len(visible),3):
        for col,p in zip(st.columns(3),visible[i:i+3]):
            with col:
                tile(p['icon']+' '+p['title'],p['question'],f"№{p['id']:02d} · {p['level']}")
                with st.expander('Жоба паспорты'):
                    st.markdown('**Теория:** '+p['theory']);st.write('**Құралдар:** '+p['tools']);st.write('**Өлшем:** '+p['measure']);st.write('**Тәжірибе:** '+p['protocol']);st.write('**Нәтиже:** '+p['deliverable'])
                    if role=='student' and st.button('Жобаны таңдау',key=f"pick{p['id']}"):
                        if not db.query('SELECT id FROM works WHERE email=? AND project=?',(email,p['id'])):db.execute('INSERT INTO works VALUES(?,?,?,?,?,?,?,?,?)',(db.uid(),email,p['id'],0,'','draft','',-1,db.now()))
                        st.session_state.selected_project=p['id'];jump('Зерттеу күнделігі')
    aid('Каталог','Жобалар: '+', '.join(p['title'] for p in visible))
elif page=='Зерттеу күнделігі':
    st.info(T('PBL: мәселе → зерттеу сұрағы → тәжірибе → прототип → талдау → қорғау.'))
    hero('Зерттеу күнделігі','Алты кезең. Әр кезеңге нақты дәлел қосып, мұғалімге жібер.')
    rows=ownwork()
    if not rows:st.info('Каталогтан жобаны таңдаңыз.');st.button('Каталогқа өту',on_click=lambda:st.session_state.update(jump='50 STEM жоба'))
    else:
        ids=sorted({r['project'] for r in rows});selected=st.selectbox('Менің жобам',ids,index=ids.index(st.session_state.selected_project) if st.session_state.get('selected_project') in ids else 0,format_func=lambda i:project(i)['title']);p=project(selected)
        prs={r['stage']:r for r in rows if r['project']==selected};approved=sum(r['status']=='approved' for r in prs.values())
        st.progress(approved/6,text=f'Мұғалім растаған кезең: {approved}/6');st.write(p['question'])
        for i,stage in enumerate(STAGES):
            r=prs.get(i,{});status=r.get('status','draft');mark={'draft':'○','submitted':'◷','revision':'↻','approved':'✓'}[status]
            with st.expander(f'{mark} {i+1}. {stage} · '+{'draft':'Жоба','submitted':'Тексеруде','revision':'Түзету','approved':'Расталған'}[status],expanded=i==min(approved,5)):
                st.write(GUIDE[i]);st.caption(p['protocol'] if i in (2,3,4) else p['deliverable'])
                evidence=st.text_area('Дәлел, өлшемдер, сілтеме, түсіндірме',value=r.get('evidence',''),key=f'ev{selected}_{i}',height=140,max_chars=12000,disabled=status in ('submitted','approved'))
                if r.get('feedback'):st.info('Мұғалім: '+r['feedback'])
                if r.get('grade',-1)>=0:st.metric('Мұғалім бағасы',r['grade'])
                locked=i>0 and prs.get(i-1,{}).get('status')!='approved'
                if locked:st.caption('Алдыңғы кезеңді мұғалім растауы керек.')
                if st.button('Тексеруге жіберу',key=f'send{selected}_{i}',disabled=locked or status in ('submitted','approved')):
                    if len(evidence.strip())<20:st.warning('Кемінде 20 таңба нақты дәлел жазыңыз.')
                    else:
                        db.execute('INSERT INTO works VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(email,project,stage) DO UPDATE SET evidence=excluded.evidence,status=excluded.status,updated=excluded.updated',(db.uid(),email,selected,i,evidence,'submitted','',-1,db.now()));st.rerun()
        aid('Зерттеу '+str(selected),json.dumps(p,ensure_ascii=False),True)
elif page=='Виртуалды зертханалар':
    hero('Smart зертханалар','Модельді өзгертіп, гипотезаны сына. Нәтижелерді зерттеу күнделігіне енгіз.')
    tabs=st.tabs(['Arduino / Wokwi','Ақылды жылыжай','Жылы мектеп','Электр тізбегі','Ақылды үй','Computer Vision'])
    with tabs[0]:
        from electronics import lab
        lab(a,lang,db)

    with tabs[1]:
        @st.cache_resource
        def get_model():return train()
        model=get_model();m=st.slider('Ылғалдылық %',0,100,40);t=st.slider('Температура °C',15,40,32);p=predict(model,m,t);r=reference(m,t)
        x,y,z=st.columns(3);x.metric('ML шешімі','Қосу' if p else 'Өшіру');y.metric('Эталон','Қосу' if r else 'Өшіру');z.metric('Сәйкестік','Иә' if p==r else 'Жоқ');st.caption('Синтетикалық оқу алгоритмі; нақты агрономиялық норма емес.')
        if st.button('Өлшемді сақтау'):db.attempt(a,'Ақылды жылыжай','lab',int(p==r),1,{'moisture':m,'temperature':t,'prediction':p,'reference':r});st.success('Сақталды.')
    with tabs[2]:
        import math
        start=st.slider('Бастапқы температура °C',30,65,50);room=st.slider('Бөлме °C',15,28,22);k=st.select_slider('Оқшаулағыш моделі',options=['Жоқ','Қағаз','Мата'],value='Мата');rates={'Жоқ':.085,'Қағаз':.055,'Мата':.035}
        vals=[{'min':i,'Бақылау':room+(start-room)*math.exp(-.085*i),'Таңдалған':room+(start-room)*math.exp(-rates[k]*i)} for i in range(31)]
        st.line_chart(pd.DataFrame(vals).set_index('min'));st.caption('Ньютонның салқындау теңдеуінің оқу симуляциясы, өлшенген дерек емес.')
    with tabs[3]:
        u=st.slider('Кернеу В',1,12,5);res=st.slider('Кедергі Ом',10,1000,100);st.metric('Ток А',f'{u/res:.3f}');st.metric('Қуат Вт',f'{u*u/res:.3f}');st.write('I=U/R · P=UI')
    with tabs[4]:
        dark=st.checkbox('Қараңғы');motion=st.checkbox('Қозғалыс бар');st.metric('Шам','Қосулы' if dark and motion else 'Өшірулі');st.write('AND — екі шарт бірге орындалғанда.')
    with tabs[5]:
        st.write('Қызыл, жасыл немесе көк затты көрсет. Адамды түсірме. Сурет сақталмайды.')
        f=st.camera_input('Түсті карточка',key='labcv')
        if f:
            try:color,scores=detect_color(io.BytesIO(f.getvalue()));st.metric('Түс',color);st.bar_chart(pd.Series(scores))
            except Exception:st.error('Суретті оқу қатесі.')
    aid('Зертхана','Жылыжай, жылу, электр, үй, VR және HSV. Тәжірибе айнымалылары мен эталонды түсіндір.')
elif page=='CodeQuest STEM':
    hero('CodeQuest STEM City','Бағдарламалауды ойын, робот миссиясы және STEM практикасымен үйрен.')
    folder=BASE/'codequest';doc=(folder/'index.html').read_text();css=(folder/'styles.css').read_text();js=(folder/'app.js').read_text()
    doc=doc.replace('<link rel="stylesheet" href="styles.css" />','<style>'+css+'\n#teacherToggleBtn{display:none!important}</style>').replace('<script src="app.js"></script>','<script>'+js.replace("const STORAGE_KEY = 'codequest_stem_v2_state';","const STORAGE_KEY = 'codequest_"+__import__('hashlib').sha256(email.encode()).hexdigest()[:16]+"';")+'</script>')
    components.html(doc,height=1000,scrolling=True);st.caption('CodeQuestSTEM авторлық репозиторийінен кіріктірілген. Ойын прогресі браузерде, негізгі LMS бағалары бөлек сақталады. CodeQuest кеңесшісі офлайн режимде.')
    aid('CodeQuest','Робот командалары, циклдер, шарттар, Python, SQL және веб. Дайын жауап емес, қадамдық кеңес.')
elif page=='Тесттер':
    hero('Білімді бағалау','Курстық тесттер, оқытушының тапсырмалары және уақыт шектеуі.')
    opts=[(f'course{i}',c['title'],c['q']) for i,c in enumerate(COURSES)]
    for r in db.visible_materials(a):
        if r['kind']=='test' and r['status']=='published':
            try:opts.append((r['id'],r['title'],json.loads(r['body'])))
            except Exception:pass
    idx=st.selectbox('Тест таңдау',range(len(opts)),format_func=lambda i:opts[i][1]);key,title,questions=opts[idx];quiz(title,questions,key)
    if not any(k.startswith('exam_') and not v.get('done',False) for k,v in st.session_state.items() if isinstance(k,str) and isinstance(v,dict)):aid('Тестке дайындық','Жалпы тақырыпты қайталау, нақты тест жауабын берме.')
elif page=='Материалдар':
    hero('Оқу кітапханасы','Лекциялар, тапсырмалар, тесттер және білім алушының өз ұсыныстары.')
    add_material()
    for r in db.visible_materials(a):
        with st.expander(r['title']+' · '+r['kind']+' · '+r['status']):
            st.caption(r['created'][:10])
            if r['kind']!='test':st.markdown(r['body'])
            else:st.write('Тесттер бөлімінде жарияланған тестті орындауға болады.')
            if r['kind']=='assignment' and r['status']=='published' and role=='student':
                ans=st.text_area('Жауабыңыз',key='ans'+r['id'],max_chars=12000)
                if st.button('Жауап жіберу',key='sub'+r['id']):
                    if not ans.strip():st.warning('Жауап жазыңыз.')
                    else:db.execute('INSERT INTO submissions VALUES(?,?,?,?,?,?,?,?)',(db.uid(),email,r['id'],ans,'submitted',-1,'',db.now()));st.success('Жіберілді.')
            if role in ('teacher','admin') and r['status']=='pending' and (role=='admin' or r['team'] in {g['code'] for g in db.query('SELECT code FROM groups_v2 WHERE teacher=?',(email,))}):
                if st.button('Жариялауды растау',key='pub'+r['id']):db.execute("UPDATE materials SET status='published' WHERE id=?",(r['id'],));st.rerun()
    aid('Материалдар','Жаңа лекция құрылымы, тапсырма мақсаты, бағалау критерийі.')
elif page=='ЖИ кеңесші':
    hero('STEM AI Mentor','Зерттеу сұрағы, гипотеза, код, дерек және қорытынды бойынша жеке кеңес.')
    st.info('ЖИ алдын ала ұсыныс береді. Қорытынды баға мен педагогикалық шешімді мұғалім қабылдайды.')
    focus=st.selectbox('Кеңес бағыты',['Зерттеу жоспары','Python және алгоритм','Деректерді талдау','Инженерлік жобалау','Жоба рубрикасы'])
    aid('Mentor '+focus,focus,focus=='Жоба рубрикасы')
elif page=='Портфолио':
    with st.expander(T('Құпиясөзді өзгерту')):
        with st.form('change_pw'):
            old=st.text_input(T('Бұрынғы құпиясөз'),type='password'); new=st.text_input(T('Жаңа құпиясөз (12+ таңба)'),type='password'); ok=st.form_submit_button(T('Құпиясөзді сақтау'))
        if ok:
            if db.change_password(email,old,new):st.success(T('Құпиясөз жаңартылды.'))
            else:st.error(T('Құпиясөзді тексеріңіз.'))
    hero('Менің портфолиом','Сабақтар, тесттер, зертханалар және зерттеу дәлелдері.')
    attempts=db.query('SELECT title,kind,score,total,created FROM attempts WHERE email=? ORDER BY created DESC',(email,))
    works=ownwork();st.subheader('Оқу нәтижесі');safe_df(attempts);st.subheader('Зерттеу кезеңдері');safe_df([{**r,'project':project(r['project'])['title'],'stage':STAGES[r['stage']]} for r in works]);st.subheader('Тапсырма бағалары');safe_df(db.query('SELECT material,status,grade,feedback,created FROM submissions WHERE email=?',(email,)))
    st.download_button('Оқу нәтижелерін CSV жүктеу',pd.DataFrame(attempts).to_csv(index=False).encode('utf-8-sig'),'portfolio.csv','text/csv');aid('Портфолио','Дәлелдерді жүйелеу және келесі оқу қадамын ұсыну.')
elif page=='ML зерттеу':
    hero('Ғылыми зерттеу · ML','Шешім ағашы, тәуелсіз тексеру, үш демонстрациялық мысал және қате талдауы.')
    model=train();ev,metrics,cm=evaluate(model)
    for col,(k,v) in zip(st.columns(4),metrics.items()):col.metric(k,f'{v:.1%}')
    st.caption('Синтетикалық дерек. Бұл педагогикалық эксперимент нәтижесі емес.')
    safe_df(ev[~ev.correct].to_dict('records'));st.dataframe(pd.DataFrame(cm,index=['Эталон 0','Эталон 1'],columns=['Болжам 0','Болжам 1']))
    f=st.file_uploader('moisture, temperature CSV',type=['csv']);run=st.button('Үш үлгіні өңдеу')
    if run or f:
        try:
            d=pd.read_csv(f if f else BASE/'data/demo.csv');d[FEATURES]=d[FEATURES].apply(pd.to_numeric);assert 0<len(d)<=10000 and d.moisture.between(0,100).all() and d.temperature.between(15,40).all()
            d['prediction']=model.predict(d[FEATURES]);d['reference']=[reference(m,t) for m,t in zip(d.moisture,d.temperature)];d['match']=d.prediction==d.reference;st.dataframe(d)
        except Exception:st.error('CSV бағандары мен мәндерін тексеріңіз.')
    st.download_button('Үлгі дерек',(BASE/'data/demo.csv').read_bytes(),'demo.csv');st.download_button('Тексеру дерегі',ev.to_csv(index=False).encode(),'evaluation.csv')
    aid('ML зерттеу','Шешім ағашының тәуелсіз синтетикалық тексеруі; қате себептері және педагогикалық шектеулер.')
elif page=='Топтар және бақылау' and role in ('teacher','admin'):
    hero('Оқытушының жұмыс кеңістігі','Топтар, зерттеу кезеңдері және кері байланыс.')
    with st.expander('＋ Топ құру'):
        title=st.text_input('Топ атауы');teachers=[x for x in db.members(a) if x['role']=='teacher' and x['active']] if role=='admin' else [a]
        if teachers:
            te=st.selectbox('Оқытушы',teachers,format_func=lambda x:x['name'])
            if st.button('Топ құру') and title.strip():code=db.uid()[:8];db.execute('INSERT INTO groups_v2 VALUES(?,?,?,?)',(code,title,te['email'],db.now()));st.rerun()
    groups=db.query('SELECT * FROM groups_v2') if role=='admin' else db.query('SELECT * FROM groups_v2 WHERE teacher=?',(email,));safe_df(groups)
    if role=='admin' and groups:
        students=[x for x in db.members(a) if x['role']=='student']
        if students:
            s=st.selectbox('Білім алушыны бекіту',students,format_func=lambda x:x['email']);g=st.selectbox('Топ',groups,format_func=lambda x:x['title'])
            if st.button('Топқа қосу'):db.execute('UPDATE accounts SET team=? WHERE email=?',(g['code'],s['email']));st.rerun()
    st.subheader('Топ мүшелері');safe_df(db.members(a))
    rows=work_rows();st.subheader('Зерттеу кезеңдері')
    safe_df([{'email':r['email'],'project':project(r['project'])['title'],'stage':STAGES[r['stage']],'status':r['status'],'updated':r['updated']} for r in rows])
    pending=[r for r in rows if r['status']=='submitted']
    for r in pending:
        with st.expander(r['email']+' · '+project(r['project'])['title']+' · '+STAGES[r['stage']]):
            st.markdown(r['evidence']);grade=st.slider('Ұсынылған кезең бағасы',0,100,75,key='gr'+r['id']);feedback=st.text_area('Мұғалім пікірі',key='fb'+r['id'])
            c1,c2=st.columns(2)
            for col,status,label in [(c1,'approved','Растау'),(c2,'revision','Түзетуге жіберу')]:
                if col.button(label,key=status+r['id']):
                    if not feedback.strip():st.warning('Кері байланыс жазыңыз.')
                    elif db.allowed(a,r['email']):db.execute('UPDATE works SET status=?,grade=?,feedback=?,updated=? WHERE id=?',(status,grade,feedback,db.now(),r['id']));db.audit(email,'review',r['id']);st.rerun()
    aid('Топ бақылауы','Жобаның зерттеу кезеңдері мен бағалау рубрикасы. Жеке мәліметтерсіз дәлел мәтінін енгіз.',True)
elif page=='Бағалау журналы' and role in ('teacher','admin'):
    hero('Бағалау журналы','Автоматты тест нәтижелері және мұғалімнің қорытынды бағасы.')
    permitted={r['email'] for r in db.members(a)}
    attempts=[r for r in db.query('SELECT * FROM attempts ORDER BY created DESC') if r['email'] in permitted];safe_df(attempts)
    st.download_button('Тест нәтижелері CSV',pd.DataFrame(attempts).to_csv(index=False).encode('utf-8-sig'),'grades.csv')
    for r in [x for x in db.query('SELECT * FROM submissions ORDER BY created DESC') if x['email'] in permitted and x['status']=='submitted']:
        with st.expander(r['email']+' · тапсырма жауабы'):
            st.write(r['answer']);g=st.slider('Балл',0,100,70,key='subg'+r['id']);f=st.text_area('Кері байланыс',key='subf'+r['id'])
            if st.button('Бағалау',key='subgrade'+r['id']):
                if f.strip() and db.allowed(a,r['email']):db.execute("UPDATE submissions SET grade=?,feedback=?,status='graded' WHERE id=?",(g,f,r['id']));st.rerun()
    aid('Бағалау журналы','Тақырыптық қиындықтар, бағалау рубрикасы және педагогикалық әрекет. Жеке мәліметтер жіберме.',True)
elif page=='Әкімшілік' and role=='admin':
    hero('Әкімшілік панель','Рөлдер, оқытушыны растау, қолданушылар және жүйе күйі.')
    users=db.members(a);cols=st.columns(3)
    for c,r in zip(cols,ROLES):c.metric(ROLES[r],sum(u['role']==r for u in users))
    safe_df(users)
    for u in users:
        if u['email']==email:continue
        with st.expander(u['email']+' · '+ROLES[u['role']]):
            if st.button('Белсенді ету' if not u['active'] else 'Өшіру',key='active'+u['email']):db.execute('UPDATE accounts SET active=? WHERE email=?',(1-int(u['active']),u['email']));db.audit(email,'account_status',u['email']);st.rerun()
    st.subheader('Жүйе күйі');st.write('PostgreSQL' if db.DB else 'SQLite демо (сервер дискі уақытша)');st.write('Gemini API: '+('конфигурацияланған' if os.getenv('GEMINI_API_KEY') else 'қосылмаған'));st.write('50 жоба · 10 курс · 30 сабақ · 3 рөл')
    aid('Әкімшілік','Платформа оқу мазмұны мен рұқсаттарын басқару.')
st.markdown('<div class="foot">Smart STEM Lab · Сафина Диана · 7M01525 STEM · зерттеу прототипі</div>',unsafe_allow_html=True)
