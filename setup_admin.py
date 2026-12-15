from app import create_app
from getpass import getpass
from werkzeug.security import generate_password_hash
app=create_app()
with app.app_context():
    db=app.db()
    if db.execute("SELECT 1 FROM users WHERE role='admin'").fetchone(): raise SystemExit('Admin already exists.')
    name=input('Admin username: ').strip(); password=getpass('Admin password (minimum 8 characters): ')
    if not name or len(password)<8: raise SystemExit('Invalid credentials.')
    db.execute("INSERT INTO users(username,password,role) VALUES(?,?,'admin')",(name,generate_password_hash(password))); db.commit(); print('Administrator created.')
