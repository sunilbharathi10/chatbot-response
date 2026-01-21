from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

# RAG import
from rag import rag_answer

# ------------------------------
# Flask App
# ------------------------------
app = Flask(__name__)
app.secret_key = "supersecretkey123"

# ------------------------------
# Database configuration
# ------------------------------
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# ------------------------------
# User model
# ------------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# Create DB
with app.app_context():
    db.create_all()

# ------------------------------
# GATE Questions (Rule-based KB)
# ------------------------------
gate_questions = {

    # Digital Logic
    "the 2’s complement of 101100":
        "To find the 2’s complement, first take 1’s complement and add 1. "
        "101100 → 010011 + 1 = 010100.",

    "full adder inputs":
        "A full adder has three inputs: A, B and Carry-in (Cin).",

    "jk flip flop toggles when":
        "A JK flip-flop toggles when J = 1 and K = 1.",

    "multiplexer also called":
        "A multiplexer is also called a Data Selector.",

    # Data Structures
    "binary search complexity":
        "Binary search has time complexity O(log n).",

    "linked list access time":
        "Accessing an element in a linked list takes O(n) time because traversal is required.",

    "stack order":
        "Stack follows LIFO (Last In First Out).",

    "queue order":
        "Queue follows FIFO (First In First Out).",

    "dfs uses":
        "DFS uses stack or recursion.",

    "bfs uses":
        "BFS uses queue."
}

# ------------------------------
# Chatbot Logic (RULE + RAG)
# ------------------------------
def gate_bot(msg):
    q = msg.lower()

    # 1️⃣ Rule-based matching
    for key in gate_questions:
        if key in q:
            return f"Answer: {gate_questions[key]}"

    # 2️⃣ Greetings
    if any(word in q for word in ["hi", "hello", "vanakkam"]):
        return "Vanakkam da mapla 🤺"

    # 3️⃣ General GATE info
    if "what is gate" in q:
        return "GATE is a national level exam for higher studies and PSU jobs."

    if "syllabus" in q:
        return "GATE syllabus includes Engineering Maths, Aptitude and Core Subject."

    # 4️⃣ RAG fallback (PDF / vector search)
    try:
        rag_response = rag_answer(msg)
        if rag_response:
            return f"Answer (from documents): {rag_response}"
    except Exception as e:
        print("RAG Error:", e)

    return "Sorry, I couldn’t find the answer."

# ------------------------------
# Routes
# ------------------------------

@app.route("/")
def home():
    if "user_id" in session:
        return render_template("index.html", username=session["username"])
    return redirect(url_for("login"))

# ------------------------------
# Login
# ------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["username"] = user.username
            return redirect(url_for("home"))

        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")

# ------------------------------
# Signup
# ------------------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if User.query.filter_by(username=username).first():
            return render_template("signup.html", error="Username already exists")

        hashed_pw = generate_password_hash(password)
        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("signup.html")

# ------------------------------
# Logout
# ------------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ------------------------------
# Chat API
# ------------------------------
@app.route("/chat", methods=["POST"])
def chat():
    if "user_id" not in session:
        return jsonify({"reply": "Please login first!"})

    data = request.get_json()
    user_msg = data.get("message", "")
    reply = gate_bot(user_msg)

    return jsonify({"reply": reply})

# ------------------------------
# Run Server
# ------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=6677)
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

# -------- RAG IMPORT --------
from rag import rag_answer   # uses FAISS + LLaMA (Ollama)

# ------------------------------
# Flask App
# ------------------------------
app = Flask(__name__)
app.secret_key = "supersecretkey123"

# ------------------------------
# Database configuration
# ------------------------------
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# ------------------------------
# User model
# ------------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# Create DB
with app.app_context():
    db.create_all()

# ------------------------------
# GATE Rule-based Knowledge Base
# ------------------------------
gate_questions = {

    # Digital Logic
    "2’s complement of 101100":
        "1’s complement = 010011, add 1 → 010100.",

    "full adder inputs":
        "A full adder has three inputs: A, B and Carry-in (Cin).",

    "jk flip flop toggles":
        "JK flip-flop toggles when J = 1 and K = 1.",

    "multiplexer also called":
        "A multiplexer is also called a Data Selector.",

    # Data Structures
    "binary search complexity":
        "Binary search time complexity is O(log n).",

    "linked list access time":
        "Linked list access time is O(n).",

    "stack order":
        "Stack follows LIFO (Last In First Out).",

    "queue order":
        "Queue follows FIFO (First In First Out).",

    "dfs uses":
        "DFS uses stack or recursion.",

    "bfs uses":
        "BFS uses queue."
}

# ------------------------------
# Chatbot Logic (RULE → RAG)
# ------------------------------
def gate_bot(message: str) -> str:
    q = message.lower().strip()

    # 1️⃣ Greetings
    if any(word in q for word in ["hi", "hello", "vanakkam"]):
        return "Vanakkam da mapla 🤺 GATE doubt kelu!"

    # 2️⃣ Rule-based answers (FAST)
    for key, answer in gate_questions.items():
        if key in q:
            return f"Answer: {answer}"

    # 3️⃣ General GATE info
    if "what is gate" in q:
        return "GATE is a national level exam for M.Tech admissions and PSU jobs."

    if "syllabus" in q:
        return "GATE syllabus includes Engineering Mathematics, Aptitude and Core subjects."

    # 4️⃣ RAG fallback (PDF + FAISS + LLaMA)
    try:
        rag_resp = rag_answer(message)
        if rag_resp and rag_resp.strip():
            return rag_resp
    except Exception as e:
        print("RAG Error:", e)

    return "Sorry, answer document-la available illa 😕"

# ------------------------------
# Routes
# ------------------------------
@app.route("/")
def home():
    if "user_id" in session:
        return render_template("index.html", username=session["username"])
    return redirect(url_for("login"))

# ------------------------------
# Login
# ------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["username"] = user.username
            return redirect(url_for("home"))

        return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")

# ------------------------------
# Signup
# ------------------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if User.query.filter_by(username=username).first():
            return render_template("signup.html", error="Username already exists")

        hashed_pw = generate_password_hash(password)
        user = User(username=username, password=hashed_pw)
        db.session.add(user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("signup.html")

# ------------------------------
# Logout
# ------------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ------------------------------
# Chat API
# ------------------------------
@app.route("/chat", methods=["POST"])
def chat():
    if "user_id" not in session:
        return jsonify({"reply": "Please login first!"})

    data = request.get_json()
    user_msg = data.get("message", "")

    reply = gate_bot(user_msg)
    return jsonify({"reply": reply})

# ------------------------------
# Run Server
# ------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=6677)
