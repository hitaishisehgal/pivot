from fastapi.testclient import TestClient
from api.main import app
from api.schemas import PredictionRequest, StudentProfileRequest, BatchRequest
from src.preprocessing.feature_schema import MODES
from src.data.ingestion import load_dataset

client=TestClient(app)

def test_health(): assert client.get("/health").status_code==200

def test_dnn_is_the_default_prediction_model():
    row=load_dataset().iloc[0].to_dict(); features={k:row[k] for k in MODES["early"]}
    assert PredictionRequest(mode="early",features=features).model=="dnn"

def test_early_input_rejects_grades():
    row=load_dataset().iloc[0].to_dict()
    try: PredictionRequest(mode="early",features=row)
    except Exception: return
    assert False,"early requests must reject G1/G2/G3 extras"

def test_prediction_requires_authenticated_account():
    assert client.post("/predict/batch",json={"mode":"early","records":[]}).status_code==401
    assert client.post("/predict",json={"mode":"full","features":{}}).status_code==401

def test_student_cannot_access_admin_data():
    from api.auth import current_user
    app.dependency_overrides[current_user]=lambda:{"user_id":"student-test","role":"student","active":True}
    try: assert client.get("/admin/users").status_code==403
    finally: app.dependency_overrides.pop(current_user,None)

def test_batch_requires_at_least_one_record():
    try: BatchRequest(mode="early",records=[])
    except Exception: return
    assert False,"batch requests must contain at least one record"

def test_invalid_grade_range_rejected():
    row=load_dataset().iloc[0].to_dict(); row.update({k:row[k] for k in MODES["full"]}); row["G1"]=25
    try: PredictionRequest(mode="full",features={k:row[k] for k in MODES["full"]})
    except Exception: return
    assert False,"grade ranges must be validated before prediction"

def test_prediction_rejects_fractional_ordinal_inputs():
    row=load_dataset().iloc[0].to_dict(); features={k:row[k] for k in MODES["early"]}; features["studytime"]=2.5
    try: PredictionRequest(mode="early",features=features)
    except Exception: return
    assert False,"ordinal input values must be whole numbers"

def test_prediction_rejects_unknown_category_labels():
    row=load_dataset().iloc[0].to_dict(); features={k:row[k] for k in MODES["early"]}; features["school"]="unknown"
    try: PredictionRequest(mode="early",features=features)
    except Exception: return
    assert False,"categorical values must match the UCI feature schema"

def test_batch_rejects_target_leakage():
    row=load_dataset().iloc[0].to_dict(); features={k:row[k] for k in MODES["early"]}; features.update({"student_id":"learner_001","G3":row["G3"]})
    from api.auth import current_user
    app.dependency_overrides[current_user]=lambda:{"user_id":"test-admin","role":"admin","active":True}
    try:
        response=client.post("/predict/batch",json={"mode":"early","records":[features]})
        assert response.status_code==422
    finally: app.dependency_overrides.pop(current_user,None)

def test_batch_requires_unique_student_ids():
    from api.auth import current_user
    row=load_dataset().iloc[0].to_dict(); features={k:row[k] for k in MODES["early"]}
    app.dependency_overrides[current_user]=lambda:{"user_id":"test-admin","role":"admin","active":True}
    try:
        assert client.post("/predict/batch",json={"mode":"early","records":[features]}).status_code==422
        repeated={**features,"student_id":"learner_001"}
        assert client.post("/predict/batch",json={"mode":"early","records":[repeated,repeated]}).status_code==422
    finally: app.dependency_overrides.pop(current_user,None)

def test_student_ids_are_pseudonymous_tokens():
    assert StudentProfileRequest(student_id="learner_001").student_id=="learner_001"
    try: StudentProfileRequest(student_id="student name")
    except Exception: return
    assert False,"student IDs must use the restricted pseudonymous token format"
