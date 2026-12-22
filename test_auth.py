from auth import Accounts
from tempfile import TemporaryDirectory
from pathlib import Path
with TemporaryDirectory() as d:
    a=Accounts(Path(d)/'test.sqlite3')
    a.register('Student One','one@example.com','password123')
    a.register('Student Two','two@example.com','password456')
    u=a.login('ONE@example.com','password123'); assert u
    assert a.login('one@example.com','wrong') is None
    try: a.register('Duplicate','one@example.com','password123')
    except ValueError: pass
    else: raise AssertionError('Duplicate accepted')
    v=a.login('two@example.com','password456'); assert v
    a.save_score(u['id'],80); assert a.scores(v['id'])==[]
    assert Accounts(a.path).scores(u['id'])==[80]
    with a.connect() as db:
        assert db.execute('SELECT digest FROM users WHERE id=?',(u['id'],)).fetchone()[0]!=b'password123'
    print('Account registration, login, wrong password, duplicate email, isolated scores, persistence and password storage checks passed.')
