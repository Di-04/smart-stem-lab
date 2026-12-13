import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import json,os,time,html,io
from pathlib import Path
import storage as db
from ai_tutor import ask, check_api
import email_verify as ev
import google_auth as ga
import secrets
from model import train,predict,reference,evaluate,FEATURES
from core import detect_color
BASE=Path(__file__).parent
CAT=json.loads((BASE/'catalog.json').read_text(encoding='utf-8')); COURSES=json.loads((BASE/'courses.json').read_text(encoding='utf-8')); COURSES_KK=COURSES
STAGES=['Зерттеу сұрағы','Гипотеза және жоспар','Прототип және әдіс','Дерек жинау','Талдау және сынақ','Қорытынды және қорғау']
GUIDE=['Өлшенетін сұрақ пен мәселені сипатта.','Гипотеза, тәуелсіз, тәуелді және бақылау айнымалыларын көрсет.','Жүйе сызбасы, құралдар, әдіс және қауіпсіздік шарттары.','Өлшемдер, бірліктер, қайталаулар және дерек көзі.','График, эталон, қате, шектеу және түсіндірме.','Сұраққа жауап, сандық дәлел, шектеу және келесі қадам.']
ROLES={'student':'Білім алушы','teacher':'Оқытушы','admin':'Әкімшілік'}
st.set_page_config(page_title='Smart STEM Lab | Academy',page_icon='🧪',layout='wide',initial_sidebar_state='collapsed')
st.markdown("""<style>
:root{color-scheme:light}.stApp{background:#f7f8fc;color:#17243d} [data-testid="stSidebar"]{background:#fff;border-right:1px solid #e6e9f0} [data-testid="stSidebar"] [role="radiogroup"]{gap:5px} [data-testid="stSidebar"] label{border-radius:10px;padding:5px 8px} [data-testid="stSidebar"] label:hover{background:#f0f4ff} [data-testid="stHeader"]{background:#f7f8fc}
h1,h2,h3{color:#17243d;letter-spacing:-.035em}.block-container{padding-top:2rem;max-width:1440px}.hero{position:relative;overflow:hidden;background:linear-gradient(115deg,#e4edff 0%,#edf2ff 62%,#f1e9ff 100%);color:#18264b;padding:36px 32px;border-radius:26px;margin:6px 0 22px;min-height:180px;border:1px solid #e1e7ff}.hero:after{content:"";position:absolute;width:180px;height:180px;right:-40px;top:-55px;border:30px solid #b6c9ff;border-radius:50%;opacity:.35;pointer-events:none}.hero h1{color:#17243d;font-size:clamp(2rem,4vw,3.1rem);line-height:1.08;margin:9px 0 14px;max-width:850px}.hero p{color:#435372;font-size:1.04rem;max-width:790px;line-height:1.65;margin:0}.eyebrow{color:#485cb2;font-size:.75rem;font-weight:750;letter-spacing:.13em;text-transform:uppercase}.stButton button,.stDownloadButton button{border-radius:12px;font-weight:650;min-height:42px;transition:background .15s,border-color .15s}.stButton button:hover{border-color:#4168e9;background:#edf2ff;color:#1838ad}.stButton button[kind="primary"]{background:#315be7;color:white;border-color:#315be7}.stMetric{background:#fff;border:1px solid #e4e8f0;padding:18px;border-radius:18px}.tile{position:relative;border:1px solid #e1e6f1;background:linear-gradient(145deg,#fff,#f8faff);padding:20px;border-radius:19px;min-height:150px;transition:transform .15s,border-color .15s}.tile:hover{transform:translateY(-2px);border-color:#99b0ff}.tile h3{margin:14px 0 9px;font-size:1.16rem;line-height:1.25}.tile small{color:#4f607a;line-height:1.5}.tag{font-size:11px;font-weight:700;background:#e7edff;padding:6px 10px;border-radius:20px;color:#344da2}.foot{font-size:.78rem;color:#64748b;border-top:1px solid #e5e9f2;margin-top:28px;padding-top:16px}.stTabs [data-baseweb="tab-list"]{gap:10px}.stTabs [data-baseweb="tab"]{padding:10px}.feature-strip{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 20px}.feature-strip span{font-size:12px;background:white;border:1px solid #e1e6f2;border-radius:999px;padding:9px 12px;font-weight:700;color:#44547b}[data-testid="stForm"]{background:white;border:1px solid #e1e6f1;border-radius:20px;padding:20px}[data-testid="stExpander"]{background:#fff;border-radius:12px}.course-progress{font-size:.78rem;color:#536685}
@media(max-width:650px){.hero{padding:22px 18px}.hero h1{font-size:1.85rem}.tile{min-height:105px}.block-container{padding:1rem}}
</style><style>
/* Keep touch controls and learning content readable on small screens. */
[data-testid="stHorizontalBlock"] > *{min-width:0;max-width:100%}.hero h1{overflow-wrap:anywhere}
@media(max-width: 900px){
  .block-container{padding:3.2rem .85rem 1.4rem!important;max-width:100%!important}
  [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:.8rem!important}
  [data-testid="stHorizontalBlock"]>[data-testid="stColumn"],[data-testid="stHorizontalBlock"]>[data-testid="column"]{width:100%!important;min-width:0!important;flex:1 1 100%!important}
  [data-testid="stColumn"]{min-width:0!important}
  .hero{padding:22px 18px!important;border-radius:18px!important;min-height:0!important}
  .hero h1{font-size:1.85rem!important;overflow-wrap:anywhere}
  .hero p,.tile small{font-size:.96rem!important;line-height:1.6}
  .tile{min-height:0!important;padding:17px!important}
  .stButton button,.stDownloadButton button,[data-testid="stLinkButton"] a{min-height:46px!important;width:100%;white-space:normal!important}
  [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea{font-size:16px!important}
  [data-testid="stTabs"] [role="tablist"]{overflow-x:auto!important;flex-wrap:nowrap!important;scrollbar-width:thin}
  [data-testid="stTabs"] [role="tab"]{flex-shrink:0!important;min-height:44px;white-space:nowrap}
  [data-testid="stForm"]{padding:14px!important}
  [data-testid="stMarkdownContainer"]{overflow-wrap:anywhere}
  [data-testid="stDataFrame"],[data-testid="stCodeBlock"]{max-width:100%;overflow-x:auto}
  iframe{max-width:100%!important}
}
@media(prefers-reduced-motion:reduce){.tile,.stButton button{transition:none!important}.tile:hover{transform:none!important}}
</style>""",unsafe_allow_html=True)
def esc(x):return html.escape(str(x))
def hero(title,desc,eyebrow='SMART STEM ACADEMY  /  2026'):
    st.markdown(f'<div class="hero"><div class="eyebrow">{esc(T(eyebrow))}</div><h1>{esc(T(title))}</h1><p>{esc(T(desc))}</p></div>',unsafe_allow_html=True)
def tile(title,desc,tag='STEM'):
    st.markdown(f'<div class="tile"><span class="tag">{esc(T(tag))}</span><h3>{esc(T(title))}</h3><small>{esc(T(desc))}</small></div>',unsafe_allow_html=True)
try: db.init(); db.bootstrap_admin(); ev.init(); ga.init()
except Exception:
    st.error('Дерекқорға қосылу мүмкін емес. DATABASE_URL конфигурациясын әкімші тексеруі қажет.'); st.stop()
if 'email' not in st.session_state:st.session_state.email=None
from i18n import T, install
lang=st.radio('Тіл / Язык',['Қазақша','Русский'],horizontal=True,key='language')
install(lang)
if lang=='Русский':
    from i18n import RU_PROJECTS,RU_COURSES
    CAT=[{**p,**RU_PROJECTS.get(p['id'],{})} for p in CAT]
    COURSES=RU_COURSES
    ROLES={k:T(v) for k,v in ROLES.items()}
    STAGES=[T(v) for v in STAGES]; GUIDE=[T(v) for v in GUIDE]

def local(ru,kk):return ru if lang=='Русский' else kk
def google_gate():
    if not ga.configured():
        if st.session_state.get('auth_mode')=='google':
            st.session_state.pop('email',None);st.session_state.pop('auth_mode',None)
        return
    if not st.user.is_logged_in:
        if st.session_state.get('auth_mode')=='google':
            st.session_state.pop('email',None);st.session_state.pop('auth_mode',None)
        return
    st.session_state.email=None
    who=ga.identity()
    if not who:
        st.warning(local('Используйте подтверждённый Gmail или аккаунт Google Workspace.','Расталған Gmail немесе Google Workspace аккаунтын қолданыңыз.'))
        if st.button(local('Выбрать другой аккаунт','Басқа аккаунтты таңдау')):st.logout()
        st.stop()
    subject,mail=who
    acc=ga.resolve(subject,mail)
    if acc is None:
        prior=db.account(mail)
        st.subheader(local('Завершение регистрации','Тіркелуді аяқтау'))
        st.write(mail)
        if prior and prior['role']=='admin':
            st.warning(local('Администратор входит отдельно по паролю.','Әкімші құпиясөзбен бөлек кіреді.'))
        else:
            if prior:
                st.info(local('Найден существующий аккаунт. Роль и работы сохранятся. Для ранее подтверждённой почты пароль сохранится; для неподтверждённой — вход только через Google.','Бұрынғы аккаунт табылды. Рөл мен жұмыстар сақталады. Расталған поштада құпиясөз сақталады; расталмаған поштада тек Google арқылы кіруге болады.'))
            with st.form('google_enroll'):
                name=st.text_input(local('Имя или учебный псевдоним','Аты немесе оқу лақап аты'),value='',max_chars=80) if not prior else prior['name']
                requested=st.selectbox(local('Роль','Рөл'),['student','teacher'],format_func=lambda x:ROLES[x]) if not prior else prior['role']
                new_password=st.text_input(local('Пароль (от 10 символов)','Құпиясөз (10+ таңба)'),type='password',max_chars=128) if not prior else None
                agree=st.checkbox(local('Согласен на хранение email, роли и учебных результатов. Не буду вводить конфиденциальные данные.','Email, рөл және оқу нәтижелерін сақтауға келісемін. Құпия деректер енгізбеймін.'))
                go=st.form_submit_button(local('Продолжить','Жалғастыру'),type='primary',use_container_width=True)
            if go:
                if not agree or len(name.strip())<2:st.warning(local('Укажите имя и подтвердите согласие.','Атыңызды енгізіп, келісімді растаңыз.'))
                elif not prior and not 10<=len(new_password or '')<=128:st.warning(local('Введите пароль от 10 символов.','Кемінде 10 таңбалық құпиясөз енгізіңіз.'))
                else:
                    result=ga.bind(subject,mail,name,requested,password=new_password)
                    if result=='ok':st.rerun()
                    else:st.error(local('Не удалось связать аккаунт. Обратитесь к администратору.','Аккаунтты байланыстыру мүмкін болмады. Әкімшіге хабарласыңыз.'))
        if st.button(local('Выйти из Google','Google аккаунтынан шығу')):st.logout()
        st.stop()
    if acc=='conflict' or not acc or not acc['active'] or acc['role']=='admin':
        st.warning(local('Доступ пока не разрешён. Преподавателя подтверждает администратор.','Кіруге әлі рұқсат берілмеген. Оқытушыны әкімші растайды.'))
        if st.button(local('Выйти','Шығу'),key='google_pending_logout'):st.logout()
        st.stop()
    st.session_state.email=acc['email'];st.session_state.auth_mode='google'

google_gate()
def begin_email(email,mode,payload):
    nonce=secrets.token_hex(24)
    result=ev.send(email,nonce,lang)
    if result=='sent':
        st.session_state.pending_email={'email':email,'nonce':nonce,'mode':mode,'payload':payload,'until':time.time()+600}
        st.rerun()
    errors={'not_configured':local('Отправка писем пока не настроена. Новая регистрация закрыта.','Хат жіберу бапталмаған. Жаңа тіркелу жабық.'),'invalid':local('Проверьте адрес email.','Email мекенжайын тексеріңіз.'),'cooldown':local('Повторите через 90 секунд.','90 секундтан кейін қайталаңыз.'),'limit':local('Лимит писем исчерпан. Повторите позже.','Хат жіберу шегі аяқталды. Кейін қайталаңыз.'),'failed':local('Почтовый сервис не принял письмо. Обратитесь к администратору.','Пошта сервисі хатты қабылдамады. Әкімшіге хабарласыңыз.')}
    st.error(errors.get(result,errors['failed']))
def login_screen():
    right,left=st.columns([1,1],gap='medium')
    with left:
        hero(local('Создай свой первый Smart-проект','Алғашқы Smart жобаңды жаса'),local('От идеи к работающему прототипу. Учись на реальных задачах, программируй и проводи эксперименты.','Идеядан жұмыс істейтін прототипке дейін. Нақты тапсырмалар арқылы оқы, бағдарламала және тәжірибе жаса.'),'SMART STEM LAB / ACADEMY')
        st.markdown('<div class="feature-strip"><span>01 / IoT</span><span>02 / AI</span><span>03 / Robotics</span><span>04 / PBL</span></div>',unsafe_allow_html=True)
        for col,num,label in zip(st.columns(3),['50','10','3'],[local('Проекты','Жоба'),local('Курсы','Курс'),local('Роли','Рөл')]):col.metric(label,num)
        st.markdown('### '+local('Учись через практику','Тәжірибе арқылы үйрен'))
        for title,desc in [('⚡ Arduino & Wokwi',local('Собирай виртуальные схемы без оборудования.','Құралсыз виртуалды сұлба құрастыр.')),('✦ AI Mentor',local('Подсказки по коду, гипотезам и исследованию.','Код, гипотеза және зерттеу бойынша кеңес.')),('↗ PBL Portfolio',local('Шесть этапов от вопроса до защиты проекта.','Сұрақтан жобаны қорғауға дейінгі алты кезең.'))]:tile(title,desc,local('Практика','Тәжірибе'))
    with right:
        st.subheader(local('Добро пожаловать','Қош келдіңіз'))
        if ga.configured():
            if st.button(local('G · Войти через Google','G · Google арқылы кіру'),key='google_login',type='primary',use_container_width=True):st.login()
            st.caption(local('Google подтверждает адрес. Для новых преподавателей необходимо одобрение администратора.','Google пошта мекенжайын растайды. Жаңа оқытушыларды әкімші бекітеді.'))
        else:
            st.info(local('Вход через Google пока недоступен: владелец ещё не подключил Google OAuth.','Google арқылы кіру әзірге қолжетімсіз: Google OAuth әлі бапталмаған.'))
        pending=st.session_state.get('pending_email')
        if pending and pending['until']<time.time():
            st.session_state.pop('pending_email',None);pending=None
        if pending:
            st.info(local('На адрес отправлен 8-значный код: ','8 таңбалы код мына мекенжайға жіберілді: ')+pending['email'])
            with st.form('verify_mail'):
                code=st.text_input(local('Код из письма','Хаттағы код'),max_chars=8)
                ok=st.form_submit_button(local('Подтвердить email','Email растау'),type='primary',use_container_width=True)
            if ok:
                if not ev.check(pending['email'],pending['nonce'],code.strip()):st.error(local('Неверный или просроченный код.','Код қате немесе мерзімі өткен.'))
                else:
                    e=pending['email']
                    if pending['mode']=='signup':
                        n,p,requested=pending['payload']
                        msg=db.signup(e,n,p,requested)
                        if msg=='ok':
                            ev.mark(e);st.session_state.pop('pending_email',None)
                            st.session_state['auth_notice']=local('Почта подтверждена. Войдите с паролем. Преподавателям необходимо одобрение администратора.','Пошта расталды. Құпиясөзбен кіріңіз. Оқытушыларға әкімші растауы қажет.')
                            st.rerun()
                        else:st.session_state.pop('pending_email',None);st.error(T(msg))
                    else:
                        current=db.account(e)
                        if current and current['active'] and current['role']!='admin':
                            ev.mark(e);st.session_state.pop('pending_email',None);st.session_state.email=e;st.rerun()
            if st.button(local('Отправить новый код','Жаңа код жіберу'),key='resend_verify'):begin_email(pending['email'],pending['mode'],pending['payload'])
            if st.button(local('Назад к входу','Кіруге оралу')):st.session_state.pop('pending_email',None);st.rerun()
            return
        if st.session_state.get('auth_notice'):st.success(st.session_state.pop('auth_notice'))
        t1,t2=st.tabs([local('Вход','Кіру'),local('Регистрация','Тіркелу')])
        with t1:
            with st.form('login'):
                e=st.text_input('Email / Gmail');p=st.text_input(T('Құпиясөз'),type='password');go=st.form_submit_button(T('Платформаға кіру'),type='primary',use_container_width=True)
            if go:
                acc=db.authenticate(e,p)
                if not acc:st.error(T('Email немесе құпиясөз дұрыс емес.'))
                elif not acc['active']:st.warning(T('Аккаунт әкімшінің растауын күтуде немесе өшірілген.'))
                elif ga.requires_google(acc['email']):st.info(local('Войдите через Google.','Google арқылы кіріңіз.'))
                elif acc['role']=='admin' or ev.verified(acc['email']):
                    st.session_state.email=acc['email'];st.session_state.auth_mode='password';st.rerun()
                elif ev.configured():begin_email(acc['email'],'login',None)
                else:st.warning(local('Подтвердите адрес через Google, если доступен, или обратитесь к администратору для настройки отправки кода.','Google қолжетімді болса, поштаңызды растаңыз немесе код жіберуді баптау үшін әкімшіге хабарласыңыз.'))
        with t2:
            st.write(local('Создайте аккаунт с email и паролем. Подтверждение адреса обязательно.','Email және құпиясөз арқылы аккаунт ашыңыз. Поштаны растау міндетті.'))
            requested=st.selectbox(T('Рөл'),['student','teacher'],format_func=lambda x:ROLES[x])
            with st.form('signup'):
                e=st.text_input('Email',key='reg_email');n=st.text_input(T('Аты-жөні немесе оқу лақап аты'));p=st.text_input(T('Құпиясөз (10+ таңба)'),type='password',key='reg_pass')
                consent=st.checkbox(T('Демо оқу ортасының дерек сақтау шарттарымен таныстым. Нақты жеке немесе құпия дерек енгізбеймін.'))
                go=st.form_submit_button(local('Получить код подтверждения','Растау кодын алу'),type='primary',use_container_width=True)
            if go:
                e=e.lower().strip()
                if not consent:st.warning(T('Келісімді белгілеңіз.'))
                elif not ev.valid(e) or not 2<=len(n.strip())<=80 or not 10<=len(p)<=128:st.error(T('Email, аты-жөні және кемінде 10 таңбалық құпиясөз қажет.'))
                elif db.account(e):st.info(T('Бұл email бұрын тіркелген. Кіру бөлімінде бұрынғы құпиясөзді енгізіңіз.'))
                else:begin_email(e,'signup',(n,p,requested))
            if not ev.configured():
                st.caption(local('Отправка кодов пока не настроена. Аккаунт не будет создан без проверки почты.','Код жіберу әлі бапталмаған. Пошта расталмай аккаунт ашылмайды.'))
            if ga.configured():
                st.divider()
                if st.button(local('Подтвердить Gmail через Google и зарегистрироваться','Gmail-ды Google арқылы растап тіркелу'),key='google_verify_signup',use_container_width=True):st.login()
                st.caption(local('После подтверждения Google укажите имя, роль и пароль для нового аккаунта.','Google растағаннан кейін жаңа аккаунт үшін атыңызды, рөлді және құпиясөзді енгізіңіз.'))
        st.caption(local('Вход по email и паролю. Для новых аккаунтов требуется подтверждение почты.','Email және құпиясөзбен кіру. Жаңа аккаунт үшін пошта расталуы қажет.'))
if not st.session_state.email:login_screen();st.stop()
a=db.account(st.session_state.email)
if not a or not a['active'] or (a['role']!='admin' and not ev.verified(a['email'])) or (a and ga.requires_google(a['email']) and st.session_state.get('auth_mode')!='google'):
    st.session_state.pop('email',None);st.session_state.pop('auth_mode',None);st.rerun()
email=a['email']; role=a['role']
st.sidebar.markdown('## ✳ Smart STEM Lab')
st.sidebar.caption(local('ТВОЯ УЧЕБНАЯ СРЕДА','СЕНІҢ ОҚУ КЕҢІСТІГІҢ'))
st.sidebar.write(a['name']);st.sidebar.caption(ROLES[role]+' · '+(a['team'] or T('Топ бекітілмеген')))
if ev.verified(email):st.sidebar.caption(local('✓ Email подтверждён','✓ Email расталды'))
pages=['Басты бет','PBL оқу маршруты','Курстар','50 STEM жоба','Зерттеу күнделігі','Виртуалды зертханалар','CodeQuest STEM','Тесттер','Материалдар','ЖИ кеңесші','Портфолио','ML зерттеу']
if role in ('teacher','admin'):pages+=['Топтар және бақылау','Бағалау журналы']
if role=='admin':pages+=['Әкімшілік']
if st.session_state.get('jump') in pages:st.session_state.nav=st.session_state.pop('jump')
page=st.selectbox(local('Раздел платформы','Платформа бөлімі'),pages,key='nav',format_func=lambda v:local('PBL · 6 часов','PBL · 6 сағат') if v=='PBL оқу маршруты' else T(v))
if st.sidebar.button(T('Шығу'),use_container_width=True):
    saved_lang=st.session_state.get('language','Қазақша'); was_google=st.session_state.get('auth_mode')=='google'; st.session_state.clear();st.session_state.language=saved_lang
    if was_google:st.logout()
    st.rerun()
def jump(p):st.session_state.jump=p;st.rerun()
def ownwork():return db.query('SELECT * FROM works WHERE email=? ORDER BY project,stage',(email,))
def project(pid):return next(x for x in CAT if x['id']==int(pid))
def aid(section,context='',grading=False):
    with st.expander(T('✨ Осы бөлімнің ЖИ кеңесшісі')):
        q=st.text_area(T('Сұрақ немесе тексеруге арналған дәлел (жеке мәліметсіз)'),key='ai_'+section,max_chars=2500)
        consent=st.checkbox(T('API қосылған болса, осы мәтінді Gemini-ге жіберуге келісемін.'),key='consent_'+section)
        if st.button(T('Кеңес алу'),key='ask_'+section):
            if not consent:st.warning(T('Алдымен келісімді белгілеңіз.'))
            elif not q.strip():st.warning(T('Сұрақ жазыңыз.'))
            else:
                with st.spinner(T('Талдау...')):response,online=ask(section,context,q,grading,lang)
                st.session_state['answer_'+section]=response
        if st.session_state.get('answer_'+section):st.markdown(st.session_state['answer_'+section])
        st.caption(T('ЖИ ұсынысы қорытынды баға емес. Мұғалім тексереді. API кілті болмаса офлайн әдістемелік кеңес.'))
def work_rows():
    if role=='student':return ownwork()
    allowed={x['email'] for x in db.members(a)}
    return [r for r in db.query('SELECT * FROM works ORDER BY updated DESC') if r['email'] in allowed]
def safe_df(rows):st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
def add_material():
    with st.expander(T('＋ Материал / тапсырма / тест құру'),expanded=False):
        kind=st.selectbox(T('Материал түрі'),['lecture','assignment','test'],format_func=lambda x:{'lecture':'Лекция','assignment':'Тапсырма','test':'Тест'}[x])
        title=st.text_input(T('Атауы'),max_chars=180)
        if kind=='test':
            count=st.number_input(T('Сұрақ саны'),1,20,3)
            qs=[]
            for i in range(count):
                with st.container(border=True):
                    q=st.text_input(f'{i+1}. Сұрақ',key=f'newq{i}');opts=[st.text_input(f'{i+1}. Нұсқа {j+1}',key=f'newopt{i}_{j}') for j in range(3)];ans=st.radio(T('Дұрыс нұсқа'),[0,1,2],format_func=lambda x:str(x+1),horizontal=True,key=f'newans{i}')
                    qs.append([q,opts,ans])
            body=json.dumps(qs,ensure_ascii=False)
        else:body=st.text_area(T('Мәтін (Markdown қолдайды)'),height=220,max_chars=20000)
        group='';status='pending'
        if role=='admin':group=st.selectbox(T('Аудитория'),['all']+[g['code'] for g in db.query('SELECT code FROM groups_v2')]);status='published'
        elif role=='teacher':
            gs=db.query('SELECT code FROM groups_v2 WHERE teacher=?',(email,));group=st.selectbox(T('Аудитория'),['all']+[g['code'] for g in gs]);status='published'
        else:group=a['team']
        if st.button(T('Сақтау / жіберу'),key='material_save'):
            valid=bool(title.strip() and body.strip())
            if kind=='test':valid=valid and all(q.strip() and all(o.strip() for o in opts) and len(set(opts))==3 for q,opts,i in qs)
            if not valid:st.warning(T('Атау мен барлық міндетті өрістерді толтырыңыз.'))
            else:
                db.execute('INSERT INTO materials VALUES(?,?,?,?,?,?,?,?)',(db.uid(),email,group,kind,title,body,status,db.now()));st.success(T('Материал жарияланды.') if status=='published' else 'Материал мұғалімнің тексеруіне жіберілді.');st.rerun()
def quiz(title,questions,key,minutes=12):
    from exam import secure_quiz
    secure_quiz(a,title,questions,key,minutes,lang,db)
if page=='Басты бет':
    hero(T('Сәлем, ')+a['name']+'!','Smart технологияларды зертте. Бағдарламала. STEM жобасын жасап, дәлелдермен қорға.')
    work=ownwork();attempts=db.query('SELECT * FROM attempts WHERE email=?',(email,))
    cols=st.columns(4)
    for c,n,label in zip(cols,[50,10,len({r['project'] for r in work}),len(attempts)],['STEM жобалар','Оқу курстары','Менің жобам','Тест нәтижелері']):c.metric(T(label),n)
    completed={r['title'] for r in attempts if r['kind']=='lesson'}
    total_lessons=sum(len(c['lessons']) for c in COURSES_KK)
    n=sum(c['title']+' / '+x[0] in completed for c in COURSES_KK for x in c['lessons'])
    st.subheader(local('Мой учебный прогресс','Менің оқу жетістігім'))
    st.progress(n/total_lessons,text=f'{n}/{total_lessons} '+local('уроков завершено','сабақ аяқталды'))
    st.subheader(T('Оқу маршруты'))
    tile('PBL · 6 '+local('часов','сағат'),local('8 готовых проектных комплектов: паспорт, CSV, Colab, рабочий лист и защита.','8 дайын жоба жинағы: паспорт, CSV, Colab, жұмыс парағы және қорғау.'),local('Начни здесь','Осы жерден баста'))
    st.button(local('Открыть PBL-маршрут','PBL маршрутын ашу'),type='primary',key='home_pbl',use_container_width=True,on_click=lambda:st.session_state.update(jump='PBL оқу маршруты'))
    for row in [[('📚 Теория және код','30 сабақ, 10 бағыт','Курстар'),('🚀 50 STEM жоба','IoT, ML, робот, экология, VR','50 STEM жоба'),('🧪 Виртуалды зертхана','Smart жүйелерді сынау','Виртуалды зертханалар')],[('🤖 CodeQuest STEM','Робот миссиялары және код','CodeQuest STEM'),('📝 Тест және практика','Таймер, автоматты тексеру','Тесттер'),('📊 Зерттеу портфолиосы','6 кезең, дәлелдер және мұғалім бағасы','Зерттеу күнделігі')]]:
        for c,(t,d,p) in zip(st.columns(3),row):
            with c:tile(t,d,'Оқу кеңістігі');st.button(T('Ашу →'),key='home_'+p,on_click=lambda v=p:st.session_state.update(jump=v))
    aid('Басты бет','50 жоба, 10 курс. Қолданушыға оқу бағытын таңдауға көмектес.')
elif page=='PBL оқу маршруты':
    hero(local('Проектная мастерская','Жобалық шеберхана'),local('Один проект — шесть занятий — измеримый результат.','Бір жоба — алты сабақ — өлшенетін нәтиже.'))
    from pbl_route import render
    render(a,lang,db,project,jump,aid)
elif page=='Курстар':
    hero(local('Выбери свой учебный маршрут','Оқу маршрутыңды таңда'),local('10 направлений Smart STEM. От понятной теории — к практике, тестам и собственному проекту.','Smart STEM бойынша 10 бағыт. Түсінікті теориядан тәжірибеге, тестке және өз жобаңды жасауға дейін.'))
    completed={r['title'] for r in db.query("SELECT title FROM attempts WHERE email=? AND kind='lesson'",(email,))}
    selected=st.session_state.get('active_course')
    if selected is None:
        search=st.text_input(local('Найти курс по названию или теме','Курсты атауы немесе тақырыбы бойынша іздеу'),key='course_search')
        track=st.radio(local('Направление','Бағыт'),['all','code','engineering','research'],format_func=lambda x:{'all':local('Все','Барлығы'),'code':local('Код и данные','Код және деректер'),'engineering':local('Инженерия','Инженерия'),'research':local('Исследование','Зерттеу')}[x],horizontal=True,key='course_track')
        groups={'code':{1,2,3,5,8},'engineering':{0,4,7,9},'research':{6},'all':set(range(len(COURSES)))}
        icons=['⚡','⌘','▤','✦','⚙','◉','✎','∿','⌗','◇']
        ids=[i for i,c in enumerate(COURSES) if i in groups[track] and search.strip().lower() in (c['title']+' '+c['summary']).lower()]
        st.caption(local('Курсов найдено: ','Табылған курстар: ')+str(len(ids)))
        for j in range(0,len(ids),3):
            for col,i in zip(st.columns(3),ids[j:j+3]):
                with col:
                    c=COURSES[i]; n=sum(COURSES_KK[i]['title']+' / '+x[0] in completed for x in COURSES_KK[i]['lessons'])
                    tile(icons[i]+'  '+c['title'],c['summary'],local('3 урока + лекция','3 сабақ + дәріс'))
                    st.progress(n/len(c['lessons']),text=f"{n}/{len(c['lessons'])} "+local('уроков','сабақ'))
                    if st.button(local('Продолжить' if n else 'Начать курс','Жалғастыру' if n else 'Курсты бастау'),key=f'open_course_{i}',use_container_width=True):st.session_state.active_course=i;st.rerun()
        aid('Курс каталог',local('Помоги выбрать курс Smart STEM и проект PBL.','Smart STEM курсын және PBL жобасын таңдауға көмектес.'))
    else:
        cidx=int(selected);c=COURSES[cidx]
        if st.button(local('← Все курсы','← Барлық курстар'),key='back_course'):st.session_state.pop('active_course',None);st.rerun()
        st.subheader(c['title']);st.write(c['summary'])
        n=sum(COURSES_KK[cidx]['title']+' / '+x[0] in completed for x in COURSES_KK[cidx]['lessons'])
        st.progress(n/len(c['lessons']),text=f"{n}/{len(c['lessons'])} "+local('уроков завершено','сабақ аяқталды'))
        theory_tab,practice_tab,route_tab=st.tabs([local('01 · Теория','01 · Теория'),local('02 · Уроки и практика','02 · Сабақтар мен тәжірибе'),local('03 · Тест и проект','03 · Тест және жоба')])
        with theory_tab:
            from long_lessons import render_lecture
            render_lecture(cidx,lang)
        with practice_tab:
            for i,(title,theory,practice) in enumerate(c['lessons']):
                with st.expander(f'{i+1:02d} · {title}',expanded=i==0):
                    st.markdown(theory);st.info(T('Практика: ')+practice)
                    lesson_title=COURSES_KK[cidx]['title']+' / '+COURSES_KK[cidx]['lessons'][i][0]
                    if lesson_title in completed:st.success(T('Аяқталған'))
                    elif st.button(T('Сабақты аяқтадым'),key=f'lesson{cidx}_{i}'):db.attempt(a,lesson_title,'lesson',1,1,{});st.rerun()
        with route_tab:
            st.write(local('Проверь знания, затем выбери проект и примени изученные технологии.','Біліміңді тексер, жоба таңдап, меңгерген технологияларды қолдан.'))
            b1,b2,b3=st.columns(3)
            if b1.button(local('К тестированию','Тестке өту'),use_container_width=True):st.session_state.quiz_target=cidx;jump('Тесттер')
            if b2.button(local('В лабораторию','Зертханаға өту'),use_container_width=True):jump('Виртуалды зертханалар')
            if b3.button(local('Выбрать проект','Жоба таңдау'),use_container_width=True):jump('50 STEM жоба')
        aid('Курс '+str(cidx),json.dumps(c,ensure_ascii=False))
elif page=='50 STEM жоба':
    st.info(T('PBL: мәселе → зерттеу сұрағы → тәжірибе → прототип → талдау → қорғау.'))
    hero(T('STEM жобалар каталогы'),'10 бағыт бойынша 50 зерттеу сценарийі. Әр жобаның сұрағы, құралдары, өлшемдері және нақты нәтижесі бар.')
    categories=['Барлығы']+list(dict.fromkeys(p['category'] for p in CAT))
    c1,c2,c3=st.columns([2,1,1]);search=c1.text_input(T('Жобаны іздеу'));category=c2.selectbox(T('Бағыт'),categories,format_func=T);level=c3.selectbox(T('Деңгей'),['Барлығы','Бастапқы','Орта','Жоғары'],format_func=T)
    visible=[p for p in CAT if (category=='Барлығы' or p['category']==category) and (level=='Барлығы' or p['level']==level) and search.lower() in (' '.join(str(v) for v in p.values())).lower()]
    st.caption(local('Проектов найдено: ','Табылған жобалар: ')+str(len(visible)))
    for i in range(0,len(visible),3):
        for col,p in zip(st.columns(3),visible[i:i+3]):
            with col:
                tile(p['icon']+' '+p['title'],p['question'],f"№{p['id']:02d} · {T(p['level'])}")
                with st.expander(T('Жоба паспорты')):
                    st.markdown(T('**Теория:** ')+p['theory']);st.write(T('**Құралдар:** ')+p['tools']);st.write(T('**Өлшем:** ')+p['measure']);st.write(T('**Тәжірибе:** ')+p['protocol']);st.write(T('**Нәтиже:** ')+p['deliverable'])
                    if role=='student' and st.button(T('Жобаны таңдау'),key=f"pick{p['id']}"):
                        if not db.query('SELECT id FROM works WHERE email=? AND project=?',(email,p['id'])):db.execute('INSERT INTO works VALUES(?,?,?,?,?,?,?,?,?)',(db.uid(),email,p['id'],0,'','draft','',-1,db.now()))
                        st.session_state.selected_project=p['id'];jump('Зерттеу күнделігі')
    aid('Каталог','Жобалар: '+', '.join(p['title'] for p in visible))
elif page=='Зерттеу күнделігі':
    st.info(T('PBL: мәселе → зерттеу сұрағы → тәжірибе → прототип → талдау → қорғау.'))
    hero(T('Зерттеу күнделігі'),'Алты кезең. Әр кезеңге нақты дәлел қосып, мұғалімге жібер.')
    rows=ownwork()
    if not rows:st.info(T('Каталогтан жобаны таңдаңыз.'));st.button(T('Каталогқа өту'),on_click=lambda:st.session_state.update(jump='50 STEM жоба'))
    else:
        ids=sorted({r['project'] for r in rows});selected=st.selectbox(T('Менің жобам'),ids,index=ids.index(st.session_state.selected_project) if st.session_state.get('selected_project') in ids else 0,format_func=lambda i:project(i)['title']);p=project(selected)
        prs={r['stage']:r for r in rows if r['project']==selected};approved=sum(r['status']=='approved' for r in prs.values())
        st.progress(approved/6,text=f'{approved}/6 '+local('этапов подтверждено преподавателем','кезеңді оқытушы растады'));st.write(p['question'])
        for i,stage in enumerate(STAGES):
            r=prs.get(i,{});status=r.get('status','draft');mark={'draft':'○','submitted':'◷','revision':'↻','approved':'✓'}[status]
            with st.expander(f'{mark} {i+1}. {stage} · '+{'draft':'Жоба','submitted':'Тексеруде','revision':'Түзету','approved':'Расталған'}[status],expanded=i==min(approved,5)):
                st.write(GUIDE[i]);st.caption(p['protocol'] if i in (2,3,4) else p['deliverable'])
                evidence=st.text_area(T('Дәлел, өлшемдер, сілтеме, түсіндірме'),value=r.get('evidence',''),key=f'ev{selected}_{i}',height=140,max_chars=12000,disabled=status in ('submitted','approved'))
                if r.get('feedback'):st.info(T('Мұғалім: ')+r['feedback'])
                if r.get('grade',-1)>=0:st.metric(T('Мұғалім бағасы'),r['grade'])
                locked=i>0 and prs.get(i-1,{}).get('status')!='approved'
                if locked:st.caption(T('Алдыңғы кезеңді мұғалім растауы керек.'))
                if st.button(T('Тексеруге жіберу'),key=f'send{selected}_{i}',disabled=locked or status in ('submitted','approved')):
                    if len(evidence.strip())<20:st.warning(T('Кемінде 20 таңба нақты дәлел жазыңыз.'))
                    else:
                        db.execute('INSERT INTO works VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(email,project,stage) DO UPDATE SET evidence=excluded.evidence,status=excluded.status,updated=excluded.updated',(db.uid(),email,selected,i,evidence,'submitted','',-1,db.now()));st.rerun()
        aid('Зерттеу '+str(selected),json.dumps(p,ensure_ascii=False),True)
elif page=='Виртуалды зертханалар':
    hero(T('Smart зертханалар'),'Модельді өзгертіп, гипотезаны сына. Нәтижелерді зерттеу күнделігіне енгіз.')
    tabs=st.tabs(T(['Arduino / Wokwi','Ақылды жылыжай','Жылы мектеп','Электр тізбегі','Ақылды үй','Computer Vision']))
    with tabs[0]:
        from electronics import lab
        lab(a,lang,db)

    with tabs[1]:
        @st.cache_resource
        def get_model():return train()
        model=get_model();m=st.slider(T('Ылғалдылық %'),0,100,40);t=st.slider(T('Температура °C'),15,40,32);p=predict(model,m,t);r=reference(m,t)
        x,y,z=st.columns(3);x.metric(T('ML шешімі'),'Қосу' if p else 'Өшіру');y.metric(T('Эталон'),'Қосу' if r else 'Өшіру');z.metric(T('Сәйкестік'),'Иә' if p==r else 'Жоқ');st.caption(T('Синтетикалық оқу алгоритмі; нақты агрономиялық норма емес.'))
        if st.button(T('Өлшемді сақтау')):db.attempt(a,'Ақылды жылыжай','lab',int(p==r),1,{'moisture':m,'temperature':t,'prediction':p,'reference':r});st.success(T('Сақталды.'))
    with tabs[2]:
        import math
        start=st.slider(T('Бастапқы температура °C'),30,65,50);room=st.slider(T('Бөлме °C'),15,28,22);k=st.select_slider(T('Оқшаулағыш моделі'),options=['Жоқ','Қағаз','Мата'],value='Мата');rates={'Жоқ':.085,'Қағаз':.055,'Мата':.035}
        vals=[{'min':i,'Бақылау':room+(start-room)*math.exp(-.085*i),'Таңдалған':room+(start-room)*math.exp(-rates[k]*i)} for i in range(31)]
        st.line_chart(pd.DataFrame(vals).set_index('min'));st.caption(T('Ньютонның салқындау теңдеуінің оқу симуляциясы, өлшенген дерек емес.'))
    with tabs[3]:
        u=st.slider(T('Кернеу В'),1,12,5);res=st.slider(T('Кедергі Ом'),10,1000,100);st.metric(T('Ток А'),f'{u/res:.3f}');st.metric(T('Қуат Вт'),f'{u*u/res:.3f}');st.write('I=U/R · P=UI')
    with tabs[4]:
        dark=st.checkbox(T('Қараңғы'));motion=st.checkbox(T('Қозғалыс бар'));st.metric(T('Шам'),'Қосулы' if dark and motion else 'Өшірулі');st.write(T('AND — екі шарт бірге орындалғанда.'))
    with tabs[5]:
        st.write(T('Қызыл, жасыл немесе көк затты көрсет. Адамды түсірме. Сурет сақталмайды.'))
        f=st.camera_input(T('Түсті карточка'),key='labcv')
        if f:
            try:color,scores=detect_color(io.BytesIO(f.getvalue()));st.metric(T('Түс'),color);st.bar_chart(pd.Series(scores))
            except Exception:st.error(T('Суретті оқу қатесі.'))
    aid('Зертхана','Жылыжай, жылу, электр, үй, VR және HSV. Тәжірибе айнымалылары мен эталонды түсіндір.')
elif page=='CodeQuest STEM':
    hero('CodeQuest STEM City','Бағдарламалауды ойын, робот миссиясы және STEM практикасымен үйрен.')
    folder=BASE/'codequest';doc=(folder/'index.html').read_text();css=(folder/'styles.css').read_text();js=(folder/'app.js').read_text()
    doc=doc.replace('<link rel="stylesheet" href="styles.css" />','<style>'+css+'\n#teacherToggleBtn{display:none!important}</style>').replace('<script src="app.js"></script>','<script>'+js.replace("const STORAGE_KEY = 'codequest_stem_v2_state';","const STORAGE_KEY = 'codequest_"+__import__('hashlib').sha256(email.encode()).hexdigest()[:16]+"';")+'</script>')
    components.html(doc,height=850,scrolling=True);st.caption(T('CodeQuestSTEM авторлық репозиторийінен кіріктірілген. Ойын прогресі браузерде, негізгі LMS бағалары бөлек сақталады. CodeQuest кеңесшісі офлайн режимде.'))
    aid('CodeQuest','Робот командалары, циклдер, шарттар, Python, SQL және веб. Дайын жауап емес, қадамдық кеңес.')
elif page=='Тесттер':
    hero(T('Білімді бағалау'),'Курстық тесттер, оқытушының тапсырмалары және уақыт шектеуі.')
    opts=[(f'course{i}',c['title'],c['q']) for i,c in enumerate(COURSES)]
    for r in db.visible_materials(a):
        if r['kind']=='test' and r['status']=='published':
            try:opts.append((r['id'],r['title'],json.loads(r['body'])))
            except Exception:pass
    idx=st.selectbox(T('Тест таңдау'),range(len(opts)),index=min(st.session_state.get('quiz_target',0),len(opts)-1),format_func=lambda i:opts[i][1]);key,title,questions=opts[idx];quiz(title,questions,key)
    if not any(k.startswith('exam_') and not v.get('done',False) for k,v in st.session_state.items() if isinstance(k,str) and isinstance(v,dict)):aid('Тестке дайындық','Жалпы тақырыпты қайталау, нақты тест жауабын берме.')
elif page=='Материалдар':
    hero(T('Оқу кітапханасы'),'Лекциялар, тапсырмалар, тесттер және білім алушының өз ұсыныстары.')
    add_material()
    for r in db.visible_materials(a):
        with st.expander(r['title']+' · '+r['kind']+' · '+r['status']):
            st.caption(r['created'][:10])
            if r['kind']!='test':st.markdown(r['body'])
            else:st.write(T('Тесттер бөлімінде жарияланған тестті орындауға болады.'))
            if r['kind']=='assignment' and r['status']=='published' and role=='student':
                ans=st.text_area(T('Жауабыңыз'),key='ans'+r['id'],max_chars=12000)
                if st.button(T('Жауап жіберу'),key='sub'+r['id']):
                    if not ans.strip():st.warning(T('Жауап жазыңыз.'))
                    else:db.execute('INSERT INTO submissions VALUES(?,?,?,?,?,?,?,?)',(db.uid(),email,r['id'],ans,'submitted',-1,'',db.now()));st.success(T('Жіберілді.'))
            if role in ('teacher','admin') and r['status']=='pending' and (role=='admin' or r['team'] in {g['code'] for g in db.query('SELECT code FROM groups_v2 WHERE teacher=?',(email,))}):
                if st.button(T('Жариялауды растау'),key='pub'+r['id']):db.execute("UPDATE materials SET status='published' WHERE id=?",(r['id'],));st.rerun()
    aid('Материалдар','Жаңа лекция құрылымы, тапсырма мақсаты, бағалау критерийі.')
elif page=='ЖИ кеңесші':
    hero('STEM AI Mentor','Зерттеу сұрағы, гипотеза, код, дерек және қорытынды бойынша жеке кеңес.')
    st.info(T('ЖИ алдын ала ұсыныс береді. Қорытынды баға мен педагогикалық шешімді мұғалім қабылдайды.'))
    focus=st.selectbox(T('Кеңес бағыты'),['Зерттеу жоспары','Python және алгоритм','Деректерді талдау','Инженерлік жобалау','Жоба рубрикасы'])
    aid('Mentor '+focus,focus,focus=='Жоба рубрикасы')
elif page=='Портфолио':
    with st.expander(T('Құпиясөзді өзгерту')):
        with st.form('change_pw'):
            old=st.text_input(T('Бұрынғы құпиясөз'),type='password'); new=st.text_input(T('Жаңа құпиясөз (12+ таңба)'),type='password'); ok=st.form_submit_button(T('Құпиясөзді сақтау'))
        if ok:
            if db.change_password(email,old,new):st.success(T('Құпиясөз жаңартылды.'))
            else:st.error(T('Құпиясөзді тексеріңіз.'))
    hero(T('Менің портфолиом'),'Сабақтар, тесттер, зертханалар және зерттеу дәлелдері.')
    attempts=db.query('SELECT title,kind,score,total,created FROM attempts WHERE email=? ORDER BY created DESC',(email,))
    works=ownwork();st.subheader(T('Оқу нәтижесі'));safe_df(attempts);st.subheader(T('Зерттеу кезеңдері'));safe_df([{**r,'project':project(r['project'])['title'],'stage':STAGES[r['stage']]} for r in works]);st.subheader(T('Тапсырма бағалары'));safe_df(db.query('SELECT material,status,grade,feedback,created FROM submissions WHERE email=?',(email,)))
    st.download_button(T('Оқу нәтижелерін CSV жүктеу'),pd.DataFrame(attempts).to_csv(index=False).encode('utf-8-sig'),'portfolio.csv','text/csv');aid('Портфолио','Дәлелдерді жүйелеу және келесі оқу қадамын ұсыну.')
elif page=='ML зерттеу':
    hero(T('Ғылыми зерттеу · ML'),'Шешім ағашы, тәуелсіз тексеру, үш демонстрациялық мысал және қате талдауы.')
    model=train();ev,metrics,cm=evaluate(model)
    for col,(k,v) in zip(st.columns(4),metrics.items()):col.metric(k,f'{v:.1%}')
    st.caption(T('Синтетикалық дерек. Бұл педагогикалық эксперимент нәтижесі емес.'))
    safe_df(ev[~ev.correct].to_dict('records'));st.dataframe(pd.DataFrame(cm,index=['Эталон 0','Эталон 1'],columns=['Болжам 0','Болжам 1']))
    f=st.file_uploader('moisture, temperature CSV',type=['csv']);run=st.button(T('Үш үлгіні өңдеу'))
    if run or f:
        try:
            d=pd.read_csv(f if f else BASE/'data/demo.csv');d[FEATURES]=d[FEATURES].apply(pd.to_numeric);assert 0<len(d)<=10000 and d.moisture.between(0,100).all() and d.temperature.between(15,40).all()
            d['prediction']=model.predict(d[FEATURES]);d['reference']=[reference(m,t) for m,t in zip(d.moisture,d.temperature)];d['match']=d.prediction==d.reference;st.dataframe(d)
        except Exception:st.error(T('CSV бағандары мен мәндерін тексеріңіз.'))
    st.download_button(T('Үлгі дерек'),(BASE/'data/demo.csv').read_bytes(),'demo.csv');st.download_button(T('Тексеру дерегі'),ev.to_csv(index=False).encode(),'evaluation.csv')
    aid('ML зерттеу','Шешім ағашының тәуелсіз синтетикалық тексеруі; қате себептері және педагогикалық шектеулер.')
elif page=='Топтар және бақылау' and role in ('teacher','admin'):
    hero(T('Оқытушының жұмыс кеңістігі'),'Топтар, зерттеу кезеңдері және кері байланыс.')
    with st.expander(T('＋ Топ құру')):
        title=st.text_input(T('Топ атауы'));teachers=[x for x in db.members(a) if x['role']=='teacher' and x['active']] if role=='admin' else [a]
        if teachers:
            te=st.selectbox(T('Оқытушы'),teachers,format_func=lambda x:x['name'])
            if st.button(T('Топ құру')) and title.strip():code=db.uid()[:8];db.execute('INSERT INTO groups_v2 VALUES(?,?,?,?)',(code,title,te['email'],db.now()));st.rerun()
    groups=db.query('SELECT * FROM groups_v2') if role=='admin' else db.query('SELECT * FROM groups_v2 WHERE teacher=?',(email,));safe_df(groups)
    if role=='admin' and groups:
        students=[x for x in db.members(a) if x['role']=='student']
        if students:
            s=st.selectbox(T('Білім алушыны бекіту'),students,format_func=lambda x:x['email']);g=st.selectbox(T('Топ'),groups,format_func=lambda x:x['title'])
            if st.button(T('Топқа қосу')):db.execute('UPDATE accounts SET team=? WHERE email=?',(g['code'],s['email']));st.rerun()
    st.subheader(T('Топ мүшелері'));safe_df(db.members(a))
    rows=work_rows();st.subheader(T('Зерттеу кезеңдері'))
    safe_df([{'email':r['email'],'project':project(r['project'])['title'],'stage':STAGES[r['stage']],'status':r['status'],'updated':r['updated']} for r in rows])
    pending=[r for r in rows if r['status']=='submitted']
    for r in pending:
        with st.expander(r['email']+' · '+project(r['project'])['title']+' · '+STAGES[r['stage']]):
            st.markdown(r['evidence']);grade=st.slider(T('Ұсынылған кезең бағасы'),0,100,75,key='gr'+r['id']);feedback=st.text_area(T('Мұғалім пікірі'),key='fb'+r['id'])
            c1,c2=st.columns(2)
            for col,status,label in [(c1,'approved','Растау'),(c2,'revision','Түзетуге жіберу')]:
                if col.button(label,key=status+r['id']):
                    if not feedback.strip():st.warning(T('Кері байланыс жазыңыз.'))
                    elif db.allowed(a,r['email']):db.execute('UPDATE works SET status=?,grade=?,feedback=?,updated=? WHERE id=?',(status,grade,feedback,db.now(),r['id']));db.audit(email,'review',r['id']);st.rerun()
    aid('Топ бақылауы','Жобаның зерттеу кезеңдері мен бағалау рубрикасы. Жеке мәліметтерсіз дәлел мәтінін енгіз.',True)
elif page=='Бағалау журналы' and role in ('teacher','admin'):
    hero(T('Бағалау журналы'),'Автоматты тест нәтижелері және мұғалімнің қорытынды бағасы.')
    permitted={r['email'] for r in db.members(a)}
    attempts=[r for r in db.query('SELECT * FROM attempts ORDER BY created DESC') if r['email'] in permitted];safe_df(attempts)
    st.info('Сигналы камеры и микрофона — технические наблюдения, не доказательство нарушения. Оценка теста рассчитывается только по ответам.' if lang=='Русский' else 'Камера мен микрофон сигналдары — техникалық бақылау, бұзушылықтың дәлелі емес. Тест ұпайы тек жауаптар бойынша есептеледі.')
    st.download_button(T('Тест нәтижелері CSV'),pd.DataFrame(attempts).to_csv(index=False).encode('utf-8-sig'),'grades.csv')
    for r in [x for x in db.query('SELECT * FROM submissions ORDER BY created DESC') if x['email'] in permitted and x['status']=='submitted']:
        with st.expander(r['email']+' · тапсырма жауабы'):
            st.write(r['answer']);g=st.slider(T('Балл'),0,100,70,key='subg'+r['id']);f=st.text_area(T('Кері байланыс'),key='subf'+r['id'])
            if st.button(T('Бағалау'),key='subgrade'+r['id']):
                if f.strip() and db.allowed(a,r['email']):db.execute("UPDATE submissions SET grade=?,feedback=?,status='graded' WHERE id=?",(g,f,r['id']));st.rerun()
    aid('Бағалау журналы','Тақырыптық қиындықтар, бағалау рубрикасы және педагогикалық әрекет. Жеке мәліметтер жіберме.',True)
elif page=='Әкімшілік' and role=='admin':
    hero(T('Әкімшілік панель'),'Рөлдер, оқытушыны растау, қолданушылар және жүйе күйі.')
    users=db.members(a);cols=st.columns(3)
    for c,r in zip(cols,ROLES):c.metric(ROLES[r],sum(u['role']==r for u in users))
    safe_df([{**u,local('Email подтверждён','Email расталды'):ev.verified(u['email']) if u['role']!='admin' else local('Владелец','Иесі')} for u in users])
    for u in users:
        if u['email']==email:continue
        with st.expander(u['email']+' · '+ROLES[u['role']]):
            if st.button(T('Белсенді ету') if not u['active'] else 'Өшіру',key='active'+u['email']):db.execute('UPDATE accounts SET active=? WHERE email=?',(1-int(u['active']),u['email']));db.audit(email,'account_status',u['email']);st.rerun()
    st.subheader(T('Жүйе күйі'))
    st.write('PostgreSQL' if db.DB else 'SQLite demo')
    st.write('Gemini API: '+(local('ключ установлен, не проверен','кілт орнатылған, тексерілмеген') if os.getenv('GEMINI_API_KEY') else local('не подключён','қосылмаған')))
    if st.button(local('Проверить Gemini API','Gemini API тексеру'),key='gemini_check'):
        ok,msg=check_api()
        st.success(msg) if ok else st.error(msg)
    st.write('Email verification: '+(local('настроено (доставка требует проверки)','бапталған (хат жеткізілуін тексеру керек)') if ev.configured() else local('не настроено — вход без подтверждения закрыт','бапталмаған — расталмаған кіру жабық')))
    st.write('Google OAuth: '+(local('настроен','бапталған') if ga.configured() else local('не настроен','бапталмаған')))
    if not ga.configured():st.caption('OAuth diagnostics: '+ga.config_status())
    st.caption('Render Environment: GEMINI_API_KEY, GEMINI_MODEL (optional), RESEND_API_KEY, EMAIL_FROM; Secret Files: stem-google.toml')
    st.write(T('50 жоба · 10 курс · 30 сабақ · 3 рөл'))
    aid('Әкімшілік','Платформа оқу мазмұны мен рұқсаттарын басқару.')
st.markdown('<div class="foot">Smart STEM Lab · Сафина Диана · 7M01525 STEM · зерттеу прототипі</div>',unsafe_allow_html=True)
