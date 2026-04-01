from flask import Flask, request
import ute

app = Flask(__name__)

# -------------------- HOME --------------------
@app.route("/")
def home():
    return """
<h1 style='color:#2c3e50'>💰 UTE SYSTEM DASHBOARD</h1>
<div style='display:flex; gap:15px; flex-wrap:wrap'>
    <a href='/register' class='button'>Register User</a>
    <a href='/login' class='button'>Login</a>
    <a href='/admin' class='button'>Admin Dashboard</a>
</div>

<style>
body { font-family: Arial; background:#f4f4f9; padding:20px; }
a.button {
    display:inline-block;
    padding:12px 20px;
    margin:5px;
    background:#3498db;
    color:white;
    text-decoration:none;
    border-radius:8px;
    font-weight:bold;
}
a.button:hover { background:#2980b9; }
</style>
"""

# -------------------- REGISTER --------------------
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        ute.register_user(
            request.form["name"],
            request.form["role"],
            request.form["bank"],
            request.form["email"],
            request.form["password"]
        )
        return "User registered! <br><a href='/'>Home</a>"
    return """
<h2>Register User</h2>
<form method="post">
Name:<br><input name="name"><br>
Role:<br>
<select name="role">
<option value="employee">Employee</option>
<option value="employer">Employer</option>
</select><br>
Bank Account:<br><input name="bank"><br>
Email:<br><input name="email"><br>
Password:<br><input type="password" name="password"><br>
<input type="submit" value="Register">
</form>
"""

# -------------------- LOGIN --------------------
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = ute.find_user_by_email(request.form["email"])
        if user and user["password"] == request.form["password"]:
            if user["role"] == "employer":
                return f"""
<h2>Welcome {user['name']} (Employer)</h2>
<a href='/add_job?name={user['name']}' class='button'>Add Job</a>
<a href='/my_jobs?name={user['name']}' class='button'>My Jobs</a>
<a href='/' class='button'>Home</a>
"""
            else:
                return f"""
<h2>Welcome {user['name']} (Employee)</h2>
<a href='/jobs' class='button'>View Jobs</a>
<a href='/apply?name={user['name']}' class='button'>Apply</a>
<a href='/balance?name={user['name']}' class='button'>My Balance</a>
<a href='/' class='button'>Home</a>
"""
        return "Wrong login credentials <br><a href='/'>Home</a>"
    return """
<h2>Login</h2>
<form method="post">
Email:<br><input name="email"><br>
Password:<br><input type="password" name="password"><br>
<input type="submit" value="Login">
</form>
"""

# -------------------- ADD JOB --------------------
@app.route("/add_job", methods=["GET","POST"])
def add_job():
    employer = request.args.get("name")
    if request.method == "POST":
        ute.add_job(
            request.form["title"],
            request.form["skills"].split(","),
            float(request.form["salary"]),
            request.form["location"],
            employer
        )
        return "Job added! <br><a href='/'>Home</a>"
    return f"""
<h2>Add Job ({employer})</h2>
<form method="post">
Title:<br><input name="title"><br>
Skills (comma-separated):<br><input name="skills"><br>
Salary:<br><input name="salary"><br>
Location:<br><input name="location"><br>
<input type="submit" value="Add Job">
</form>
"""

# -------------------- VIEW JOBS --------------------
@app.route("/jobs")
def jobs():
    html = "<h2>All Jobs</h2><ul>"
    for j in ute.list_jobs():
        html += f"<li>{j['title']} - {j['salary']} - Employer: {j['employer']}</li>"
    html += "</ul><a href='/' class='button'>Home</a>"
    return html

# -------------------- APPLY --------------------
@app.route("/apply", methods=["GET","POST"])
def apply():
    name = request.args.get("name")
    if request.method == "POST":
        ute.apply_to_job(name, request.form["job"])
        return "Applied successfully! <br><a href='/'>Home</a>"

    options = ""
    for j in ute.list_jobs():
        options += f"<option value='{j['title']}'>{j['title']}</option>"
    return f"""
<h2>Apply Job ({name})</h2>
<form method="post">
<select name="job">{options}</select><br>
<input type="submit" value="Apply">
</form>
"""

# -------------------- EMPLOYEE BALANCE --------------------
@app.route("/balance")
def balance():
    name = request.args.get("name")
    html = ""
    for u in ute.list_users():
        if u["name"] == name:
            html += f"<h2>{name}'s Balance</h2>"
            html += f"<p style='color:green;'>Total Received: {u['total_received']}</p>"
            html += "<h3>Transactions:</h3><ul>"
            for t in ute.transactions:
                if t["from"] == name or t["to"] == name:
                    color = "green" if t["to"] == name else "red"
                    html += f"<li style='color:{color}'>{t['from']} → {t['to']}: {t['amount']} ({t['type']})</li>"
            html += "</ul>"
    html += "<a href='/' class='button'>Home</a>"
    return html

# -------------------- EMPLOYER JOBS --------------------
@app.route("/my_jobs")
def my_jobs():
    employer = request.args.get("name")
    html = f"<h2>{employer}'s Jobs</h2><ul>"
    for j in ute.list_jobs():
        if j["employer"] == employer:
            html += f"<li>{j['title']} - {j['salary']} - Applicants: {', '.join(j['applicants'])}</li>"
    html += "</ul><a href='/' class='button'>Home</a>"
    return html

# -------------------- ADMIN DASHBOARD --------------------
@app.route("/admin")
def admin_dashboard():
    html = "<h2>ADMIN DASHBOARD</h2>"
    html += f"<p>Total Users: {len(ute.list_users())}</p>"
    html += f"<p>Total Jobs: {len(ute.list_jobs())}</p>"
    html += f"<p>Admin Total Money: <span style='color:green'>{ute.admin_account['total_received']}</span></p>"

    html += "<h3>Transactions:</h3><ul>"
    for t in ute.transactions:
        color = "green" if t["to"] == "admin" else "red"
        html += f"<li style='color:{color}'>{t['from']} → {t['to']}: {t['amount']} ({t['type']})</li>"
    html += "</ul>"

    html += "<h3>All Users:</h3><ul>"
    for u in ute.list_users():
        html += f"<li>{u['name']} ({u['role']}) - Total Received: {u['total_received']}</li>"
    html += "</ul><h3>All Jobs:</h3><ul>"
    for j in ute.list_jobs():
        html += f"<li>{j['title']} - {j['salary']} - Employer: {j['employer']} - Applicants: {', '.join(j['applicants'])}</li>"
    html += "</ul><a href='/' class='button'>Home</a>"
    return html

# -------------------- START AUTO UPDATE --------------------
ute.start_auto_update(30)  # every 30 seconds demo

# -------------------- RUN --------------------
if __name__ == "__main__":
    app.run(debug=True)