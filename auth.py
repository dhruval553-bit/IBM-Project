import hashlib
import hmac
import secrets
import sqlite3
import re
from pathlib import Path

class Accounts:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, salt BLOB NOT NULL, digest BLOB NOT NULL);
            CREATE TABLE IF NOT EXISTS scores (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100), created_at TEXT DEFAULT CURRENT_TIMESTAMP);''')
    def connect(self):
        db = sqlite3.connect(self.path)
        db.execute('PRAGMA foreign_keys=ON')
        return db
    @staticmethod
    def digest(password, salt):
        return hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 600000)
    def register(self, name, email, password):
        name, email = name.strip(), email.strip().lower()
        if not name or len(name)>100 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email) or len(email)>254:
            raise ValueError('Enter a valid name and email.')
        if not 8 <= len(password) <= 128:
            raise ValueError('Password must contain 8–128 characters.')
        salt = secrets.token_bytes(32)
        try:
            with self.connect() as db:
                db.execute('INSERT INTO users(name,email,salt,digest) VALUES (?,?,?,?)',(name,email,salt,self.digest(password,salt)))
        except sqlite3.IntegrityError:
            raise ValueError('An account with this email already exists.') from None
    def login(self,email,password):
        if len(password)>128: return None
        with self.connect() as db:
            row=db.execute('SELECT id,name,email,salt,digest FROM users WHERE email=?',(email.strip().lower(),)).fetchone()
        salt = row[3] if row else bytes(32)
        digest = self.digest(password,salt)
        if row and hmac.compare_digest(digest,row[4]):
            return dict(zip(('id','name','email'),row[:3]))
        return None
    def save_score(self,user_id,score):
        with self.connect() as db:
            db.execute('INSERT INTO scores(user_id,score) VALUES (?,?)',(user_id,score))
    def scores(self,user_id):
        with self.connect() as db:
            return [r[0] for r in db.execute('SELECT score FROM scores WHERE user_id=? ORDER BY id',(user_id,))]
