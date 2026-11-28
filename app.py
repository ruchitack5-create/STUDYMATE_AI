import json
import os
from datetime import date, timedelta

import pandas as pd
import streamlit as st

st.set_page_config(page_title="STUDYMATE AI", page_icon="🎓", layout="wide")

st.markdown("""
<style>
.stApp {background:linear-gradient(135deg,#080812,#14102c);color:#f4f1ff}
[data-testid="stSidebar"]{background:#0d0b1c}
h1,h2,h3{color:#c4a7ff!important}
.stButton>button{background:linear-gradient(90deg,#7046c8,#9b65e8);color:white;border:0;border-radius:10px}
div[data-testid="stMetric"]{background:#21183a;padding:12px;border-radius:12px}
.hero{padding:20px;border:1px solid #493675;border-radius:16px;background:#17102e}
</style>
""", unsafe_allow_html=True)

SAMPLE_CURRICULUM = {
    "course": "Engineering",
    "semester": 3,
    "subjects": [
        {"subject_name": "Python Programming", "topics": [
            {"id":"P01","name":"Python Basics","difficulty":2,"hours":2,"importance":80,"prerequisites":[]},
            {"id":"P02","name":"Conditional Statements","difficulty":3,"hours":2,"importance":85,"prerequisites":["P01"]},
            {"id":"P03","name":"Functions","difficulty":4,"hours":3,"importance":90,"prerequisites":["P02"]},
            {"id":"P04","name":"File Handling","difficulty":4,"hours":3,"importance":90,"prerequisites":["P03"]}
        ]},
        {"subject_name": "Mathematics", "topics": [
            {"id":"M01","name":"Matrices","difficulty":3,"hours":2,"importance":85,"prerequisites":[]},
            {"id":"M02","name":"Differentiation","difficulty":4,"hours":3,"importance":90,"prerequisites":["M01"]}
        ]},
        {"subject_name": "DBMS", "topics": [
            {"id":"D01","name":"Database Fundamentals","difficulty":2,"hours":2,"importance":75,"prerequisites":[]},
            {"id":"D02","name":"SQL Queries","difficulty":3,"hours":3,"importance":90,"prerequisites":["D01"]}
        ]}
    ]
}
SAMPLE_PROGRESS = pd.DataFrame([
    ["STU001","P01",100,90],["STU001","P02",50,60],["STU001","P03",0,0],
    ["STU001","P04",0,0],["STU001","M01",70,75],["STU001","M02",0,0],
    ["STU001","D01",40,50],["STU001","D02",0,0]
], columns=["student_id","topic_id","completion","quiz_score"])

def prereqs(value):
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    if value is None or pd.isna(value):
        return []
    return [x.strip() for x in str(value).replace(";",",").split(",") if x.strip()]

def topic_row(t, subject, i):
    def number(value, default):
        try: return float(value)
        except (TypeError, ValueError): return default
    return {
        "subject": str(subject),
        "topic_id": str(t.get("id", t.get("topic_id", f"T{i:03d}"))),
        "topic": str(t.get("name", t.get("topic", f"Topic {i}"))),
        "difficulty": max(1, min(5, int(number(t.get("difficulty",3),3)))),
        "hours": max(.25, number(t.get("hours",t.get("estimated_hours",1)),1)),
        "importance": max(0,min(100,number(t.get("importance",70),70))),
        "prerequisites": prereqs(t.get("prerequisites",[]))
    }

def read_curriculum(upload):
    if upload is None:
        raw = SAMPLE_CURRICULUM
        source = "Built-in sample curriculum"
    elif upload.name.lower().endswith(".json"):
        raw = json.load(upload)
        source = upload.name
    else:
        df = pd.read_csv(upload)
        cols = {c.lower():c for c in df.columns}
        topic_col = cols.get("topic") or cols.get("topic_name") or cols.get("name")
        subject_col = cols.get("subject") or cols.get("subject_name")
        if not topic_col:
            raise ValueError("Curriculum CSV needs a topic or topic_name column.")
        rows = []
        for i, r in df.iterrows():
            t = {
                "id": r[cols["topic_id"]] if "topic_id" in cols else f"T{i+1:03d}",
                "name": r[topic_col],
                "difficulty": r[cols["difficulty"]] if "difficulty" in cols else 3,
                "hours": r[cols["hours"]] if "hours" in cols else (r[cols["estimated_hours"]] if "estimated_hours" in cols else 1),
                "importance": r[cols["importance"]] if "importance" in cols else 70,
                "prerequisites": r[cols["prerequisites"]] if "prerequisites" in cols else []
            }
            rows.append(topic_row(t, r[subject_col] if subject_col else "General", i+1))
        frame = pd.DataFrame(rows)
        if frame.empty: raise ValueError("No topics found in curriculum CSV.")
        if frame.topic_id.duplicated().any(): raise ValueError("topic_id values must be unique.")
        return frame, source if 'source' in locals() else upload.name

    rows=[]
    if isinstance(raw,list):
        for i,t in enumerate(raw,1): rows.append(topic_row(t,"General",i))
    else:
        for si,s in enumerate(raw.get("subjects",[]),1):
            subject=s.get("subject_name",s.get("subject",f"Subject {si}"))
            for i,t in enumerate(s.get("topics",[]),1):
                rows.append(topic_row(t,subject,i))
    frame=pd.DataFrame(rows)
    if frame.empty: raise ValueError("No subjects/topics found in curriculum JSON.")
    if frame.topic_id.duplicated().any(): raise ValueError("topic_id values must be unique.")
    return frame, source

def read_progress(upload):
    if upload is None: return SAMPLE_PROGRESS.copy(), "Built-in sample progress"
    df=pd.read_csv(upload)
    df.columns=[str(c).strip().lower() for c in df.columns]
    if not {"topic_id","completion"}.issubset(df.columns):
        raise ValueError("Progress CSV needs topic_id and completion columns.")
    if "student_id" not in df: df["student_id"]="STU001"
    if "quiz_score" not in df: df["quiz_score"]=0
    df["topic_id"]=df.topic_id.astype(str)
    df["completion"]=pd.to_numeric(df.completion,errors="coerce").fillna(0).clip(0,100)
    df["quiz_score"]=pd.to_numeric(df.quiz_score,errors="coerce").fillna(0).clip(0,100)
    return df, upload.name

def analyse(curriculum, progress, student, exam_days):
    p=progress[progress.student_id.astype(str)==str(student)].drop_duplicates("topic_id",keep="last")
    pmap=p.set_index("topic_id").to_dict("index")
    df=curriculum.copy()
    df["completion"]=df.topic_id.map(lambda x: float(pmap.get(str(x),{}).get("completion",0)))
    df["quiz_score"]=df.topic_id.map(lambda x: float(pmap.get(str(x),{}).get("quiz_score",0)))
    urgency=max(0,min(100,100*(1-exam_days/60)))
    df["priority"]=(
        .25*((df.difficulty-1)/4*100)
        +.25*urgency
        +.30*(100-df.completion)
        +.20*df.importance
    ).round(1)
    df["status"]=df.completion.map(lambda x:"Completed" if x>=100 else ("In progress" if x>0 else "Not started"))
    return df

def sequence_topics(df):
    records={str(r.topic_id):r for r in df.itertuples()}
    indegree={k:0 for k in records}
    children={k:[] for k in records}
    warnings=[]
    for tid,r in records.items():
        for pre in r.prerequisites:
            pre=str(pre)
            if pre not in records:
                warnings.append(f"{tid} refers to missing prerequisite {pre}; ignored.")
            else:
                indegree[tid]+=1
                children[pre].append(tid)
    ready=[k for k,v in indegree.items() if v==0]
    ordered=[]
    while ready:
        ready.sort(key=lambda k:records[k].priority,reverse=True)
        current=ready.pop(0)
        ordered.append(records[current])
        for child in children[current]:
            indegree[child]-=1
            if indegree[child]==0: ready.append(child)
    cycles=[k for k,v in indegree.items() if v>0]
    return ordered,warnings,cycles

def activity(style,difficulty):
    suggestions={
        "Visual":"Draw a concept map or labelled diagram, then explain it aloud.",
        "Practical":"Work through an example and solve two similar problems.",
        "Reading":"Read the core material, make concise notes, and self-test.",
        "Mixed":"Study the concept, practise questions, and make a short summary."
    }
    text=suggestions.get(style,suggestions["Mixed"])
    if difficulty>=4: text+=" Break the topic into smaller sections and recap."
    return text

def make_schedule(ordered,hours_per_day,days_per_week,exam_days,style):
    rows=[]; unscheduled=[]; offset=0; remaining=hours_per_day
    for t in ordered:
        if t.completion>=100: continue
        left=float(t.hours)*(1-float(t.completion)/100)
        while left>0.0001:
            if offset>=exam_days:
                unscheduled.append(t.topic); break
            d=date.today()+timedelta(days=offset)
            if d.weekday()>=days_per_week:
                offset+=1; remaining=hours_per_day; continue
            if remaining<=0.0001:
                offset+=1; remaining=hours_per_day; continue
            chunk=min(left,remaining)
            rows.append({
                "Date":d.isoformat(),"Day":f"Day {offset+1}",
                "Subject":t.subject,"Topic":t.topic,"Topic ID":t.topic_id,
                "Duration (hours)":round(chunk,2),"Priority":t.priority,
                "Suggested activity":activity(style,t.difficulty)
            })
            left-=chunk; remaining-=chunk
    return pd.DataFrame(rows),sorted(set(unscheduled))

def gemini_advice(df,schedule,goal,style,key):
    if not key:
        return "Gemini is not configured. The timetable was generated by the built-in Python scheduling engine. Add GEMINI_API_KEY in Streamlit Secrets to enable AI recommendations."
    try:
        from google import genai
        client=genai.Client(api_key=key)
        prompt=f"""You are STUDYMATE AI, a single educational planning agent.
The Python engine has already calculated the timetable. Do not change its dates,
durations, topic order, or invent topics.
Student goal: {goal}
Learning style: {style}
Topic analysis: {df[['subject','topic','difficulty','completion','priority','status']].to_dict('records')}
Timetable: {schedule.to_dict('records')}
Give: (1) why priority topics need attention, (2) three learning recommendations
matching the learning style, (3) a revision/self-test suggestion, (4) any
unscheduled-topic warning. Be concise and use only supplied facts."""
        response=client.models.generate_content(model="gemini-2.5-flash",contents=prompt)
        return response.text or "AI returned an empty response."
    except Exception as e:
        return f"Timetable created, but Gemini could not respond: {e}"

# Sidebar
st.sidebar.title("🎓 STUDYMATE AI")
page=st.sidebar.radio("Navigation",["Home","Generate Study Plan","Progress & Adaptation","Data Preview","About"])
with st.sidebar.expander("📂 Upload your data",expanded=True):
    curriculum_file=st.file_uploader("Curriculum JSON or CSV",type=["json","csv"])
    progress_file=st.file_uploader("Progress CSV",type=["csv"])

try:
    curriculum, curriculum_source=read_curriculum(curriculum_file)
    progress, progress_source=read_progress(progress_file)
    load_error=None
except Exception as e:
    curriculum=pd.DataFrame([topic_row(t,s["subject_name"],i+1) for s in SAMPLE_CURRICULUM["subjects"] for i,t in enumerate(s["topics"])])
    progress=SAMPLE_PROGRESS.copy()
    curriculum_source="Sample curriculum"; progress_source="Sample progress"
    load_error=str(e)

if load_error:
    st.sidebar.error(load_error)
    st.sidebar.caption("Using sample data until the uploaded file is corrected.")

students=sorted(progress.student_id.astype(str).unique()) or ["STU001"]
student=st.sidebar.selectbox("Student profile",students)
hours=st.sidebar.slider("Available hours per study day",1,12,4)
days=st.sidebar.selectbox("Study days per week",[5,6,7],index=1)
exam_days=st.sidebar.slider("Days until exam",1,90,20)
goal=st.sidebar.selectbox("Learning goal",["Complete the syllabus","Prepare for an upcoming exam","Improve weak topics","Revise completed topics"])
style=st.sidebar.selectbox("Learning style",["Visual","Practical","Reading","Mixed"])

active_progress=st.session_state.get("updated_progress",progress)
df=analyse(curriculum,active_progress,student,exam_days)
ordered,warnings,cycles=sequence_topics(df)

st.markdown('<div class="hero"><h1>STUDYMATE AI</h1><p>Your syllabus. Your schedule. Your success.</p><p>Curriculum-aware • Personalised • Adaptive</p></div>',unsafe_allow_html=True)

if page=="Home":
    st.subheader("Your learning dashboard")
    a,b,c,d=st.columns(4)
    a.metric("Total topics",len(df))
    b.metric("Completed",int((df.completion>=100).sum()))
    c.metric("In progress",int(((df.completion>0)&(df.completion<100)).sum()))
    d.metric("Overall progress",f"{df.completion.mean():.0f}%")
    st.markdown("### Subject-wise progress")
    st.bar_chart(df.groupby("subject").completion.mean())
    st.info(f"Student: {student}  •  Daily study time: {hours} hours  •  Exam in: {exam_days} days")

elif page=="Generate Study Plan":
    st.subheader("🧠 Generate a personalised study plan")
    st.write("The scheduler considers difficulty, importance, completion, exam urgency, and prerequisite order.")
    for w in warnings: st.warning(w)
    if cycles:
        st.error("Prerequisite cycle detected for: "+", ".join(cycles)+". Correct the curriculum dependencies first.")
    elif st.button("✨ Generate My Study Plan",use_container_width=True):
        plan,unscheduled=make_schedule(ordered,hours,days,exam_days,style)
        st.session_state.plan=plan
        st.session_state.unscheduled=unscheduled
        st.session_state.plan_student=student
        st.session_state.pop("ai_advice",None)
    if "plan" in st.session_state and st.session_state.get("plan_student")==student:
        plan=st.session_state.plan
        if plan.empty:
            st.info("No incomplete topics need scheduling.")
        else:
            st.success("Your study plan is ready.")
            x,y,z=st.columns(3)
            x.metric("Sessions",len(plan))
            y.metric("Planned hours",f"{plan['Duration (hours)'].sum():.1f}")
            z.metric("Topics scheduled",plan["Topic ID"].nunique())
            st.dataframe(plan,use_container_width=True,hide_index=True)
            st.download_button("⬇ Download CSV",plan.to_csv(index=False).encode(), "studymate_plan.csv","text/csv")
            st.download_button("⬇ Download JSON",plan.to_json(orient="records",indent=2).encode(),"studymate_plan.json","application/json")
            if st.session_state.unscheduled:
                st.warning("Could not fit before the exam: "+", ".join(st.session_state.unscheduled))
            st.markdown("### GenAI learning coach")
            if st.button("🤖 Get AI recommendations"):
                try: key=st.secrets.get("GEMINI_API_KEY",os.getenv("GEMINI_API_KEY",""))
                except Exception: key=os.getenv("GEMINI_API_KEY","")
                with st.spinner("Preparing recommendations..."):
                    st.session_state.ai_advice=gemini_advice(df,plan,goal,style,key)
            if st.session_state.get("ai_advice"): st.write(st.session_state.ai_advice)
    elif "plan" in st.session_state:
        st.warning("Student selection changed. Generate a new plan.")

elif page=="Progress & Adaptation":
    st.subheader("🔄 Progress tracking and adaptation")
    st.write("Update a topic's completion and quiz score. The next generated plan will recalculate priorities.")
    st.dataframe(df[["subject","topic_id","topic","completion","quiz_score","priority","status"]],use_container_width=True,hide_index=True)
    tid=st.selectbox("Topic to update",df.topic_id.astype(str).tolist())
    row=df[df.topic_id.astype(str)==tid].iloc[0]
    completion=st.slider("Completion (%)",0,100,int(row.completion))
    quiz=st.slider("Latest quiz score (%)",0,100,int(row.quiz_score))
    if st.button("Save progress update"):
        updated=st.session_state.get("updated_progress",progress).copy()
        mask=(updated.student_id.astype(str)==str(student))&(updated.topic_id.astype(str)==tid)
        if mask.any():
            updated.loc[mask,["completion","quiz_score"]]=[completion,quiz]
        else:
            updated=pd.concat([updated,pd.DataFrame([[student,tid,completion,quiz]],columns=["student_id","topic_id","completion","quiz_score"])],ignore_index=True)
        st.session_state.updated_progress=updated
        st.session_state.pop("plan",None)
        st.success("Progress updated for this app session. Generate a fresh plan to see the adaptation.")
    active=st.session_state.get("updated_progress",progress)
    st.download_button("⬇ Download updated progress CSV",active.to_csv(index=False).encode(),"updated_progress.csv","text/csv")
    st.caption("For future sessions, download this CSV and upload it in the sidebar.")

elif page=="Data Preview":
    st.subheader("📂 Data preview")
    st.write("Curriculum source:",curriculum_source," | Progress source:",progress_source)
    st.markdown("### Analysed curriculum")
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.markdown("### Progress records")
    st.dataframe(active_progress,use_container_width=True,hide_index=True)
    st.caption("Curriculum CSV columns: subject, topic/topic_name, and optional topic_id, difficulty, hours/estimated_hours, importance, prerequisites.")

else:
    st.subheader("About STUDYMATE AI")
    st.write("A prototype for the TCS Technology Day problem statement: Personalized Study Plan Generator.")
    st.markdown("""
    **Included capabilities**
    - Reads structured curriculum JSON or CSV and progress CSV.
    - Analyses difficulty, importance, completion, and exam urgency.
    - Sequences topics using prerequisite relationships.
    - Generates a timetable within the student's daily available hours.
    - Exports study plans in CSV and JSON.
    - Recalculates priorities after progress updates.
    - Offers optional Gemini-powered learning recommendations.

    **Architecture decision:** Python controls timetable dates, durations, and prerequisite order. Gemini provides recommendations based on the calculated plan; it does not invent the timetable.

    **Hackathon evaluation:** Test multiple synthetic profiles. Measure plan generation time, prerequisite compliance, daily-hour compliance, and relevance feedback. Do not claim an 80% relevance score until testing demonstrates it.
    """)
    st.caption("STUDYMATE AI | Hackathon prototype")
