import hashlib, json, os

USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")

def load_users():
    return json.load(open(USERS_FILE)) if os.path.exists(USERS_FILE) else {}

def save_users(users):
    json.dump(users, open(USERS_FILE, "w"), indent=2)

def hashpw(password):
    return hashlib.sha256(password.encode()).hexdigest()