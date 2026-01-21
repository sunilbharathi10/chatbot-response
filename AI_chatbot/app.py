from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecretkey123"  # Required for session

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

# Create the database
with app.app_context():
    db.create_all()

# ------------------------------
# GATE Questions
# ------------------------------
# ----------------------------------------------------
# 100+ GATE Questions with Long Answers
# ----------------------------------------------------
gate_questions= {
    # --- Digital Logic ---
    "the 2’s complement of 101100": (
        "To find the 2’s complement of a binary number, first find the 1’s complement "
        "by flipping all bits, then add 1. For 101100: "
        "1’s complement = 010011, adding 1 gives 010100."
    ),
    "full adder inputs": (
        "A full adder is a combinational circuit with three inputs: "
        "A, B, and Cin (carry in). It produces Sum and Cout (carry out)."
    ),
    "boolean expression a + a'b": (
        "Using Boolean algebra: A + A'B = A + B. This simplifies the logic expression."
    ),
    "jk flip flop toggles when": (
        "A JK flip-flop toggles its state when both J=1 and K=1 at the triggering clock edge."
    ),
    "gray code for 7": (
        "Decimal 7 in binary is 0111. To convert to 4-bit Gray code: first bit same, "
        "next bits XOR with previous binary bit: result = 0100."
    ),
    "multiplexer also called": (
        "A multiplexer is also called a Data Selector because it selects one input "
        "from multiple data inputs based on select lines."
    ),
    "ripple counter flip flop": (
        "A ripple counter uses T flip-flops (or JK configured as T) connected in series. "
        "The output of one flip-flop triggers the next."
    ),
    "minterms for 4 variables": (
        "For 4 variables, the number of minterms = 2^4 = 16. Each minterm represents "
        "a unique combination of input variables."
    ),
    "mod 10 counter flip flops": (
        "A modulo-10 (decade) counter requires 4 flip-flops to count 0 to 9 (10 states)."
    ),
    "fan in means": (
        "Fan-in of a logic gate is the maximum number of inputs that the gate can handle. "
        "For example, a 2-input AND gate has fan-in of 2."
    ),
    "xor true when": (
        "XOR (exclusive OR) output is true only when its two inputs are different."
    ),

    # --- Control Systems ---
    "transfer function": (
        "Transfer function of a system is the ratio of Laplace transform of output "
        "to input assuming zero initial conditions. TF(s) = Laplace(Output)/Laplace(Input)."
    ),
    "type 1 system step error": (
        "A type 1 system has one integrator in open loop. "
        "Its steady-state error for a step input is zero."
    ),
    "phase margin improves": (
        "Increasing phase margin improves the stability of the control system by "
        "reducing overshoot and oscillations."
    ),
    "system stable when poles": (
        "A continuous-time system is stable if all poles of its transfer function "
        "lie in the left half of the s-plane (negative real part)."
    ),
    "damping ratio 1": (
        "Damping ratio ζ = 1 corresponds to a critically damped system, "
        "which returns to equilibrium fastest without oscillation."
    ),
    "bode plot decrease": (
        "Each pole in a Bode magnitude plot contributes a slope of -20 dB/decade."
    ),
    "nyquist plot is used for": (
        "Nyquist plot is used to assess the stability of a closed-loop control system "
        "from its open-loop frequency response."
    ),

    # --- Signals & Systems ---
    "unit step derivative": (
        "The derivative of a unit step function u(t) is the unit impulse function δ(t)."
    ),
    "convolution in time": (
        "Convolution in time domain corresponds to multiplication in frequency domain. "
        "It combines two signals to produce output of LTI systems."
    ),
    "nyquist rate for 8 khz": (
        "Nyquist rate = 2 * maximum frequency. For 8 kHz signal, Nyquist rate = 16 kHz."
    ),
    "fourier transform of delta": (
        "The Fourier transform of δ(t) is 1 for all frequencies, representing equal spectrum."
    ),
    "band limited reconstruction": (
        "A band-limited signal can be reconstructed from samples using sinc interpolation "
        "if sampled above Nyquist rate."
    ),

    # --- Communications ---
    "bpsk symbols": (
        "Binary Phase Shift Keying (BPSK) has 2 symbols: 0 and 1, represented by two phases."
    ),
    "qpsk bandwidth": (
        "Quadrature PSK (QPSK) carries 2 bits per symbol, so its bandwidth is same as BPSK for same bit rate."
    ),
    "fm more than am": (
        "Frequency modulation (FM) is more resistant to noise than amplitude modulation (AM)."
    ),
    "snr stands for": (
        "SNR = Signal to Noise Ratio, a measure of signal quality relative to noise."
    ),
    "pcm uses": (
        "PCM (Pulse Code Modulation) digitizes analog signals using quantization and coding."
    ),
    "quantization noise decreases when": (
        "Increasing the number of bits per sample reduces quantization noise."
    ),

    # --- C Programming / Data Structures ---
    "binary search complexity": (
        "Binary search operates on sorted arrays, dividing search space by 2 each time, "
        "giving O(log n) complexity."
    ),
    "quicksort worst case": (
        "Worst case occurs when pivot is always max or min element, "
        "resulting in O(n^2) complexity."
    ),
    "stack order": (
        "Stack uses Last-In-First-Out (LIFO) order. Last element pushed is first popped."
    ),
    "queue order": (
        "Queue uses First-In-First-Out (FIFO) order. First element enqueued is first dequeued."
    ),
    "hash table search": (
        "Average search in a hash table is O(1), assuming good hash function and low collisions."
    ),
    "linked list access time": (
        "Accessing element by index in linked list is O(n) since traversal from head is needed."
    ),
    "dfs uses": (
        "Depth First Search uses stack or recursion to traverse graph deeply first."
    ),
    "bfs uses": (
        "Breadth First Search uses queue to explore all neighbors before moving deeper."
    ),
}

# ------------------------------
# Chatbot logic
# ------------------------------
def gate_bot(msg):
    q = msg.lower()
    
    # Quiz match
    for key in gate_questions:
        if key in q:
            return f"Answer: {gate_questions[key]}"

    # Greetings
    if any(greet in q for greet in ["hi", "hello", "vanakkam"]):
        return "vanakkam da mapla🤺."

    # General chat
    if "what is gate" in q:
        return "GATE is a national level exam to test engineering concepts for higher studies and jobs."
    if "syllabus" in q:
        return "GATE syllabus includes Engineering Maths + Aptitude + Core Subject."
    if "marks" in q:
        return "GATE is for 100 marks: 15 GA + 13 EM + 72 Subject."
    if "pattern" in q:
        return "GATE contains MCQ, MSQ and NAT question types."

    return "Sorry, I’m still learning. Try asking GATE syllabus, marks, pattern, or quiz questions."

# ------------------------------
# Routes
# ------------------------------

# Home / Chat page (only if logged in)
@app.route("/")
def home():
    if "user_id" in session:
        return render_template("index.html", username=session["username"])
    return redirect(url_for("login"))

# Login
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

# Sign Up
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

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# Chat endpoint
@app.route("/chat", methods=["POST"])
def chat():
    if "user_id" not in session:
        return jsonify({"reply": "Please login first!"})
    data = request.get_json()
    user_msg = data.get("message", "")
    bot_reply = gate_bot(user_msg)
    return jsonify({"reply": bot_reply})

# Run server
if __name__ == "__main__":
    app.run(debug=True, port=6677)
