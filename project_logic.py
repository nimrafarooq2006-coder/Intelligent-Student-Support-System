# Same logic as Project_Notebook.ipynb (copied from its cells), so the dashboard matches the marked project.
import os, re
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AI_Lab_Student_Dataset.xlsx")
df = pd.read_excel(DATA_FILE, sheet_name="Students")
FEATURES = ["Attendance_Percent", "Assignment_Marks", "Test_Marks", "Study_Hours_Per_Week"]
TARGET = "Performance"
X, y = df[FEATURES], df[TARGET]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
model = DecisionTreeClassifier(criterion="gini", max_depth=4, random_state=42)
model.fit(X_train, y_train)

# ---- Module 2: expert system (notebook cell 9) ----
def get_recommendations(attendance, assignment, test, study_hours):
    # Expert system: apply IF-ELSE rules and return a list of (rule_id, recommendation).
    recs = []
    weaknesses = 0          # counts how many weak areas we find (used by R7)

    # R1 / R2 : attendance rules
    if attendance < 60:
        recs.append(("R1", "Your attendance is below the required 60%. Attend all classes, otherwise you may fail."))
        weaknesses += 1
    elif attendance < 75:
        recs.append(("R2", "Your attendance is low. Try to reach 75% or more."))

    # R3 : assignment rule
    if assignment < 10:
        recs.append(("R3", "Your assignment marks are low. Submit every assignment on time and review the feedback."))
        weaknesses += 1

    # R4 : test rule
    if test < 15:
        recs.append(("R4", "Your test marks are low. Revise your weak topics and solve practice tests and past papers."))
        weaknesses += 1

    # R5 : combined marks rule (passing line from the data dictionary)
    if assignment + test < 25:
        recs.append(("R5", "Your combined marks are below the passing line of 25/50. Seek help from your teacher."))

    # R6 : study hours rule
    if study_hours < 5:
        recs.append(("R6", "You study less than 5 hours per week. Increase it to at least 8 hours with a timetable."))
        weaknesses += 1

    # R7 : multiple weaknesses
    if weaknesses >= 3:
        recs.append(("R7", "You have several weak areas. Meet your academic advisor and make a recovery plan."))

    # R8 : excellent student
    if attendance >= 90 and assignment >= 16 and test >= 24:
        recs.append(("R8", "Excellent work! Keep it up and consider helping classmates through peer tutoring."))

    # Default message when nothing fired
    if len(recs) == 0:
        recs.append(("R0", "No major weakness found. Keep following your current routine."))

    return recs


def print_recommendations(recs):
    for rule_id, text in recs:
        print(f"  [{rule_id}] {text}")

# ---- Module 3: predict function (notebook cell 21) ----
def predict_performance(attendance, assignment, test, study_hours):
    # Predict the performance class of one student with the trained model.
    new_student = pd.DataFrame([[attendance, assignment, test, study_hours]], columns=FEATURES)
    return model.predict(new_student)[0]



# ---- Module 4: chatbot (notebook cell 22) ----
def clean_text(text):
    # Basic NLP preprocessing: lowercase, drop apostrophes, remove punctuation, trim spaces.
    text = text.lower()
    text = text.replace("'", "")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# Each intent = (intent name, list of regex patterns, response).  Order matters.
CHATBOT_RULES = [
    # --- 4 query-response pairs from the course handout ---
    ("improve_marks",
     [r"\b(improve|increase|boost|raise|better)\b.*\b(marks|grades|grade|score|scores|results|result|performance)\b"],
     "Practice regularly and revise your weak topics."),

    ("what_is_attendance",
     [r"\b(what is|whats|what does|define|meaning of|explain)\b.*\battendance\b",
      r"\battendance\b.*\bmean(s|ing)?\b"],
     "Attendance represents your class participation."),

    ("study_tips",
     [r"\bstudy\b.*\b(tips|tip|advice|techniques|methods|plan|habits)\b",
      r"\b(tips|tip|advice)\b.*\bstud(y|ying)\b",
      r"\bhow (should|do|can) i study\b"],
     "Make a timetable and practice daily."),

    # "pass" is checked before "fail" so that 'how can I pass' gets the passing criteria
    ("pass_criteria",
     [r"\b(pass|passing)\b"],
     "To pass, your assignment and test marks must add up to at least 25 out of 50, and your attendance must be at least 60%."),

    ("failed_test",
     [r"\b(fail|failed|failing)\b"],
     "Identify weak topics and seek academic support."),

    # --- extra intents ---
    ("exam_preparation",
     [r"\b(prepare|preparation|revise|revision)\b.*\b(exam|exams|test|tests|paper|papers|quiz)\b"],
     "Start early, revise one topic at a time, and solve past papers under timed conditions."),

    ("time_management",
     [r"\b(time management|manage (my )?time|manage my study time|procrastinat\w*|too busy)\b"],
     "Split your day into fixed study slots, set small daily goals, and keep your phone away while studying."),

    ("expert_system",
     [r"\bexpert system\b"],
     "An expert system is an AI program that uses IF-THEN rules written by humans to give advice, like this system's recommendation module."),

    ("decision_tree",
     [r"\bdecision tree\b"],
     "A decision tree is a machine learning model that asks a series of yes/no questions about the data to reach a prediction."),

    ("greeting",
     [r"^(hi|hello|hey|salam|assalam o alaikum|assalamualaikum|good (morning|afternoon|evening))\b"],
     "Hello! I am your student support assistant. Ask me about improving marks, attendance, study tips or passing criteria."),

    ("thanks_bye",
     [r"\b(thanks|thank you|thankyou|bye|goodbye|see you)\b"],
     "You are welcome! Good luck with your studies."),
]

FALLBACK = ("Sorry, I did not understand that. Try asking about improving marks, attendance, "
            "study tips, passing criteria or exam preparation.")


def get_intent(query):
    # Return the name of the first intent whose pattern matches the query.
    cleaned = clean_text(query)
    for intent, patterns, response in CHATBOT_RULES:
        for pattern in patterns:
            if re.search(pattern, cleaned):
                return intent
    return "fallback"


def chatbot(query):
    # Return the chatbot's reply to a student query.
    intent = get_intent(query)
    for name, patterns, response in CHATBOT_RULES:
        if name == intent:
            return response
    return FALLBACK


def chat_loop():
    # Simple interactive chat. Type 'exit' or 'quit' to stop.
    print("Student Chatbot is ready. Type 'exit' or 'quit' to stop.")
    while True:
        query = input("You : ")
        if clean_text(query) in ("exit", "quit"):
            print("Bot : Goodbye! Study well.")
            break
        print("Bot :", chatbot(query))

# ---- Integration advice (notebook cell 25) ----
# Advice that depends on the ML prediction
CATEGORY_ADVICE = {
    "Poor": "Predicted performance is POOR. Meet your teacher or academic advisor this week and follow a weekly recovery plan.",
    "Average": "Predicted performance is AVERAGE. You are close to improving. Focus on your one or two weakest areas first.",
    "Good": "Predicted performance is GOOD. Keep your routine and work on your weakest component to reach Excellent.",
    "Excellent": "Predicted performance is EXCELLENT. Maintain your habits and help classmates to deepen your own learning.",
}
WEAKNESS_RULES = ["R1", "R2", "R3", "R4", "R5", "R6"]


