"""
CurricuForge — Flask Backend
Database: SQLite (Python stdlib — zero external DB needed)
"""
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os, json, re, secrets
from datetime import datetime

app = Flask(__name__)
app.secret_key = "curricuforge_secret_2024_changeme"

login_manager = LoginManager(app)
login_manager.login_view = "auth_page"

DB_PATH = os.path.join(os.path.dirname(__file__), "curricuforge.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'educator',
            institution TEXT,
            created TEXT NOT NULL DEFAULT (datetime('now')),
            last_login TEXT
        );
        CREATE TABLE IF NOT EXISTS curricula (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            level TEXT NOT NULL,
            weeks INTEGER NOT NULL,
            focus TEXT,
            mode TEXT,
            data TEXT NOT NULL,
            is_favorite INTEGER DEFAULT 0,
            created TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        """)
    print("Database ready:", DB_PATH)

class User(UserMixin):
    def __init__(self, row):
        self.id = row["id"]; self.name = row["name"]; self.email = row["email"]
        self.role = row["role"]; self.institution = row["institution"]
        self.created = row["created"]; self.last_login = row["last_login"]

@login_manager.user_loader
def load_user(uid):
    with get_db() as db:
        row = db.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    return User(row) if row else None

try:
    import google.generativeai as genai
    KEY = os.environ.get("GEMINI_API_KEY","")
    if KEY:
        genai.configure(api_key=KEY)
        _gem = genai.GenerativeModel("gemini-1.5-flash")
    else: _gem = None
except: _gem = None

def _mock(subject, level, weeks, focus, mode):
    titles=["Foundations & Core Concepts","Applied Theory & Frameworks","Tools & Methodologies",
            "Industry Practices","Case Studies & Analysis","Advanced Topics","Integration Techniques",
            "Emerging Trends","Critical Evaluation","Collaborative Projects","Capstone Project","Final Synthesis"]
    modules=[{"week":i+1,"title":f"Module {i+1}: {titles[i%len(titles)]}",
              "topics":[f"Core concept {i+1}A in {subject}",f"Applied method {i+1}B",f"Industry scenario {i+1}C",f"{focus or 'Domain'} application"],
              "outcomes":[f"Demonstrate {subject} competency {i+1}",f"Apply to {focus or 'real-world'} contexts"],
              "assessments":["Formative Quiz","Practical Assignment","Group Project","Case Study","Lab Exercise","Portfolio Entry"][i%6]}
             for i in range(min(weeks,12))]
    return {"course_title":f"{subject} — {level} Program","duration_weeks":weeks,"level":level,
            "teaching_mode":mode,"description":f"A comprehensive, industry-aligned {level.lower()} program in {subject}{(' focusing on '+focus) if focus else ''}, delivered in {mode.lower()} format. Builds theoretical foundations and practical expertise for real-world application.",
            "learning_outcomes":[f"Demonstrate deep mastery of {subject} principles",f"Apply knowledge to complex {focus or 'industry'} problems",
                "Design solutions using current best practices","Collaborate using professional workflows",
                "Communicate technical concepts to diverse audiences","Critically evaluate and synthesise information",
                "Understand ethical and societal implications of the field"],
            "modules":modules,
            "skills":[subject,"Critical Thinking","Problem Solving","Communication","Collaboration",f"{focus or 'Industry'} Expertise","Research Methods","Data Analysis"],
            "suggested_resources":[{"type":"Textbook","title":f"Fundamentals of {subject}","author":"University Press, 4th Ed"},
                {"type":"Platform","title":"Coursera / edX Specialisations","author":"Online Self-paced"},
                {"type":"Journal","title":f"{subject} Research Quarterly","author":"Peer-reviewed"},
                {"type":"Tool","title":"Industry Simulation Software","author":"Licensed via Institution"},
                {"type":"Video","title":f"{subject} Expert Masterclass","author":"Industry Practitioners"}]}

@app.route("/auth")
def auth_page():
    if current_user.is_authenticated: return redirect(url_for("dashboard"))
    return render_template("auth.html")

@app.route("/api/register", methods=["POST"])
def register():
    d = request.get_json(force=True)
    name=d.get("name","").strip(); email=d.get("email","").strip().lower()
    password=d.get("password",""); role=d.get("role","educator"); inst=d.get("institution","").strip()
    if not all([name,email,password]): return jsonify({"ok":False,"msg":"All fields are required"}),400
    if len(password)<6: return jsonify({"ok":False,"msg":"Password must be at least 6 characters"}),400
    try:
        with get_db() as db:
            db.execute("INSERT INTO users (name,email,password,role,institution) VALUES (?,?,?,?,?)",
                       (name,email,generate_password_hash(password),role,inst))
        return jsonify({"ok":True,"msg":"Account created successfully!"})
    except sqlite3.IntegrityError:
        return jsonify({"ok":False,"msg":"This email is already registered"}),409

@app.route("/api/login", methods=["POST"])
def login():
    d=request.get_json(force=True)
    email=d.get("email","").strip().lower(); password=d.get("password","")
    with get_db() as db:
        row=db.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
        if not row or not check_password_hash(row["password"],password):
            return jsonify({"ok":False,"msg":"Invalid email or password"}),401
        db.execute("UPDATE users SET last_login=? WHERE id=?",
                   (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),row["id"]))
    login_user(User(row),remember=True)
    return jsonify({"ok":True,"redirect":url_for("dashboard")})

@app.route("/logout")
@login_required
def logout():
    logout_user(); return redirect(url_for("auth_page"))

@app.route("/")
def index():
    if current_user.is_authenticated: return redirect(url_for("dashboard"))
    return render_template("landing.html")

@app.route("/dashboard")
@login_required
def dashboard():
    with get_db() as db:
        curricula=db.execute("SELECT id,title,subject,level,weeks,focus,mode,is_favorite,created FROM curricula WHERE user_id=? ORDER BY created DESC",(current_user.id,)).fetchall()
        total=db.execute("SELECT COUNT(*) as c FROM curricula WHERE user_id=?",(current_user.id,)).fetchone()["c"]
        fav=db.execute("SELECT COUNT(*) as c FROM curricula WHERE user_id=? AND is_favorite=1",(current_user.id,)).fetchone()["c"]
    return render_template("dashboard.html",user=current_user,curricula=curricula,total=total,favorites=fav)

@app.route("/forge")
@login_required
def forge_page():
    return render_template("forge.html",user=current_user)

@app.route("/curriculum/<int:cid>")
@login_required
def view_curriculum(cid):
    with get_db() as db:
        row=db.execute("SELECT * FROM curricula WHERE id=? AND user_id=?",(cid,current_user.id)).fetchone()
    if not row: return redirect(url_for("dashboard"))
    return render_template("view_curriculum.html",user=current_user,curriculum=row,data=json.loads(row["data"]))

@app.route("/api/generate",methods=["POST"])
@login_required
def generate():
    d=request.get_json(force=True)
    subject=d.get("subject","").strip(); level=d.get("level","Undergraduate")
    weeks=int(d.get("weeks",12)); focus=d.get("focus","").strip()
    mode=d.get("mode","In-Person"); outcomes=d.get("outcomes","").strip()
    if not subject: return jsonify({"ok":False,"msg":"Subject is required"}),400
    source="mock"
    if _gem:
        prompt=f"""Expert curriculum designer. Generate structured curriculum JSON.
Subject:{subject}|Level:{level}|Weeks:{weeks}|Focus:{focus or 'General'}|Mode:{mode}
Outcomes:{outcomes or 'Standard'}
Return ONLY valid JSON:
{{"course_title":"","duration_weeks":{weeks},"level":"{level}","teaching_mode":"{mode}","description":"","learning_outcomes":["x6"],"modules":[{{"week":1,"title":"","topics":["x4"],"outcomes":["x2"],"assessments":""}}],"skills":["x8"],"suggested_resources":[{{"type":"","title":"","author":""}}]}}
Exactly {weeks} modules. Be specific."""
        try:
            raw=_gem.generate_content(prompt).text
            text=re.sub(r"```(?:json)?\s*","",raw).replace("```","").strip()
            data=json.loads(text); source="gemini"
        except: data=_mock(subject,level,weeks,focus,mode)
    else: data=_mock(subject,level,weeks,focus,mode)
    with get_db() as db:
        cur=db.execute("INSERT INTO curricula (user_id,title,subject,level,weeks,focus,mode,data) VALUES (?,?,?,?,?,?,?,?)",
                       (current_user.id,data.get("course_title","Untitled"),subject,level,weeks,focus,mode,json.dumps(data)))
        cid=cur.lastrowid
    return jsonify({"ok":True,"data":data,"id":cid,"source":source})

@app.route("/api/curriculum/<int:cid>/favorite",methods=["POST"])
@login_required
def toggle_fav(cid):
    with get_db() as db:
        row=db.execute("SELECT is_favorite FROM curricula WHERE id=? AND user_id=?",(cid,current_user.id)).fetchone()
        if not row: return jsonify({"ok":False}),404
        nv=0 if row["is_favorite"] else 1
        db.execute("UPDATE curricula SET is_favorite=? WHERE id=?",(nv,cid))
    return jsonify({"ok":True,"is_favorite":bool(nv)})

@app.route("/api/curriculum/<int:cid>/delete",methods=["POST"])
@login_required
def delete_cur(cid):
    with get_db() as db:
        db.execute("DELETE FROM curricula WHERE id=? AND user_id=?",(cid,current_user.id))
    return jsonify({"ok":True})

@app.route("/api/curriculum/<int:cid>")
@login_required
def get_cur(cid):
    with get_db() as db:
        row=db.execute("SELECT * FROM curricula WHERE id=? AND user_id=?",(cid,current_user.id)).fetchone()
    if not row: return jsonify({"ok":False}),404
    return jsonify({"ok":True,"data":json.loads(row["data"]),"meta":dict(row)})

@app.route("/api/export/<int:cid>")
@login_required
def export_cur(cid):
    with get_db() as db:
        row=db.execute("SELECT * FROM curricula WHERE id=? AND user_id=?",(cid,current_user.id)).fetchone()
    if not row: return jsonify({"ok":False}),404
    c=json.loads(row["data"])
    lines=["╔══════════════════════════════════════════════╗",
           "║       CURRICUFORGE — CURRICULUM REPORT        ║",
           "╚══════════════════════════════════════════════╝","",
           f"Course   : {c.get('course_title','')}",f"Level    : {c.get('level','')}",
           f"Duration : {c.get('duration_weeks','')} Weeks",f"Mode     : {c.get('teaching_mode','')}",
           f"By       : {current_user.name} ({current_user.institution or 'N/A'})",
           f"Date     : {row['created']}","",
           "─── DESCRIPTION ─────────────────────────────",c.get("description",""),"",
           "─── LEARNING OUTCOMES ───────────────────────",
           *[f"  {i+1}. {o}" for i,o in enumerate(c.get("learning_outcomes",[]))],"",
           "─── SKILLS ──────────────────────────────────","  "+" · ".join(c.get("skills",[])),"",
           "─── WEEKLY MODULES ──────────────────────────"]
    for m in c.get("modules",[]):
        lines+=[f"\n  Week {m['week']}: {m['title']}",
                f"  Topics     : {', '.join(m.get('topics',[]))}",
                f"  Assessment : {m.get('assessments','')}","  ────────────────────────────────────────"]
    lines+=["","─── SUGGESTED RESOURCES ─────────────────────",
            *[f"  [{r['type']}] {r['title']} — {r['author']}" for r in c.get("suggested_resources",[])],
            "","Generated by CurricuForge · AI Curriculum Design System"]
    return jsonify({"ok":True,"text":"\n".join(lines),"title":c.get("course_title","Report")})

@app.route("/api/stats")
@login_required
def stats():
    with get_db() as db:
        total=db.execute("SELECT COUNT(*) as c FROM curricula WHERE user_id=?",(current_user.id,)).fetchone()["c"]
        fav=db.execute("SELECT COUNT(*) as c FROM curricula WHERE user_id=? AND is_favorite=1",(current_user.id,)).fetchone()["c"]
        subj=db.execute("SELECT subject,COUNT(*) as c FROM curricula WHERE user_id=? GROUP BY subject ORDER BY c DESC LIMIT 5",(current_user.id,)).fetchall()
        lvl=db.execute("SELECT level,COUNT(*) as c FROM curricula WHERE user_id=? GROUP BY level",(current_user.id,)).fetchall()
    return jsonify({"total":total,"favorites":fav,"subjects":[dict(r) for r in subj],"levels":[dict(r) for r in lvl]})

if __name__=="__main__":
    init_db()
    print("\n🚀 CurricuForge → http://127.0.0.1:5000\n")
    app.run(debug=True,port=5000)
