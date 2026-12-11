from pathlib import Path
import time,secrets
import streamlit as st
import streamlit.components.v1 as components
BASE=Path(__file__).parent
component=components.declare_component("stem_exam_v3",path=str(BASE/"exam_frontend"))
def secure_quiz(a,title,questions,key,minutes,lang,db):
    ru=lang=="Русский"
    def t(r,k):return r if ru else k
    st.subheader(title)
    sk="exam_"+key
    if sk in st.session_state and "nonce" not in st.session_state[sk]:del st.session_state[sk]
    if sk not in st.session_state:
        st.info(t("Для контрольного теста необходимы камера и микрофон. Видеокадры, звук и координаты глаз не передаются и не записываются. В браузере вычисляются только технические сигналы; они не определяют списывание и не снижают баллы. Если оборудование недоступно, обратитесь к преподавателю за альтернативной формой контроля.","Бақылау тестіне камера мен микрофон қажет. Бейне, дыбыс және көз координаталары жіберілмейді, жазылмайды. Браузер тек техникалық сигналдарды есептейді; олар бұзушылықты анықтамайды, ұпайды төмендетпейді. Құрылғы болмаса оқытушыға жүгініңіз."))
        agree=st.checkbox(t("Я ознакомлен с условиями и согласен на локальную проверку.","Шарттармен таныстым және жергілікті тексеруге келісемін."),key="consent_exam_"+key)
        if st.button(t("Перейти к проверке оборудования","Құрылғыларды тексеру"),key="start_exam_"+key,disabled=not agree,type="primary"):
            st.session_state[sk]={"nonce":secrets.token_hex(16),"started":None,"done":False,"questions":questions,"title":title,"lang":lang}
            st.rerun()
        return
    e=st.session_state[sk]
    if e["done"]:
        st.metric(t("Результат","Нәтиже"),f"{e['score']}/{len(e['questions'])}")
        st.caption(t("Балл за знания; журнал сигналов отдельно доступен преподавателю.","Білім ұпайы; сигналдар журналы оқытушыға бөлек қолжетімді."))
        if st.button(t("Начать новую попытку","Қайта тапсыру"),key="retry_"+key):del st.session_state[sk];st.rerun()
        return
    public=[{"q":q,"options":opts} for q,opts,correct in e["questions"]]
    val=component(questions=public,nonce=e["nonce"],minutes=minutes,language=e["lang"],deadline=(e["started"]+60*minutes)*1000 if e["started"] else None,key="live_"+key+"_"+e["nonce"],default=None)
    if not isinstance(val,dict) or val.get("nonce")!=e["nonce"]:return
    if val.get("type")=="ready" and not e["started"]:
        e["started"]=time.time();st.rerun()
    if val.get("type")=="submit" and e["started"]:
        ans=val.get("answers",[])
        if not isinstance(ans,list) or len(ans)!=len(e["questions"]):return
        expired=time.time()>e["started"]+60*minutes+5
        score=sum(type(v) is int and v==q[2] for v,q in zip(ans,e["questions"])) if not expired else 0
        events=val.get("events",{})
        names=["camera_interruption","microphone_interruption","noise_notice","gaze_notice","face_unavailable","tab_hidden"]
        counts={k:min(10000,max(0,events.get(k,0))) for k in names if isinstance(events,dict) and type(events.get(k,0)) is int}
        db.attempt(a,e["title"],"test",score,len(e["questions"]),{"expired":expired,"technical_events":counts,"source":"client-side observations, not proof of misconduct","automatic_penalty":0})
        e.update(done=True,score=score);st.rerun()
