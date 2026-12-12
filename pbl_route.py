"""Six-hour guided PBL route; all datasets are synthetic learning examples."""
import csv, io, json, random, math
import streamlit as st

# Existing catalog IDs remain unchanged, preserving saved work and teacher reviews.
PACKS = {
1: ("Smart Greenhouse","Ақылды жылыжай","Умная теплица",["moisture_pct","temperature_c"],[(10,85),(15,40)],"pump_on","class",lambda x:int(x[0]<(45 if x[1]>=30 else 35)),[[20,24],[60,32],[40,34]],"Ылғалдылық пен температура арқылы суару шешімін тексер.","Проверь управление поливом по влажности и температуре."),
23: ("Smart School Energy","Мектеп энергиясы","Энергия школы",["lamps","hours","power_w"],[(1,15),(1,12),(5,40)],"energy_kwh","reg",lambda x:round(x[0]*x[1]*x[2]/1000,4),[[4,8,15],[4,5,15],[6,3,20]],"Жарықтандырудың энергия шығынын салыстыр.","Сравни расход энергии при разных режимах освещения."),
20: ("Smart Waste Sorter","Ақылды қалдық сұрыптау","Сортировка отходов",["red_pct","green_pct","blue_pct"],[(0,100),(0,100),(0,100)],"color_class","class",lambda x: int(max(range(3),key=lambda i:x[i])),[[90,10,5],[10,90,15],[5,10,90]],"Үш түсті шартты белгіні жікте; түс материалды дәлелдемейді.","Классифицируй три условных цветовых маркера; цвет не доказывает материал."),
27: ("Eco Monitoring Lab","Экологиялық мониторинг","Экомониторинг",["pm25_demo","humidity_pct","temperature_c"],[(1,100),(20,90),(5,35)],"alert_demo","class",lambda x:int(x[0]>50),[[20,50,20],[55,60,25],[50,35,12]],"Синтетикалық PM2.5 көрсеткіштерімен шартты хабарландыруды зертте; бұл санитарлық норма емес.","Исследуй учебный сигнал по синтетическому PM2.5; порог не является санитарной нормой."),
5: ("Smart Classroom","Ақылды кабинет","Умный кабинет",["light_lux","occupied","temperature_c"],[(20,800),(0,1),(15,35)],"light_on","class",lambda x:int(x[0]<300 and x[1]==1),[[120,1,22],[600,1,22],[120,0,22]],"Жарық пен қозғалысқа байланысты шамды басқар.","Управляй лампой по освещённости и присутствию."),
29: ("Smart Water Usage","Су тұтынуды бақылау","Контроль расхода воды",["flow_l_min","minutes"],[(1,20),(1,60)],"water_l","reg",lambda x:x[0]*x[1],[[5,10],[8,20],[2,30]],"Су көлемін шығын мен уақыт арқылы есепте.","Рассчитай объём воды по расходу и времени."),
28: ("Smart Traffic Mini Lab","Ақылды бағдаршам","Умный светофор",["queue_a","queue_b","cycle_s"],[(0,40),(0,40),(20,90)],"green_a_s","reg",lambda x:round(x[2]*(x[0]+1)/(x[0]+x[1]+2),2),[[15,5,60],[5,15,60],[10,10,60]],"Оқу моделінде жасыл уақытты көлік кезегіне қарай бөл; нақты жолға қолданба.","Распредели зелёное время в учебной модели по очередям; не применять на дорогах."),
15: ("Smart Learning Analytics","Оқу аналитикасы","Учебная аналитика",["topic1_demo","topic2_demo","topic3_demo"],[(0,100),(0,100),(0,100)],"practice_topic","class",lambda x:int(min(range(3),key=lambda i:x[i])),[[30,70,80],[80,30,70],[80,70,30]],"Жасанды профильге қай тақырыпты қайталауды ұсын; нақты білім алушыны бағалама.","Предложи тему для повторения по вымышленному профилю; не оценивай реального учащегося.")
}

ROUTE_KK=[
("Жобаны бастау","Мәселені, зерттеу сұрағын, гипотезаны, STEM байланысын анықта.","Жоба паспорты және зерттеу сұрағы."),
("Dataset және деректер","Айнымалыларды, өлшем бірліктерін, дерек көзін сипатта. CSV-ді тексер, график жаса.","Деректер сөздігі, CSV және алғашқы график."),
("ML Model №1","Оқыту мен тест жиынын бөл. Decision Tree моделін оқытып, метрика есепте.","Colab коды және бірінші модель метрикасы."),
("ML Model №2 + STEM","Екінші модельді бірдей тәуелсіз тестте салыстыр. Физикалық немесе логикалық эталонды түсіндір.","Екі модельдің салыстыру кестесі."),
("Prototype + 3 test case","Виртуалды не бағдарламалық прототипті үш жаңа кіріспен тексер.","Прототип сілтемесі/коды және үш сынақ."),
("Evidence, limitation, improvement","Дәлелдермен қорытынды жаса, шектеуді және жетілдіру жолын жаз. Жобаны қорға.","Қорытынды пакет және 100 балдық рубрика.")
]
ROUTE_RU=[
("Старт проекта","Определи проблему, исследовательский вопрос, гипотезу и связь STEM.","Паспорт и исследовательский вопрос."),
("Dataset и данные","Опиши переменные, единицы и источник. Проверь CSV и построй график.","Словарь данных, CSV и первый график."),
("ML Model №1","Раздели обучение и тест. Обучи Decision Tree, вычисли метрику.","Код Colab и метрика первой модели."),
("ML Model №2 + STEM","Сравни вторую модель на том же независимом тесте. Объясни физический или логический эталон.","Таблица сравнения двух моделей."),
("Prototype + 3 test case","Проверь виртуальный или программный прототип на трёх новых входах.","Ссылка/код прототипа и три испытания."),
("Evidence, limitation, improvement","Сделай доказательный вывод, опиши ограничения и улучшение. Защити проект.","Итоговый пакет и рубрика 100 баллов.")
]

def dataset(pack):
    _,_,_,features,ranges,target,task,rule,cases,*_=pack
    rng=random.Random(2026)
    # Unique feature vectors; three demonstration cases held out from training data.
    excluded={tuple(v) for v in cases}; rows=[];seen=set(excluded)
    for _ in range(20000):
        x=tuple(rng.randint(lo,hi) for lo,hi in ranges)
        if x in seen:continue
        seen.add(x);rows.append([*x,rule(x)])
        if len(rows)==240:break
    return features,target,rows

def csv_bytes(pack):
    features,target,rows=dataset(pack)
    out=io.StringIO();w=csv.writer(out);w.writerow([*features,target]);w.writerows(rows)
    return out.getvalue().encode("utf-8")

def notebook(pack,ru):
    name,kk,russian,features,ranges,target,task,rule,cases,*_=pack
    title=russian if ru else kk
    md=lambda x:{"cell_type":"markdown","metadata":{},"source":x.splitlines(keepends=True)}
    code=lambda x:{"cell_type":"code","execution_count":None,"metadata":{},"outputs":[],"source":x.splitlines(keepends=True)}
    cls=task=="class"
    intro=("Синтетические учебные данные, не результаты реальных измерений. Загрузите dataset.csv, скачанный из платформы. Сравните две модели на одной тестовой выборке; не изменяйте модель по итоговому тесту." if ru else "Синтетикалық оқу деректері, нақты өлшем емес. Платформадан dataset.csv жүктеңіз. Екі модельді бір тест жиынында салыстырыңыз; соңғы тестке қарап модельді өзгертпеңіз.")
    imports="import pandas as pd\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.tree import DecisionTree"+("Classifier" if cls else "Regressor")+"\nfrom sklearn.ensemble import RandomForest"+("Classifier" if cls else "Regressor")+"\nfrom sklearn.metrics import "+("accuracy_score, f1_score, confusion_matrix" if cls else "mean_absolute_error, mean_squared_error")+"\nfrom google.colab import files\nuploaded=files.upload()\ndf=pd.read_csv(io.BytesIO(uploaded[next(iter(uploaded))]))"
    imports="import io\n"+imports
    split=f"features={features!r}\ntarget={target!r}\nassert not df.duplicated(features).any()\nassert not df[features+[target]].isna().any().any()\nX=df[features]; y=df[target]\nX_train,X_test,y_train,y_test=train_test_split(X,y,test_size=.25,random_state=42"+(",stratify=y" if cls else "")+")"
    suffix="Classifier" if cls else "Regressor"
    train=f"models={{'Decision Tree':DecisionTree{suffix}(max_depth=4,random_state=42),'Random Forest':RandomForest{suffix}(n_estimators=80,max_depth=6,random_state=42)}}\nresults=[]\nfor name,model in models.items():\n    model.fit(X_train,y_train)\n    pred=model.predict(X_test)\n"
    train+=("    results.append({'model':name,'accuracy':accuracy_score(y_test,pred),'macro_F1':f1_score(y_test,pred,average='macro',zero_division=0)})\n    print(name,confusion_matrix(y_test,pred))\n" if cls else "    results.append({'model':name,'MAE':mean_absolute_error(y_test,pred),'RMSE':mean_squared_error(y_test,pred)**.5})\n")
    train+="pd.DataFrame(results)"
    demo=f"demo=pd.DataFrame({cases!r},columns=features)\ndemo['reference']={[rule(x) for x in cases]!r}\nfor name,model in models.items():\n    demo[name]=model.predict(demo[features])\ndemo"
    cells=[md("# "+name+" — "+title+"\n\n"+intro),code(imports),code("df.info()\ndisplay(df.head())\ndf[["+repr(features[0])+","+repr(target)+"]].plot.scatter(x="+repr(features[0])+",y="+repr(target)+")"),md("## Train / test"),code(split),md("## Model 1 / Model 2"),code(train),md("## 3 test cases"),code(demo),md("## "+("Выводы: сравните метрики, объясните ошибки, ограничения и следующий шаг." if ru else "Қорытынды: метрикаларды салыстырып, қателерді, шектеуді және келесі қадамды түсіндіріңіз."))]
    return json.dumps({"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python"}},"nbformat":4,"nbformat_minor":0},ensure_ascii=False).encode("utf-8")

def materials(pid,p,ru):
    pack=PACKS[pid]; name,kk,russian,features,ranges,target,task,rule,cases,desc_kk,desc_ru=pack
    title=russian if ru else kk
    route=ROUTE_RU if ru else ROUTE_KK
    desc=desc_ru if ru else desc_kk
    headings=("Вопрос","Теория","Инструменты","Измерения","Метод","Результат") if ru else ("Сұрақ","Теория","Құралдар","Өлшемдер","Әдіс","Нәтиже")
    brief="# "+name+" — "+title+"\n\n"+desc+"\n\n"+"\n\n".join("## "+h+"\n"+str(p[k]) for h,k in zip(headings,["question","theory","tools","measure","protocol","deliverable"]))
    brief+="\n\n"+("Учебные данные синтетические. Проверьте связь модели и предметной теории." if ru else "Оқу деректері синтетикалық. Модель мен пәндік теорияның байланысын тексеріңіз.")
    worksheet="# "+title+" / Project Worksheet\n\n"+"\n\n".join(f"## {i+1}. {h}\n{instruction}\n\n"+("Доказательство / результат: __________________" if ru else "Дәлел / нәтиже: __________________")+"\n\n"+("Что исправить: __________________" if ru else "Нені түзету керек: __________________") for i,(h,instruction,outcome) in enumerate(route))
    rubric="# "+("Итоговый пакет и рубрика" if ru else "Қорытынды пакет және рубрика")+"\n\n"+("Паспорт проекта, CSV и источник данных, Colab с результатами, прототип, 3 теста, вывод и ограничения.\n\nКритерии по 20 баллов: исследовательский вопрос; метод; данные; анализ; вывод и защита. Итоговую оценку утверждает преподаватель." if ru else "Жоба паспорты, CSV және дерек көзі, нәтижесі бар Colab, прототип, 3 сынақ, қорытынды мен шектеулер.\n\n20 ұпайдан бес критерий: зерттеу сұрағы; әдіс; деректер; талдау; қорытынды және қорғау. Қорытынды бағаны оқытушы бекітеді.")
    return brief,worksheet,rubric

def render(a,lang,db,project,jump,aid):
    ru=lang=="Русский"
    t=lambda r,k:r if ru else k
    st.caption(t("Проектный маршрут · 6 академических часов","Жобалық маршрут · 6 академиялық сағат"))
    st.write(t("Выбери один из восьми базовых проектов. Изучи тему, подготовь данные, сравни модели и защити результат. Все материалы доступны на двух языках.","Сегіз негізгі жобаның бірін таңда. Тақырыпты меңгер, дерек дайында, модельдерді салыстыр және нәтижені қорға. Материалдар екі тілде қолжетімді."))
    st.info(t("Учебный маршрут и исследовательский дневник дополняют друг друга: маршрут организует шесть занятий, дневник сохраняет шесть этапов и решения преподавателя.","Оқу маршруты мен зерттеу күнделігі бірін-бірі толықтырады: маршрут алты сабақты ұйымдастырады, күнделік алты кезең мен оқытушы шешімдерін сақтайды."))
    ids=list(PACKS)
    pid=st.selectbox(t("Выбери проект","Жобаны таңда"),ids,format_func=lambda i:PACKS[i][0]+" · "+PACKS[i][2 if ru else 1],key="pbl_pack")
    pack=PACKS[pid];p=project(pid)
    st.subheader(pack[0])
    st.write(pack[-1] if ru else pack[-2])
    st.markdown("**"+t("Исследовательский вопрос","Зерттеу сұрағы")+":** "+p["question"])
    rows=db.query("SELECT stage,status FROM works WHERE email=? AND project=?",(a["email"],pid))
    approved=sum(x["status"]=="approved" for x in rows)
    st.progress(approved/6,text=f"{approved}/6 "+t("этапов подтверждено преподавателем","кезеңді оқытушы растады"))
    if a["role"]=="student" and st.button(t("Начать / продолжить исследование","Зерттеуді бастау / жалғастыру"),type="primary",use_container_width=True,key="pbl_begin"):
        if not rows:db.execute("INSERT INTO works VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(email,project,stage) DO NOTHING",(db.uid(),a["email"],pid,0,"","draft","",-1,db.now()))
        st.session_state.selected_project=pid;jump("Зерттеу күнделігі")
    brief,worksheet,rubric=materials(pid,p,ru)
    st.subheader(t("Комплект материалов","Материалдар жинағы"))
    st.caption(t("CSV: синтетические учебные данные; три контрольных примера исключены из набора.","CSV: синтетикалық оқу деректері; үш бақылау мысалы жиынға кірмейді."))
    for label,data,filename,mime in [
        ("Project Brief / "+t("паспорт","паспорт"),brief.encode(),"project_brief.md","text/markdown"),
        ("Dataset CSV",csv_bytes(pack),"dataset.csv","text/csv"),
        ("Colab Tutorial (.ipynb)",notebook(pack,ru),"project_tutorial.ipynb","application/x-ipynb+json"),
        ("Project Worksheet / "+t("рабочий лист","жұмыс парағы"),worksheet.encode(),"worksheet.md","text/markdown"),
        ("Final Submission Guide / "+t("рубрика","рубрика"),rubric.encode(),"final_guide.md","text/markdown")]:
        st.download_button(label,data,filename,mime=mime,use_container_width=True,key=f"pbl_{pid}_{filename}")
    st.link_button(t("Открыть Google Colab","Google Colab ашу"),"https://colab.research.google.com/",use_container_width=True)
    st.subheader(t("План занятий","Сабақ жоспары"))
    for i,(title,instruction,outcome) in enumerate(ROUTE_RU if ru else ROUTE_KK):
        with st.expander(f"{i+1:02d} · {title} · 1 "+t("час","сағат"),expanded=i==0):
            st.write(instruction)
            st.markdown("**"+t("Результат","Нәтиже")+":** "+outcome)
    aid("PBL "+str(pid),brief,True)
    st.divider()
    st.subheader(t("Дополнение: возобновляемая энергия","Қосымша: жаңартылатын энергия"))
    st.write(t("Сравни солнечный, ветровой и гибридный сценарии в расчётной лаборатории. Это учебная модель, а не прогноз реальной установки.","Есептік зертханада күн, жел және гибридтік сценарийлерді салыстыр. Бұл оқу моделі, нақты қондырғы болжамы емес."))
    sun=st.slider(t("Освещённость, условный %","Жарық, шартты %"),0,100,65,key="pbl_sun")
    angle=st.slider(t("Угол к направлению света, °","Жарық бағытымен бұрыш, °"),0,90,25,key="pbl_angle")
    speed=st.slider(t("Скорость ветра, м/с","Жел жылдамдығы, м/с"),0,12,5,key="pbl_wind")
    ps=round(20*sun/100*math.cos(math.radians(angle)),2)
    pw=round(min(30,.035*speed**3),2)
    st.metric(t("Солнечная модель, Вт","Күн моделі, Вт"),ps)
    st.metric(t("Ветровая модель, Вт","Жел моделі, Вт"),pw)
    st.metric(t("Гибридная модель, Вт","Гибрид моделі, Вт"),round(ps+pw,2))
    st.caption("P_s = 20 × light/100 × cos(angle); P_w = min(30, 0.035 × v³); P_h = P_s + P_w.")
    if st.button(t("Сохранить учебное измерение","Оқу өлшемін сақтау"),key="pbl_energy_save",use_container_width=True):
        db.attempt(a,"Renewable Energy / PBL","simulation",1,1,{"source":"synthetic formula","sun_pct":sun,"angle_deg":angle,"wind_m_s":speed,"solar_w":ps,"wind_w":pw,"hybrid_w":round(ps+pw,2)})
        st.success(t("Сохранено в портфолио","Портфолиоға сақталды"))
