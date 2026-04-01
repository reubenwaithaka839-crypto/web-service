# -------------------- UTE Backend --------------------
users = []
jobs = []
admin_account = {"total_received": 0}
transactions = []

def register_user(name, role, bank_account, email, password):
    user = {
        "name": name,
        "role": role,
        "bank_account": bank_account,
        "email": email,
        "password": password,
        "salary": 1000,  # default salary for demo
        "total_received": 0
    }
    users.append(user)
    return user

def find_user_by_email(email):
    for u in users:
        if u["email"] == email:
            return u
    return None

def add_job(title, skills, salary, location, employer):
    job = {
        "title": title,
        "skills": skills,
        "salary": salary,
        "location": location,
        "employer": employer,
        "applicants": []
    }
    jobs.append(job)
    return job

def list_jobs():
    return jobs

def list_users():
    return users

def apply_to_job(employee_name, job_title):
    for j in jobs:
        if j["title"] == job_title:
            j["applicants"].append(employee_name)
            return True
    return False

def start_auto_update(interval_seconds=30):
    import threading, time

    def update():
        while True:
            for u in users:
                if u["role"] == "employee":
                    deduction = u.get("salary", 1000) * 0.1
                    u["total_received"] -= deduction
                    admin_account["total_received"] += deduction
                    transactions.append({
                        "from": u["name"],
                        "to": "admin",
                        "amount": deduction,
                        "type": "deduction"
                    })
                    # Bonus example
                    bonus = 50
                    u["total_received"] += bonus
                    admin_account["total_received"] -= bonus
                    transactions.append({
                        "from": "admin",
                        "to": u["name"],
                        "amount": bonus,
                        "type": "bonus"
                    })
            time.sleep(interval_seconds)

    t = threading.Thread(target=update, daemon=True)
    t.start()