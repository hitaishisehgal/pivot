import httpx
from streamlit.proto.TextInput_pb2 import TextInput as TextInputProto
from streamlit.testing.v1 import AppTest


def test_each_role_portal_opens_without_frontend_errors(monkeypatch):
    app_path="app/streamlit_app.py"
    for role in ("student","educator","admin"):
        user={"user_id":"sample-user","username":"sample","display_name":"Sample User","role":role,"student_id":"sample_001" if role=="student" else None}

        def fake_request(method,url,**kwargs):
            path=url.split("8000",1)[-1]
            if path=="/auth/setup/status": data={"setup_required":False}
            elif path=="/auth/me": data=user
            elif path=="/student/overview": data={"profile":{"recent_predictions":[{"class_name":"Satisfactory","grade":6.8,"disagreement":True,"created_at":"2026-01-01T00:00:00+00:00","mode":"full","features":{}}]},"attendance_summary":{"recorded":0,"present":0,"absent":0,"percentage":None},"assignment_summary":{"total":0,"pending":0,"completed":0},"attendance":[],"academic_records":[],"classes":[]}
            elif path=="/educator/overview": data={"classes":[],"student_count":0,"latest_predictions":0,"support_counts":{},"attendance_summary":{},"assignment_summary":{}}
            elif path=="/educator/classes": data={"classes":[]}
            elif path=="/admin/overview": data={"users":{},"classes":0,"latest_predictions":0,"performance":{},"system":{"artifacts":True}}
            else: data={}
            return httpx.Response(200,json=data,request=httpx.Request(method,url))

        monkeypatch.setattr(httpx,"request",fake_request)
        app=AppTest.from_file(app_path,default_timeout=20)
        app.session_state["pivot_access_token"]="test-token"
        app.run()
        assert not app.exception, f"{role} portal raised: {[e.message for e in app.exception]}"
        if role=="student": assert any("Mixed estimate" in item.value for item in app.markdown)
        pages={
            "student":["Student Home","My Performance","Study Habits","My Attendance","My Assignments","Improvement Plan","My Profile"],
            "educator":["Educator Overview","My Classes","Student Management","Attendance Management","Marks & Assessments","Batch Predictions","Academic Insights","Educator Profile"],
            "admin":["Admin Overview","User Management","Class Management","Academic Management","Institutional Analytics","Batch Predictions","Model Monitoring","Settings"],
        }[role]
        for page in pages[1:]:
            key="nav-"+page.lower().replace(" ","-")
            app.button(key=key).click().run()
            assert not app.exception, f"{role} page {page} raised: {[e.message for e in app.exception]}"
        app.session_state["pivot_student_result"]={"grade":18}
        app.session_state["student-form-age"]=18
        app.button(key="nav-sign-out").click().run()
        assert "pivot_student_result" not in app.session_state
        assert "student-form-age" not in app.session_state


def test_login_validation_native_password_visibility_and_help_links(monkeypatch):
    def fake_request(method,url,**kwargs):
        path=url.split("8000",1)[-1]
        data={"setup_required":False} if path=="/auth/setup/status" else {"detail":"Those sign-in details do not match an active account."}
        status=200 if path=="/auth/setup/status" else 401
        return httpx.Response(status,json=data,request=httpx.Request(method,url))

    monkeypatch.setattr(httpx,"request",fake_request)
    app=AppTest.from_file("app/streamlit_app.py",default_timeout=20).run()
    assert not app.exception
    app.button(key="auth-submit").click().run()
    assert any("username" in item.value.lower() for item in app.warning)
    app.text_input(key="auth-username").set_value("learner").run()
    password=app.text_input(key="auth-password")
    assert password.proto.type==TextInputProto.PASSWORD
    assert "eye icon" in password.proto.help
    password.set_value("correct-horse-battery").run()
    assert app.session_state["auth-password"]=="correct-horse-battery"
    app.button(key="auth-submit").click().run()
    assert any("do not match" in item.value.lower() for item in app.error)
    app.button(key="auth-signup").click().run()
    assert any("accounts are created" in item.value.lower() for item in app.info)
    app.button(key="auth-forgot").click().run()
    assert any("self-service password reset" in item.value.lower() for item in app.info)


def test_login_routes_successful_user_to_existing_role_portal(monkeypatch):
    user={"user_id":"educator-1","username":"teacher","display_name":"Taylor Teacher","role":"educator"}
    calls=[]

    def fake_request(method,url,**kwargs):
        path=url.split("8000",1)[-1]
        calls.append((path,kwargs.get("json")))
        if path=="/auth/setup/status": data={"setup_required":False}
        elif path=="/auth/login": data={"access_token":"signed-session-token","user":user,"token_type":"bearer"}
        elif path=="/auth/me": data=user
        elif path=="/educator/overview": data={"classes":[],"student_count":0,"latest_predictions":0,"support_counts":{},"attendance_summary":{},"assignment_summary":{}}
        elif path=="/educator/classes": data={"classes":[]}
        else: data={}
        return httpx.Response(200,json=data,request=httpx.Request(method,url))

    monkeypatch.setattr(httpx,"request",fake_request)
    app=AppTest.from_file("app/streamlit_app.py",default_timeout=20).run()
    app.text_input(key="auth-username").set_value("teacher").run()
    app.text_input(key="auth-password").set_value("long-enough-password").run()
    app.radio(key="auth-role").set_value("educator").run()
    app.checkbox(key="auth-remember").check().run()
    app.button(key="auth-submit").click().run()
    assert not app.exception, [item.message for item in app.exception]
    assert app.session_state["pivot_user"]["role"]=="educator"
    assert app.session_state["workspace-page"]=="Educator Overview"
    login_payload=next(payload for path,payload in calls if path=="/auth/login")
    assert login_payload["remember_me"] is True
