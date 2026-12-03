from fastapi.testclient import TestClient

from api import auth, main
from api.auth import hash_password, verify_password


class FakeUsers:
    def __init__(self, user): self.user=user
    def find_one(self, query, projection=None):
        if query.get("username")==self.user["username"] or query.get("user_id")==self.user["user_id"]:
            return {k:v for k,v in self.user.items() if not projection or not projection.get(k)}
        return None


class SetupUsers(FakeUsers):
    def count_documents(self, query): return int(self.user is not None)
    def create_index(self,*args,**kwargs): return None
    def insert_one(self,user): self.user=user


class FakeLock:
    def find_one_and_update(self,*args,**kwargs): return {"_id":"initial-admin","claimed":True}
    def delete_one(self,*args,**kwargs): return None


def test_password_hash_verification():
    encoded=hash_password("a-long-enough-password")
    assert encoded.startswith("pbkdf2_sha256$")
    assert verify_password("a-long-enough-password",encoded)
    assert not verify_password("wrong-password",encoded)


def test_login_session_and_role_guard(monkeypatch):
    user={"user_id":"student-1","username":"learner","display_name":"Learner","role":"student","student_id":"learner_001","password_hash":hash_password("a-long-enough-password"),"active":True}
    users=FakeUsers(user)
    monkeypatch.setattr(main,"mongo_collection",lambda name: users)
    monkeypatch.setattr(auth,"mongo_collection",lambda name: users)
    client=TestClient(main.app)
    response=client.post("/auth/login",json={"username":"learner","password":"a-long-enough-password","role":"student"})
    assert response.status_code==200
    token=response.json()["access_token"]
    headers={"Authorization":f"Bearer {token}"}
    assert client.get("/auth/me",headers=headers).json()["student_id"]=="learner_001"
    assert client.get("/admin/users",headers=headers).status_code==403
    assert client.post("/auth/login",json={"username":"learner","password":"wrong-password","role":"student"}).status_code==401

    remembered=client.post("/auth/login",json={"username":"learner","password":"a-long-enough-password","role":"student","remember_me":True})
    assert remembered.status_code==200
    token_payload=auth.decode_token(remembered.json()["access_token"])
    assert token_payload["exp"]-token_payload["iat"]==30*24*60*60


def test_first_admin_setup_is_one_time(monkeypatch):
    users=SetupUsers(None); lock=FakeLock()
    monkeypatch.setattr(main,"mongo_collection",lambda name: users if name=="users" else lock)
    client=TestClient(main.app)
    assert client.get("/auth/setup/status").json()=={"setup_required":True}
    response=client.post("/auth/setup",json={"username":"first.admin","display_name":"First Admin","password":"a-strong-password-123"})
    assert response.status_code==200 and response.json()["user"]["role"]=="admin"
    assert "password_hash" not in response.json()["user"]
    assert client.get("/auth/setup/status").json()=={"setup_required":False}
    assert client.post("/auth/setup",json={"username":"second.admin","display_name":"Second Admin","password":"a-strong-password-456"}).status_code==409
