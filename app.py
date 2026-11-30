"""CareerCompass AI - an interactive AI/ML career guidance app (Streamlit)."""
import math
import random

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core.data import (ALL_SKILLS, HOURS, LEARN_ORDER, PRESETS, ROLES, SAMPLE_JD,
                       SKILL_CATEGORIES)
from core.model import predict_roles, readiness, train_models
from core.quiz_data import BANK
from core.resume import analyze, extract_skills, read_pdf

st.set_page_config(page_title="CareerCompass AI", page_icon="🧭", layout="wide")

PAGES = ["🏠 Home", "🎯 Career Predictor", "📄 Resume Analyzer", "🗺️ Learning Roadmap",
         "🎤 Mock Interview", "ℹ️ About"]

CSS = """
<style>
.hero{background:linear-gradient(135deg,#6C63FF 0%,#8E7BFF 50%,#FF7EB3 100%);padding:2.2rem 2rem;
      border-radius:22px;color:#fff;margin-bottom:1.4rem;box-shadow:0 10px 30px rgba(108,99,255,.25)}
.hero h1{margin:0;font-size:2.3rem;color:#fff}.hero p{margin:.4rem 0 0;font-size:1.05rem;opacity:.95;color:#fff}
.card{background:#fff;border:1px solid #E6E3FF;border-radius:18px;padding:1.1rem 1.2rem;height:100%;
      box-shadow:0 4px 14px rgba(108,99,255,.08)}
.card h4{margin:0 0 .3rem;color:#1F2340}.card p{margin:0;color:#4A4F6A;font-size:.93rem}
.rolecard{border-radius:18px;padding:1.1rem 1.2rem;border:1px solid #E6E3FF;background:#fff;
          box-shadow:0 4px 14px rgba(108,99,255,.08);height:100%}
.rolecard.first{border:2px solid #6C63FF;background:linear-gradient(180deg,#F4F3FF,#fff)}
.pct{font-size:2rem;font-weight:800;color:#6C63FF}
.bar{height:9px;background:#ECEAFF;border-radius:9px;overflow:hidden;margin:.4rem 0 .6rem}
.bar>div{height:100%;background:linear-gradient(90deg,#6C63FF,#FF7EB3);border-radius:9px}
.chip{display:inline-block;padding:.22rem .7rem;margin:.15rem .2rem .15rem 0;border-radius:999px;
      font-size:.82rem;font-weight:600}
.chip-good{background:#E3F8EC;color:#12703F}.chip-miss{background:#FFE9EC;color:#B3203A}
.chip-info{background:#ECEAFF;color:#4B42D6}
.small{color:#6B7090;font-size:.88rem}
section[data-testid="stSidebar"]{background:#F4F3FF}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ----------------------------------------------------------------- state helpers
@st.cache_resource(show_spinner="Training the career model...")
def get_model():
    return train_models()


def init_state():
    st.session_state.setdefault("page", PAGES[0])
    st.session_state.setdefault("my_skills", [])
    st.session_state.setdefault("target", list(ROLES)[0])
    st.session_state.setdefault("done", set())
    st.session_state.setdefault("quiz_hist", [])
    st.session_state.setdefault("quiz_id", 0)


def go_to(page):
    st.session_state.page = page


def set_skills(skills):
    st.session_state.my_skills = [s for s in ALL_SKILLS if s in skills]
    for i, group in enumerate(SKILL_CATEGORIES.values()):
        st.session_state[f"ms_{i}"] = [s for s in group if s in skills]


def sync_skills():
    mine = []
    for i, group in enumerate(SKILL_CATEGORIES.values()):
        mine.extend(st.session_state.get(f"ms_{i}", []))
    st.session_state.my_skills = mine


def apply_preset(name):
    set_skills(PRESETS[name])


def build_roadmap_and_go(role):
    st.session_state.target = role
    go_to("🗺️ Learning Roadmap")


def chips(items, kind):
    return "".join(f'<span class="chip chip-{kind}">{s}</span>' for s in items) or '<span class="small">None</span>'


def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def gauge(value, title):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=round(value), title={"text": title},
        number={"suffix": "%"},
        gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#6C63FF"},
               "steps": [{"range": [0, 50], "color": "#FFE9EC"}, {"range": [50, 75], "color": "#FFF4D6"},
                         {"range": [75, 100], "color": "#E3F8EC"}]}))
    fig.update_layout(height=260, margin=dict(l=20, r=20, t=50, b=10), paper_bgcolor="rgba(0,0,0,0)")
    return fig


# ----------------------------------------------------------------- pages
def page_home():
    hero("🧭 CareerCompass AI",
         "Your personal AI/ML career guide: discover the right role, check your resume, "
         "get a learning roadmap and practise interviews. All in one place.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Career roles", len(ROLES))
    c2.metric("Skills tracked", len(ALL_SKILLS))
    c3.metric("Interview questions", sum(len(v) for v in BANK.values()))
    c4.metric("Your skills", len(st.session_state.my_skills))

    st.write("")
    cards = [
        ("🎯 Career Predictor", "Pick your skills and an ML model predicts the roles that fit you best.", "🎯 Career Predictor"),
        ("📄 Resume Analyzer", "Upload your resume, compare with a job description and get an ATS score.", "📄 Resume Analyzer"),
        ("🗺️ Learning Roadmap", "A personalised, trackable plan with hour estimates for your dream role.", "🗺️ Learning Roadmap"),
        ("🎤 Mock Interview", "Timed-free quizzes on Python, ML, DL, SQL and Web with instant feedback.", "🎤 Mock Interview"),
    ]
    cols = st.columns(4)
    for col, (title, text, page) in zip(cols, cards):
        with col:
            st.markdown(f'<div class="card"><h4>{title}</h4><p>{text}</p></div>', unsafe_allow_html=True)
            st.button("Open", key=f"open_{page}", on_click=go_to, args=(page,))

    st.write("")
    st.subheader("⚡ Quick start")
    st.caption("Not sure where to begin? Load a sample profile and explore every feature in seconds.")
    cols = st.columns(len(PRESETS))
    for col, name in zip(cols, PRESETS):
        col.button(f"Load: {name}", key=f"home_{name}", on_click=apply_preset, args=(name,))
    if st.session_state.my_skills:
        st.success(f"Profile loaded with {len(st.session_state.my_skills)} skills. Head to **Career Predictor** 👈")


def page_predictor():
    hero("🎯 Career Predictor", "Tell me what you know and I'll tell you where you fit.")
    for i, group in enumerate(SKILL_CATEGORIES.values()):
        st.session_state.setdefault(f"ms_{i}", [s for s in group if s in st.session_state.my_skills])

    st.subheader("1️⃣ Select your skills")
    pc = st.columns(len(PRESETS) + 1)
    for col, name in zip(pc, PRESETS):
        col.button(name, key=f"pre_{name}", on_click=apply_preset, args=(name,))
    pc[-1].button("🧹 Clear all", on_click=set_skills, args=([],))

    cols = st.columns(2)
    for i, (cat, group) in enumerate(SKILL_CATEGORIES.items()):
        with cols[i % 2]:
            st.multiselect(cat, group, key=f"ms_{i}", on_change=sync_skills)

    mine = st.session_state.my_skills
    st.divider()
    st.subheader("2️⃣ Your best-fit roles")
    if len(mine) < 3:
        st.info("Select at least **3 skills** to get a prediction.")
        return

    bundle = get_model()
    result = predict_roles(bundle, mine)
    top = result.head(3)

    cols = st.columns(3)
    for rank, (col, row) in enumerate(zip(cols, top.itertuples())):
        info = ROLES[row.Role]
        r = readiness(row.Role, mine)
        with col:
            st.markdown(
                f'<div class="rolecard {"first" if rank == 0 else ""}">'
                f'<div class="small">{"🏆 Best match" if rank == 0 else f"#{rank + 1} match"}</div>'
                f'<h3 style="margin:.2rem 0">{info["emoji"]} {row.Role}</h3>'
                f'<div class="pct">{row.Match:.0f}%</div>'
                f'<div class="bar"><div style="width:{row.Match:.0f}%"></div></div>'
                f'<p class="small">{info["desc"]}</p>'
                f'<p class="small"><b>Skill readiness:</b> {r["pct"]:.0f}%</p></div>',
                unsafe_allow_html=True)
            st.button("Build roadmap →", key=f"rm_{rank}", on_click=build_roadmap_and_go, args=(row.Role,))

    st.write("")
    fig = px.bar(result.sort_values("Match"), x="Match", y="Role", orientation="h",
                 color="Match", color_continuous_scale=["#D9D4FF", "#6C63FF", "#FF7EB3"],
                 title="Match probability for every role", labels={"Match": "Match %"})
    fig.update_layout(height=380, coloraxis_showscale=False, margin=dict(l=10, r=10, t=50, b=10))
    st.plotly_chart(fig)

    st.subheader("3️⃣ Why these roles?")
    for row in top.itertuples():
        r = readiness(row.Role, mine)
        with st.expander(f"{ROLES[row.Role]['emoji']} {row.Role}: what you have vs. what's missing"):
            st.markdown("**Core skills you have**", help="Skills this role expects from day one")
            st.markdown(chips(r["core_have"], "good"), unsafe_allow_html=True)
            st.markdown("**Core skills to learn**")
            st.markdown(chips(r["core_miss"], "miss"), unsafe_allow_html=True)
            st.markdown("**Bonus skills you have**")
            st.markdown(chips(r["sec_have"], "info"), unsafe_allow_html=True)

    with st.expander("🔬 Model details"):
        st.write(f"Trained on **{bundle['n_samples']:,}** synthetic skill profiles. "
                 f"Best model: **{bundle['best']}**.")
        for name, acc in bundle["scores"].items():
            st.write(f"- {name}: {acc * 100:.1f}% test accuracy")
        st.caption("Profiles are generated from role definitions, so this is a guidance tool, not a hiring decision.")


def page_resume():
    hero("📄 Resume Analyzer", "Check how well your resume matches a job and how ATS-friendly it is.")
    left, right = st.columns(2)

    with left:
        st.subheader("Your resume")
        mode = st.radio("Input method", ["Upload PDF", "Paste text"], horizontal=True)
        resume = ""
        if mode == "Upload PDF":
            f = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
            if f:
                try:
                    resume = read_pdf(f)
                    st.success(f"Read {len(resume.split())} words from your PDF.")
                except Exception:
                    st.error("Couldn't read that PDF. Try the 'Paste text' option.")
        else:
            resume = st.text_area("Paste resume text", height=260)

    with right:
        st.subheader("Compare against")
        target = st.radio("Target", ["A job description", "A career role"], horizontal=True)
        jd, role = "", None
        if target == "A job description":
            if st.button("Use sample job description"):
                st.session_state["jd_text"] = SAMPLE_JD
            jd = st.text_area("Paste job description", height=230, key="jd_text")
        else:
            role = st.selectbox("Choose a role", list(ROLES))

    if st.button("🔍 Analyze my resume", type="primary"):
        if len(resume.split()) < 30:
            st.warning("Please provide your resume first (at least a few lines).")
            return
        if target == "A job description" and not jd.strip():
            st.warning("Please paste a job description or switch to 'A career role'.")
            return
        res = analyze(resume, jd if target == "A job description" else "", role)
        if res["error"]:
            st.error(res["error"])
            return
        st.session_state["last_resume"] = res

    res = st.session_state.get("last_resume")
    if not res:
        return

    st.divider()
    g1, g2 = st.columns([1, 1.4])
    with g1:
        st.plotly_chart(gauge(res["overall"], "Overall ATS score"))
    with g2:
        st.markdown(f"### {res['verdict']}")
        st.caption(f"Compared against: {res['mode']} · {res['words']} words in resume")
        m = st.columns(3)
        m[0].metric("Skill match", f"{res['skill_score']:.0f}%")
        m[1].metric("Text similarity", "n/a" if res["cosine_score"] is None else f"{res['cosine_score']:.0f}%")
        m[2].metric("Resume structure", f"{res['format_score']:.0f}%")

    a, b = st.columns(2)
    with a:
        st.markdown("#### ✅ Skills found that match")
        st.markdown(chips(res["matched"], "good"), unsafe_allow_html=True)
        st.markdown("#### ➕ Other skills detected")
        st.markdown(chips(res["extra"], "info"), unsafe_allow_html=True)
    with b:
        st.markdown("#### ❌ Missing skills")
        st.markdown(chips(res["missing"], "miss"), unsafe_allow_html=True)
        st.button("Add detected skills to my profile", on_click=set_skills,
                  args=(sorted(set(st.session_state.my_skills) | set(res["matched"]) | set(res["extra"])),))

    st.markdown("#### 🧾 Resume checklist")
    for label, ok, tip in res["checks"]:
        st.markdown(f"{'✅' if ok else '⚠️'} **{label}**" + ("" if ok else f" — {tip}"))


def page_roadmap():
    hero("🗺️ Learning Roadmap", "A step-by-step plan from where you are to where you want to be.")
    roles = list(ROLES)
    role = st.selectbox("🎯 Target role", roles, index=roles.index(st.session_state.target))
    st.session_state.target = role
    info = ROLES[role]
    mine = st.session_state.my_skills

    hpw = st.slider("⏱️ Hours you can study per week", 3, 40, 10)
    required = set(info["core"]) | set(info["secondary"])
    missing = [s for s in LEARN_ORDER if s in required and s not in mine]

    if not mine:
        st.info("Tip: add your skills in **Career Predictor** so the roadmap only shows what you still need.")
    if not missing:
        st.success("🎉 You already have every skill for this role! Build the capstone project below.")
        st.balloons()

    done = st.session_state.done
    keys = {s: f"{role}|{s}" for s in missing}
    remaining_hours = sum(HOURS[s] for s in missing if keys[s] not in done)
    n_done = sum(keys[s] in done for s in missing)

    c = st.columns(4)
    c[0].metric("Skills to learn", len(missing))
    c[1].metric("Completed", f"{n_done}/{len(missing)}")
    c[2].metric("Hours left", remaining_hours)
    c[3].metric("Weeks left", math.ceil(remaining_hours / hpw) if remaining_hours else 0)
    st.progress(n_done / len(missing) if missing else 1.0)

    st.markdown("**Skills you already have for this role**")
    st.markdown(chips([s for s in required if s in mine], "good"), unsafe_allow_html=True)

    if missing:
        st.subheader("📋 Your study plan")
        week = 0.0
        for idx, s in enumerate(missing, 1):
            must = s in info["core"]
            start = week
            if keys[s] not in done:
                week += HOURS[s] / hpw
            col1, col2, col3 = st.columns([0.07, 0.63, 0.30])
            checked = col1.checkbox("done", value=keys[s] in done, key=f"cb_{keys[s]}", label_visibility="collapsed")
            (done.add if checked else done.discard)(keys[s])
            tag = "🔴 Must-have" if must else "🟡 Good-to-have"
            col2.markdown(f"**{idx}. {s}** · {tag} · ~{HOURS[s]} hrs")
            col2.caption(f"Estimated start: week {int(start) + 1}")
            q = s.replace(" ", "+")
            col3.markdown(f"[▶ Tutorials](https://www.youtube.com/results?search_query={q}+tutorial+for+beginners) · "
                          f"[📚 Courses](https://www.google.com/search?q={q}+free+course)")

    st.subheader("🏁 Capstone project idea")
    st.info(info["project"])

    md = [f"# Roadmap: {role}", f"Study time: {hpw} hrs/week", ""]
    md += [f"- [{'x' if keys[s] in done else ' '}] {s} (~{HOURS[s]} hrs)" for s in missing]
    md += ["", f"Capstone: {info['project']}"]
    st.download_button("⬇️ Download roadmap (Markdown)", "\n".join(md), file_name="my_roadmap.md")


def new_quiz(track, n):
    qs = []
    for q in random.sample(BANK[track], n):
        opts = list(enumerate(q["options"]))
        random.shuffle(opts)
        qs.append({"q": q["q"], "options": [o for _, o in opts],
                   "answer": [i for i, _ in opts].index(q["answer"]), "why": q["why"]})
    st.session_state.quiz_id += 1
    st.session_state.quiz = {"track": track, "qs": qs, "result": None, "id": st.session_state.quiz_id}


def page_quiz():
    hero("🎤 Mock Interview", "Practise real interview questions and get instant explanations.")
    c1, c2, c3 = st.columns([2, 1, 1])
    track = c1.selectbox("Topic", list(BANK))
    n = c2.slider("Questions", 3, 6, 5)
    c3.write("")
    c3.write("")
    c3.button("🚀 Start new quiz", on_click=new_quiz, args=(track, n))

    quiz = st.session_state.get("quiz")
    if not quiz:
        st.info("Choose a topic and press **Start new quiz**.")
    elif quiz["result"] is None:
        st.subheader(f"{quiz['track']} quiz")
        with st.form("quiz_form"):
            answers = [st.radio(f"**Q{i + 1}. {q['q']}**", q["options"], index=None,
                                key=f"qa_{quiz['id']}_{i}") for i, q in enumerate(quiz["qs"])]
            submitted = st.form_submit_button("✅ Submit answers")
        if submitted:
            correct = sum(a is not None and a == q["options"][q["answer"]] for a, q in zip(answers, quiz["qs"]))
            quiz["result"] = {"answers": answers, "score": correct}
            st.session_state.quiz_hist.append({"Attempt": len(st.session_state.quiz_hist) + 1,
                                               "Topic": quiz["track"], "Score %": 100 * correct / len(quiz["qs"])})
            st.rerun()
    else:
        res, total = quiz["result"], len(quiz["qs"])
        pct = 100 * res["score"] / total
        st.subheader(f"Your score: {res['score']}/{total} ({pct:.0f}%)")
        st.markdown("🏆 Excellent!" if pct >= 80 else "👍 Good effort, review the explanations." if pct >= 50
                    else "📚 Keep practising, you'll get there.")
        for i, (a, q) in enumerate(zip(res["answers"], quiz["qs"]), 1):
            right = q["options"][q["answer"]]
            ok = a == right
            with st.expander(f"{'✅' if ok else '❌'} Q{i}. {q['q']}", expanded=not ok):
                st.write(f"Your answer: **{a or 'Not answered'}**")
                if not ok:
                    st.write(f"Correct answer: **{right}**")
                st.caption(f"💡 {q['why']}")

    if st.session_state.quiz_hist:
        st.divider()
        st.subheader("📈 Your progress")
        fig = px.bar(st.session_state.quiz_hist, x="Attempt", y="Score %", color="Topic", range_y=[0, 100])
        fig.update_layout(height=300, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig)


def page_about():
    hero("ℹ️ About CareerCompass AI", "How it works and what's under the hood.")
    st.markdown("""
**The problem:** students know AI/ML is huge but are unsure *which role fits them*, *what to learn next* and
*whether their resume is good enough*. Advice is scattered across YouTube, blogs and friends.

**The solution:** one simple app that gives a personalised answer to all four questions.

### How each feature works
- **Career Predictor** – A Random Forest / Logistic Regression classifier (scikit-learn) is trained on 3,600 synthetic
  skill profiles generated from role definitions. It outputs a probability for every role.
- **Resume Analyzer** – Skills are extracted with keyword/alias matching, text similarity uses **TF-IDF + cosine
  similarity**, and structure is scored with ATS-style checks.
- **Learning Roadmap** – Missing skills are ordered by prerequisites, given hour estimates and converted into a
  weekly plan based on your available time. Progress is trackable.
- **Mock Interview** – Randomised, shuffled questions with explanations and a progress chart.

### Tech stack
Python · Streamlit · scikit-learn · Pandas · NumPy · Plotly · pypdf

### Limitations & future scope
- The predictor uses synthetic data; replacing it with real job-posting data would improve accuracy.
- Skill detection is keyword-based; an embedding model could understand context better.
- Future: LLM-powered feedback, more roles, saved user accounts and a larger question bank.
""")


# ----------------------------------------------------------------- main
init_state()
with st.sidebar:
    st.markdown("## 🧭 CareerCompass AI")
    st.radio("Navigate", PAGES, key="page", label_visibility="collapsed")
    st.divider()
    st.caption(f"🧰 Skills in profile: **{len(st.session_state.my_skills)}**")
    st.caption(f"🎯 Target role: **{st.session_state.target}**")

{"🏠 Home": page_home, "🎯 Career Predictor": page_predictor, "📄 Resume Analyzer": page_resume,
 "🗺️ Learning Roadmap": page_roadmap, "🎤 Mock Interview": page_quiz, "ℹ️ About": page_about}[st.session_state.page]()
