# Retro "Windows 95" dashboard for the Intelligent Student Support System.
# Run with:  streamlit run app.py
import base64, html, os, datetime
import streamlit as st
from project_logic import df, get_recommendations, predict_performance, chatbot, get_intent, CATEGORY_ADVICE

HERE = os.path.dirname(os.path.abspath(__file__))
st.set_page_config(page_title="Student Support System.exe", page_icon="💾", layout="wide")

CSS = """<style>
.stApp{background:#5e9ea0}
header,footer,#MainMenu{visibility:hidden}
.block-container{padding-top:1rem;padding-bottom:4rem;max-width:1100px}
.stApp,.stApp *{font-family:Tahoma,"MS Sans Serif",Arial,sans-serif}
.stApp p,.stApp label,.stApp li,.stApp span,.stApp td{color:#000}
.win{background:#c0c0c0;border:2px solid;border-color:#fff #404040 #404040 #fff;box-shadow:2px 2px 0 #000;padding:3px;margin:0 0 14px}
.bar,.bar *{color:#fff !important}
.bar{background:linear-gradient(90deg,#000080,#1084d0);font-weight:bold;padding:3px 6px;display:flex;justify-content:space-between;font-size:14px}
.ctl b{background:#c0c0c0;color:#000 !important;border:2px solid;border-color:#fff #404040 #404040 #fff;margin-left:2px;padding:0 5px;font-size:11px}
.body{padding:10px}
.sunken{background:#fff;border:2px solid;border-color:#404040 #fff #fff #404040;padding:8px}
.pic{text-align:center}
.msg{display:flex;gap:12px;align-items:center;font-size:15px;margin-bottom:10px}
.ico{min-width:38px;height:38px;border-radius:50%;font-weight:bold;font-size:22px;display:flex;align-items:center;justify-content:center}
.ico,.ico *{color:#fff !important}
.ok{background:#000080}.bad{background:#c00000}
.prog{background:#fff;border:2px solid;border-color:#404040 #fff #fff #404040;padding:2px;height:22px;display:flex;gap:2px}
.prog i{background:#000080;width:14px;display:block}
table.rec{width:100%;border-collapse:collapse}table.rec td{border-bottom:1px dotted #808080;padding:3px 6px}
.task{position:fixed;left:0;right:0;bottom:0;background:#c0c0c0;border-top:2px solid #fff;padding:4px 8px;display:flex;justify-content:space-between;z-index:99}
.start{border:2px solid;border-color:#fff #404040 #404040 #fff;padding:2px 14px;font-weight:bold}
.stButton>button,.stFormSubmitButton>button{background:#c0c0c0;color:#000;border:2px solid;border-color:#fff #404040 #404040 #fff;border-radius:0;font-weight:bold}
.stTabs [data-baseweb="tab-list"]{gap:4px}
.stTabs [data-baseweb="tab"]{background:#c0c0c0;border:2px solid;border-color:#fff #404040 #404040 #fff;padding:4px 14px}
.stTabs [data-baseweb="tab-highlight"]{display:none}
.chat p{margin:4px 0}
</style>"""
st.markdown(CSS, unsafe_allow_html=True)

@st.cache_data
def pic(name):
    with open(os.path.join(HERE, "stickers", name + ".jpeg"), "rb") as f:
        return base64.b64encode(f.read()).decode()

def img(name, w=170):
    try:
        return f'<img src="data:image/jpeg;base64,{pic(name)}" width="{w}" style="border:2px solid #808080">'
    except OSError:
        return ""

def win(title, body, icon="💾"):
    return (f'<div class="win"><div class="bar"><span>{icon} {title}</span><span class="ctl"><b>_</b><b>□</b><b>✕</b></span></div>'
            f'<div class="body">{body}</div></div>')

def verdict(sid, name, passed):
    word = "PASSED" if passed else "FAILED"
    return (f'<div class="msg"><div class="ico {"ok" if passed else "bad"}">{"i" if passed else "✕"}</div>'
            f'<div><b>{html.escape(name)}</b> ({sid}) has <b>{word}</b>.</div></div>')

def sticker(passed, perf, rule_ids):
    if passed:
        return {"Excellent": ("tongue", "LEGEND MODE!"), "Good": ("thumbs", "Nice one!")}.get(perf, ("youcan", "You can do this!"))
    return ("rock", "Carrying ALL the weaknesses...") if "R7" in rule_ids else ("cry", "Oof... it happens.")

def advice_window(recs, pred):
    items = "".join(f"<p>• <b>[{r}]</b> {html.escape(t)}</p>" for r, t in recs)
    return win("Notepad - advice.txt", f'<div class="sunken">{items}<hr><p><b>Final:</b> {html.escape(CATEGORY_ADVICE[pred])}</p></div>', "📝")

def show_student(passed, sid, name, perf, pred, rows, recs):
    key, cap = sticker(passed, perf, [r for r, _ in recs])
    left, right = st.columns([1, 1.3])
    left.markdown(win("Result.exe", verdict(sid, name, passed) + f'<div class="pic sunken">{img(key, 230)}<p><b>{cap}</b></p></div>', "💬"), unsafe_allow_html=True)
    table = "".join(f"<tr><td><b>{k}</b></td><td>{v}</td></tr>" for k, v in rows)
    right.markdown(win("Record.txt", f'<table class="rec">{table}<tr><td><b>Predicted by AI</b></td><td>{pred}</td></tr></table>', "📄"), unsafe_allow_html=True)
    right.markdown(advice_window(recs, pred), unsafe_allow_html=True)

# ---------------- welcome window ----------------
n, p = len(df), int((df.Result == "Pass").sum())
bar = '<div class="prog">' + "<i></i>" * int(p / n * 24) + "</div>"
welcome = (f'<div style="display:flex;gap:14px;align-items:center"><div class="pic sunken">{img("broken", 150)}</div><div style="flex:1">'
           f'<p><b>Welcome to the Intelligent Student Support System!</b></p>'
           f'<p>Class pass rate: <b>{p}</b> of <b>{n}</b> students passed ({p / n * 100:.0f}%) &nbsp;|&nbsp; <b>{n - p}</b> failed</p>{bar}</div></div>')
st.markdown(win("Student Support System v1.0 (AI Lab).exe", welcome, "🖥️"), unsafe_allow_html=True)

t1, t2, t3 = st.tabs(["📁 Student Finder", "💬 Chat.exe", "🧪 What-If Lab"])

# ---------------- tab 1: student finder ----------------
with t1:
    flt = st.radio("Show students who:", ["All", "Pass", "Fail"], horizontal=True)
    sub = df if flt == "All" else df[df.Result == flt]
    st.dataframe(sub[["Student_ID", "Name", "Result", "Performance"]], hide_index=True, height=190)
    choice = st.selectbox("Pick a student (type to search):", (sub.Student_ID + " - " + sub.Name).tolist())
    r = df[df.Student_ID == choice.split(" - ")[0]].iloc[0]
    recs = get_recommendations(r.Attendance_Percent, r.Assignment_Marks, r.Test_Marks, r.Study_Hours_Per_Week)
    pred = predict_performance(r.Attendance_Percent, r.Assignment_Marks, r.Test_Marks, r.Study_Hours_Per_Week)
    rows = [("Student ID", r.Student_ID), ("Name", r.Name), ("Attendance", f"{r.Attendance_Percent}%"),
            ("Assignment", f"{r.Assignment_Marks} / 20"), ("Test", f"{r.Test_Marks} / 30"),
            ("Study hours / week", r.Study_Hours_Per_Week), ("Result (dataset)", r.Result), ("Performance (dataset)", r.Performance)]
    show_student(r.Result == "Pass", r.Student_ID, r.Name, r.Performance, pred, rows, recs)

# ---------------- tab 2: chatbot ----------------
INTENT_STICKER = {"greeting": "nerd", "failed_test": "motivation", "improve_marks": "glasses",
                  "study_tips": "glasses", "thanks_bye": "thumbs", "fallback": "sadcat"}
if "chat" not in st.session_state:
    st.session_state.chat = [("bot", chatbot("hello"), "nerd")]
with t2:
    box = st.container()
    with st.form("chat_form", clear_on_submit=True):
        q = st.text_input("Type your question and press Send:", placeholder="How can I improve my marks?")
        sent = st.form_submit_button("Send ➤")
    if sent and q.strip():
        st.session_state.chat.append(("you", q, ""))
        st.session_state.chat.append(("bot", chatbot(q), INTENT_STICKER.get(get_intent(q), "")))
    msgs = ""
    for who, text, st_key in st.session_state.chat:
        if who == "you":
            msgs += f"<p><b>You:</b> {html.escape(text)}</p>"
        else:
            msgs += f'<div style="display:flex;gap:8px;align-items:center"><div>{img(st_key, 70) if st_key else ""}</div><p><b>Bot:</b> {html.escape(text)}</p></div>'
    box.markdown(win("Chat.exe", f'<div class="sunken chat">{msgs}</div>', "💬"), unsafe_allow_html=True)

# ---------------- tab 3: what-if lab ----------------
with t3:
    c = st.columns(4)
    att = c[0].slider("Attendance %", 0, 100, 70)
    asg = c[1].slider("Assignment /20", 0, 20, 12)
    tst = c[2].slider("Test /30", 0, 30, 18)
    hrs = c[3].slider("Study hours / week", 0.0, 20.0, 7.0, 0.5)
    recs = get_recommendations(att, asg, tst, hrs)
    pred = predict_performance(att, asg, tst, hrs)
    passed = (asg + tst >= 25) and att >= 60   # pass rule from the dataset's Data_Dictionary
    rows = [("Attendance", f"{att}%"), ("Assignment", f"{asg} / 20"), ("Test", f"{tst} / 30"), ("Study hours / week", hrs),
            ("Pass rule", "Assignment + Test >= 25 and Attendance >= 60")]
    show_student(passed, "NEW", "Imaginary Student", pred, pred, rows, recs)

st.markdown(f'<div class="task"><span class="start">🪟 Start</span><span>💾 Student Support System.exe &nbsp;&nbsp; 🕒 {datetime.datetime.now():%H:%M}</span></div>', unsafe_allow_html=True)
