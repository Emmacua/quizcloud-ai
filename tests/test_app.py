from app import create_app
from werkzeug.security import generate_password_hash

def test_workflow(tmp_path):
    cfg={'TESTING':True,'DATABASE':str(tmp_path/'test.db'),'SECRET_KEY':'test-only','DEMO_MODE':True}
    app=create_app(cfg)
    with app.app_context():
        app.db().execute("INSERT INTO users(username,password,role) VALUES(?,?,'admin')",('admin',generate_password_hash('password123'))); app.db().commit()
    admin=app.test_client(); user=app.test_client()
    def post(c,path,**data):
        c.get('/login')
        with c.session_transaction() as s: data['csrf']=s['csrf']
        return c.post(path,data=data)
    assert post(admin,'/login',username='admin',password='password123').status_code==302
    assert post(admin,'/admin/create',username='student',password='password123').status_code==302
    assert post(user,'/login',username='student',password='password123').status_code==302
    assert post(user,'/generate',lesson='A database stores records.').status_code==200
    assert post(user,'/save/1').status_code==302
    assert user.get('/quiz/1').status_code==200
    assert post(user,'/logout').status_code==302
    assert post(user,'/generate',lesson='test').status_code==302
    app=create_app(cfg); user=app.test_client(); admin=app.test_client()
    assert post(user,'/login',username='student',password='password123').status_code==302
    assert user.get('/quiz/1').status_code==200
    assert post(user,'/admin/create',username='bad',password='password123').status_code==403
    assert post(admin,'/login',username='admin',password='password123').status_code==302
    assert post(admin,'/admin/create',username='other',password='password123').status_code==302
    other=app.test_client(); post(other,'/login',username='other',password='password123'); assert other.get('/quiz/1').status_code==404
    with app.app_context(): assert app.db().execute("SELECT 1 FROM users WHERE username='bad'").fetchone() is None
    assert post(admin,'/admin/delete/2').status_code==302
    assert user.get('/quiz/1').status_code==302
    assert post(user,'/login',username='student',password='password123').status_code==200
