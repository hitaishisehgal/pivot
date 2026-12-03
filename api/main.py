from datetime import datetime, timezone
import hashlib
import json
import logging
import math
import os
from pathlib import Path
from uuid import uuid4
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import JSONResponse
from bson import ObjectId
from pymongo.errors import PyMongoError
from api.auth import allow_roles, hash_password, issue_token, public_user, verify_password
from api.schemas import (PredictionRequest, BatchRequest, StudentProfileRequest, LoginRequest,
    AdminSetupRequest, UserCreateRequest, UserUpdateRequest, ClassCreateRequest, ClassUpdateRequest, ClassAssignmentRequest,
    AttendanceSaveRequest, AcademicRecordRequest, ProfileUpdateRequest)
from api.services import predictor, mongo_collection

load_dotenv(os.getenv("PIVOT_ENV_FILE",".env"),override=False)
if not os.getenv("MONGODB_URI") and Path("atlas-credentials.env").exists():
    load_dotenv("atlas-credentials.env",override=False)

app=FastAPI(title="PIVOT API",version="1.0.0",description="DNN-first student performance research prototype")
logger=logging.getLogger(__name__)

@app.exception_handler(PyMongoError)
async def database_error_handler(request,exc):
    logger.warning("Database request failed (%s)",type(exc).__name__)
    return JSONResponse(status_code=503,content={"detail":"Database storage is temporarily unavailable."})

def serialize_mongo(value):
    """Convert nested BSON values into JSON-safe Python values."""
    if isinstance(value,ObjectId): return str(value)
    if isinstance(value,datetime): return value.isoformat()
    if isinstance(value,dict): return {str(key):serialize_mongo(item) for key,item in value.items() if key!="_id"}
    if isinstance(value,(list,tuple)): return [serialize_mongo(item) for item in value]
    return value

def prediction_fingerprint(record):
    identity={"student_id":record.get("student_id"),"mode":record.get("mode"),
        "model_version":record.get("model_version") or record.get("model"),"features":record.get("features",{})}
    payload=json.dumps(identity,sort_keys=True,separators=(",",":"),default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

def unique_prediction_history(history):
    unique=[]
    seen=set()
    for item in history:
        # Only collapse records when their submitted inputs are known and identical.
        features=item.get("features")
        if not isinstance(features,dict):
            unique.append(item)
            continue
        key=prediction_fingerprint(item)
        if key in seen: continue
        seen.add(key)
        unique.append(item)
    return unique

def persist_prediction_record(result,features,history_collection,profiles_collection=None,cohort=None):
    record_id=uuid4().hex
    history_record={key:value for key,value in result.items() if key not in {"record_id","history_saved"}}
    history_record["record_id"]=record_id
    history_record["features"]={key:value for key,value in features.items()}
    history_record["input_hash"]=prediction_fingerprint(history_record)
    history_record["history_saved"]=True
    history_collection.insert_one(history_record)
    student_id=result.get("student_id")
    if student_id:
        if profiles_collection is None: raise RuntimeError("Student profile storage is unavailable")
        profiles_collection.update_one({"student_id":student_id},{"$pull":{"recent_predictions":{"input_hash":history_record["input_hash"]}}})
        profiles_collection.update_one(
            {"student_id":student_id},
            {
                "$set":{"last_seen":result["created_at"]},
                "$setOnInsert":{"student_id":student_id,"created_at":result["created_at"],"cohort":cohort},
                "$push":{"recent_predictions":{"$each":[history_record],"$sort":{"created_at":-1},"$slice":20}},
            },
            upsert=True,
        )
    result["record_id"]=record_id
    result["history_saved"]=True

def get_collection(name):
    try: collection=mongo_collection(name)
    except Exception as exc: raise HTTPException(503,"Database storage is unavailable.") from exc
    if collection is None: raise HTTPException(503,"Database storage is not configured.")
    return collection

def can_access_student(user,student_id):
    if user.get("role")=="admin": return True
    if user.get("role")=="student": return user.get("student_id")==student_id
    if user.get("role")=="educator":
        return get_collection("classes").find_one({"educator_ids":user["user_id"],"student_ids":student_id}) is not None
    return False

def require_student_access(user,student_id):
    if not can_access_student(user,student_id):
        raise HTTPException(403,"You do not have permission to access this student.")

@app.get("/health")
def health(): return {"status":"ok","api":"PIVOT","artifacts":predictor.root.exists()}

@app.get("/auth/setup/status")
def auth_setup_status():
    try:
        users=get_collection("users")
        return {"setup_required":users.count_documents({})==0}
    except HTTPException: raise
    except Exception as exc: raise HTTPException(503,"Account storage is unavailable.") from exc

@app.post("/auth/setup")
def auth_setup(request:AdminSetupRequest):
    if not request.display_name.strip(): raise HTTPException(422,"Please enter your name.")
    users=get_collection("users")
    if users.count_documents({}): raise HTTPException(409,"Initial administrator setup is already complete.")
    locks=get_collection("auth_bootstrap")
    try:
        from pymongo import ReturnDocument
        locks.find_one_and_update({"_id":"initial-admin","claimed":{"$ne":True}},
            {"$set":{"claimed":True,"claimed_at":datetime.now(timezone.utc).isoformat()}},upsert=True,return_document=ReturnDocument.AFTER)
    except Exception as exc: raise HTTPException(409,"Initial administrator setup is already in progress or complete.") from exc
    user={"user_id":uuid4().hex,"username":request.username.lower(),"display_name":request.display_name.strip(),
        "role":"admin","password_hash":hash_password(request.password),"active":True,
        "created_at":datetime.now(timezone.utc).isoformat()}
    try:
        users.create_index("username",unique=True)
        users.insert_one(user)
    except Exception as exc:
        locks.delete_one({"_id":"initial-admin"})
        raise HTTPException(409,"Could not create the administrator account. Check that the username is available.") from exc
    return {"access_token":issue_token(user),"token_type":"bearer","user":public_user(user)}

@app.post("/auth/login")
def auth_login(request:LoginRequest):
    users=get_collection("users")
    user=users.find_one({"username":request.username.lower()})
    if not user or not user.get("active") or user.get("role")!=request.role or not verify_password(request.password,user.get("password_hash")):
        raise HTTPException(401,"Those sign-in details do not match an active account.")
    lifetime=30*24*60*60 if request.remember_me else 8*60*60
    return {"access_token":issue_token(user,lifetime_seconds=lifetime),"token_type":"bearer","user":public_user(user)}

@app.get("/auth/me")
def auth_me(user=Depends(allow_roles("student","educator","admin"))): return public_user(user)

@app.patch("/auth/profile")
def auth_update_profile(request:ProfileUpdateRequest,user=Depends(allow_roles("student","educator","admin"))):
    name=request.display_name.strip()
    if not name: raise HTTPException(422,"Please enter your name.")
    get_collection("users").update_one({"user_id":user["user_id"]},{"$set":{"display_name":name}})
    return {**public_user(user),"display_name":name}

@app.post("/admin/users")
def admin_create_user(request:UserCreateRequest,admin=Depends(allow_roles("admin"))):
    if not request.display_name.strip(): raise HTTPException(422,"Please enter a display name.")
    if request.role=="student" and not request.student_id:
        raise HTTPException(422,"Student accounts need a student profile ID.")
    users=get_collection("users")
    if request.role=="student" and users.find_one({"student_id":request.student_id,"role":"student"}):
        raise HTTPException(409,"That student profile ID is already linked to an account.")
    user={"user_id":uuid4().hex,"username":request.username.lower(),"display_name":request.display_name.strip(),
        "role":request.role,"password_hash":hash_password(request.password),"active":True,
        "student_id":request.student_id,"created_at":datetime.now(timezone.utc).isoformat()}
    try:
        users.create_index("username",unique=True)
        users.insert_one(user)
    except Exception as exc: raise HTTPException(409,"That username is already in use.") from exc
    if request.student_id:
        get_collection("student_profiles").update_one({"student_id":request.student_id},
            {"$setOnInsert":{"student_id":request.student_id,"created_at":user["created_at"]}},upsert=True)
    return public_user(user)

@app.get("/admin/users")
def admin_list_users(admin=Depends(allow_roles("admin"))):
    users=list(get_collection("users").find({}, {"_id":0,"password_hash":0}).sort("created_at",1))
    return {"users":serialize_mongo(users)}

@app.patch("/admin/users/{user_id}/active")
def admin_set_user_active(user_id:str,active:bool,admin=Depends(allow_roles("admin"))):
    if user_id==admin["user_id"] and not active: raise HTTPException(400,"You cannot deactivate your own administrator account.")
    result=get_collection("users").update_one({"user_id":user_id},{"$set":{"active":active}})
    if not result.matched_count: raise HTTPException(404,"Account not found.")
    return {"user_id":user_id,"active":active}

@app.put("/admin/users/{user_id}")
def admin_update_user(user_id:str,request:UserUpdateRequest,admin=Depends(allow_roles("admin"))):
    users=get_collection("users"); existing=users.find_one({"user_id":user_id})
    if not existing: raise HTTPException(404,"Account not found.")
    updates=request.model_dump(exclude_unset=True)
    if not updates: raise HTTPException(422,"Add at least one account change.")
    if "role" in updates and updates["role"] is None: raise HTTPException(422,"Choose a valid account role.")
    if "display_name" in updates:
        updates["display_name"]=updates["display_name"].strip()
        if not updates["display_name"]: raise HTTPException(422,"Please enter a display name.")
    if user_id==admin["user_id"] and updates.get("role",existing.get("role"))!=existing.get("role"):
        raise HTTPException(400,"You cannot change your own administrator role.")
    next_role=updates.get("role",existing.get("role")); old_student=existing.get("student_id")
    old_role=existing.get("role")
    if next_role=="student":
        next_student=updates.get("student_id",old_student)
        if not next_student: raise HTTPException(422,"Student accounts need a student profile ID.")
        if old_role=="student" and next_student!=old_student:
            raise HTTPException(400,"A linked student ID cannot be changed. Create a new student account to preserve record ownership.")
        duplicate=users.find_one({"student_id":next_student,"role":"student","user_id":{"$ne":user_id}})
        if duplicate: raise HTTPException(409,"That student profile ID is already linked to another account.")
        updates["student_id"]=next_student
        get_collection("student_profiles").update_one({"student_id":next_student},{"$setOnInsert":{"student_id":next_student,"created_at":datetime.now(timezone.utc).isoformat()}},upsert=True)
    else:
        updates["student_id"]=None
    if old_role!=next_role:
        if old_role=="student" and old_student:
            get_collection("classes").update_many({"student_ids":old_student},{"$pull":{"student_ids":old_student}})
        elif old_role=="educator":
            get_collection("classes").update_many({"educator_ids":user_id},{"$pull":{"educator_ids":user_id}})
    updates["updated_at"]=datetime.now(timezone.utc).isoformat()
    users.update_one({"user_id":user_id},{"$set":updates})
    updated=users.find_one({"user_id":user_id},{"_id":0,"password_hash":0})
    return serialize_mongo(updated)

@app.post("/admin/classes")
def admin_create_class(request:ClassCreateRequest,admin=Depends(allow_roles("admin"))):
    if not request.name.strip() or not request.subject.strip() or not request.academic_year.strip():
        raise HTTPException(422,"Class name, subject and academic year are required.")
    now=datetime.now(timezone.utc).isoformat()
    record={"class_id":uuid4().hex,"name":request.name.strip(),"subject":request.subject.strip(),
        "academic_year":request.academic_year.strip(),"educator_ids":[],"student_ids":[],"created_at":now}
    get_collection("classes").insert_one(record)
    return serialize_mongo(record)

@app.put("/admin/classes/{class_id}")
def admin_update_class(class_id:str,request:ClassUpdateRequest,admin=Depends(allow_roles("admin"))):
    values={key:value.strip() for key,value in request.model_dump().items()}
    if not all(values.values()): raise HTTPException(422,"Class name, subject and academic year are required.")
    result=get_collection("classes").update_one({"class_id":class_id},{"$set":{**values,"updated_at":datetime.now(timezone.utc).isoformat()}})
    if not result.matched_count: raise HTTPException(404,"Class not found.")
    return {"class_id":class_id,"updated":True}

@app.get("/admin/classes")
def admin_list_classes(admin=Depends(allow_roles("admin"))):
    return {"classes":serialize_mongo(list(get_collection("classes").find({}, {"_id":0}).sort("name",1)))}

def assign_user_to_class(class_id,user_id,role):
    user=get_collection("users").find_one({"user_id":user_id,"active":True})
    if not user or user.get("role")!=role: raise HTTPException(404,f"Active {role} account not found.")
    field="educator_ids" if role=="educator" else "student_ids"
    result=get_collection("classes").update_one({"class_id":class_id},{"$addToSet":{field:user_id if role=="educator" else user["student_id"]}})
    if not result.matched_count: raise HTTPException(404,"Class not found.")
    return {"class_id":class_id,"user_id":user_id,"role":role}

@app.delete("/admin/classes/{class_id}/educators/{user_id}")
def admin_remove_educator(class_id:str,user_id:str,admin=Depends(allow_roles("admin"))):
    result=get_collection("classes").update_one({"class_id":class_id},{"$pull":{"educator_ids":user_id}})
    if not result.matched_count: raise HTTPException(404,"Class not found.")
    return {"class_id":class_id,"user_id":user_id,"removed":True}

@app.delete("/admin/classes/{class_id}/students/{user_id}")
def admin_remove_student(class_id:str,user_id:str,admin=Depends(allow_roles("admin"))):
    user=get_collection("users").find_one({"user_id":user_id,"role":"student"})
    if not user: raise HTTPException(404,"Student account not found.")
    result=get_collection("classes").update_one({"class_id":class_id},{"$pull":{"student_ids":user.get("student_id")}})
    if not result.matched_count: raise HTTPException(404,"Class not found.")
    return {"class_id":class_id,"user_id":user_id,"removed":True}

@app.post("/admin/classes/{class_id}/educators")
def admin_assign_educator(class_id:str,request:ClassAssignmentRequest,admin=Depends(allow_roles("admin"))):
    return assign_user_to_class(class_id,request.user_id,"educator")

@app.post("/admin/classes/{class_id}/students")
def admin_assign_student(class_id:str,request:ClassAssignmentRequest,admin=Depends(allow_roles("admin"))):
    return assign_user_to_class(class_id,request.user_id,"student")

@app.get("/educator/classes")
def educator_classes(educator=Depends(allow_roles("educator"))):
    classes=list(get_collection("classes").find({"educator_ids":educator["user_id"]},{"_id":0}).sort("name",1))
    return {"classes":serialize_mongo(classes)}

@app.get("/student/overview")
def student_overview(student=Depends(allow_roles("student"))):
    student_id=student.get("student_id")
    if not student_id: raise HTTPException(403,"This student account is not linked to a student profile.")
    profile=get_collection("student_profiles").find_one({"student_id":student_id},{"_id":0}) or {"student_id":student_id}
    attendance=list(get_collection("attendance").find({"student_id":student_id},{"_id":0}).sort("date",-1).limit(100))
    records=list(get_collection("academic_records").find({"student_id":student_id},{"_id":0}).sort("created_at",-1).limit(100))
    total=len(attendance); present=sum(item.get("status")=="present" for item in attendance)
    assignments=[item for item in records if item.get("kind")=="assignment"]
    pending=sum(item.get("status")=="pending" for item in assignments)
    classes=list(get_collection("classes").find({"student_ids":student_id},{"_id":0,"class_id":1,"name":1,"subject":1}))
    return serialize_mongo({"student":public_user(student),"profile":profile,"attendance":attendance,"academic_records":records,
        "attendance_summary":{"recorded":total,"present":present,"absent":total-present,"percentage":round(100*present/total) if total else None},
        "assignment_summary":{"total":len(assignments),"pending":pending,"completed":len(assignments)-pending},"classes":classes})

@app.get("/educator/overview")
def educator_overview(educator=Depends(allow_roles("educator"))):
    classes=list(get_collection("classes").find({"educator_ids":educator["user_id"]},{"_id":0}))
    student_ids=sorted({sid for classroom in classes for sid in classroom.get("student_ids",[])})
    profiles=list(get_collection("student_profiles").find({"student_id":{"$in":student_ids}},{"_id":0})) if student_ids else []
    latest=[]
    for profile in profiles:
        history=unique_prediction_history([item for item in profile.get("recent_predictions",[]) if item.get("student_id")==profile.get("student_id")])
        if history: latest.append(history[0])
    attendance=list(get_collection("attendance").find({"class_id":{"$in":[c["class_id"] for c in classes]}},{"_id":0})) if classes else []
    records=list(get_collection("academic_records").find({"class_id":{"$in":[c["class_id"] for c in classes]}},{"_id":0})) if classes else []
    labels={"At Risk":"May need support","Satisfactory":"Steady","Strong":"Strong"}
    counts={"May need support":0,"Steady":0,"Strong":0,"Review estimate":0} if latest else {}
    for item in latest:
        label="Review estimate" if item.get("disagreement") else labels.get(item.get("class_name"),"Unavailable")
        counts[label]=counts.get(label,0)+1
    present=sum(item.get("status")=="present" for item in attendance)
    assignments=[item for item in records if item.get("kind")=="assignment"]
    return {"classes":serialize_mongo(classes),"student_count":len(student_ids),"latest_predictions":len(latest),
        "support_counts":counts,"attendance_summary":{"recorded":len(attendance),"present":present,"percentage":round(100*present/len(attendance)) if attendance else None},
        "assignment_summary":{"total":len(assignments),"pending":sum(r.get("status")=="pending" for r in assignments)}}

@app.get("/admin/overview")
def admin_overview(admin=Depends(allow_roles("admin"))):
    users=get_collection("users"); profiles=get_collection("student_profiles"); classes=get_collection("classes")
    counts={role:users.count_documents({"role":role,"active":True}) for role in ("student","educator","admin")}
    records=list(profiles.find({}, {"_id":0,"recent_predictions":1}))
    latest=[]
    for profile in records:
        if profile.get("recent_predictions"):
            latest.append(max(profile["recent_predictions"],key=lambda item:item.get("created_at","")))
    performance={name:sum(not item.get("disagreement") and item.get("class_name")==name for item in latest) for name in ("At Risk","Satisfactory","Strong")}
    performance["Review estimate"]=sum(bool(item.get("disagreement")) for item in latest)
    health_status=health()
    health_status["database"]="connected"
    return {"users":counts,"classes":classes.count_documents({}),"latest_predictions":len(latest),
        "performance":performance,"system":health_status}

def require_class_access(user,class_id):
    query={"class_id":class_id}
    if user.get("role")=="educator": query["educator_ids"]=user["user_id"]
    record=get_collection("classes").find_one(query,{"_id":0})
    if record is None: raise HTTPException(404,"Class not found or you are not assigned to it.")
    return record

@app.get("/educator/classes/{class_id}/students")
def educator_class_students(class_id:str,educator=Depends(allow_roles("educator","admin"))):
    classroom=require_class_access(educator,class_id)
    ids=classroom.get("student_ids",[])
    profiles=list(get_collection("student_profiles").find({"student_id":{"$in":ids}},{"_id":0}).sort("student_id",1))
    return {"class":classroom,"students":serialize_mongo(profiles)}

@app.post("/educator/classes/{class_id}/attendance")
def educator_save_attendance(class_id:str,request:AttendanceSaveRequest,educator=Depends(allow_roles("educator"))):
    classroom=require_class_access(educator,class_id)
    try: datetime.strptime(request.date,"%Y-%m-%d")
    except ValueError as exc: raise HTTPException(422,"Enter a valid attendance date.") from exc
    student_ids=[record.student_id for record in request.records]
    if len(student_ids)!=len(set(student_ids)): raise HTTPException(422,"Each student can appear only once in an attendance update.")
    allowed=set(classroom.get("student_ids",[]))
    if any(record.student_id not in allowed for record in request.records):
        raise HTTPException(403,"Attendance can only be recorded for students in this class.")
    collection=get_collection("attendance")
    now=datetime.now(timezone.utc).isoformat()
    for record in request.records:
        collection.update_one({"class_id":class_id,"date":request.date,"student_id":record.student_id},
            {"$set":{"status":record.status,"updated_at":now,"updated_by":educator["user_id"]},
             "$setOnInsert":{"created_at":now}},upsert=True)
    return {"saved":len(request.records),"date":request.date}

@app.get("/educator/classes/{class_id}/attendance")
def educator_get_attendance(class_id:str,date:str|None=None,educator=Depends(allow_roles("educator","admin"))):
    classroom=require_class_access(educator,class_id)
    query={"class_id":class_id}
    if date: query["date"]=date
    records=list(get_collection("attendance").find(query,{"_id":0}).sort([("date",-1),("student_id",1)]).limit(1000))
    return {"class":classroom,"attendance":serialize_mongo(records)}

@app.post("/educator/classes/{class_id}/records")
def educator_add_academic_record(class_id:str,request:AcademicRecordRequest,educator=Depends(allow_roles("educator"))):
    classroom=require_class_access(educator,class_id)
    if request.student_id not in set(classroom.get("student_ids",[])):
        raise HTTPException(403,"This student is not assigned to your class.")
    if not request.title.strip(): raise HTTPException(422,"Enter an item name.")
    if not math.isfinite(request.score) or not math.isfinite(request.max_score) or request.score>request.max_score: raise HTTPException(422,"Enter a valid score that does not exceed the maximum score.")
    if request.due_date:
        try: datetime.strptime(request.due_date,"%Y-%m-%d")
        except ValueError as exc: raise HTTPException(422,"Enter the due date as YYYY-MM-DD.") from exc
    record={"record_id":uuid4().hex,"class_id":class_id,"student_id":request.student_id,
        **request.model_dump(),"entered_by":educator["user_id"],"created_at":datetime.now(timezone.utc).isoformat()}
    get_collection("academic_records").insert_one(record)
    return serialize_mongo(record)

@app.get("/educator/classes/{class_id}/records")
def educator_class_records(class_id:str,educator=Depends(allow_roles("educator","admin"))):
    classroom=require_class_access(educator,class_id)
    records=list(get_collection("academic_records").find({"class_id":class_id},{"_id":0}).sort("created_at",-1).limit(1000))
    return {"class":classroom,"records":serialize_mongo(records)}

@app.put("/educator/classes/{class_id}/records/{record_id}")
def educator_update_academic_record(class_id:str,record_id:str,request:AcademicRecordRequest,educator=Depends(allow_roles("educator"))):
    classroom=require_class_access(educator,class_id)
    if request.student_id not in set(classroom.get("student_ids",[])):
        raise HTTPException(403,"This student is not assigned to your class.")
    if not request.title.strip(): raise HTTPException(422,"Enter an item name.")
    if not math.isfinite(request.score) or not math.isfinite(request.max_score) or request.score>request.max_score: raise HTTPException(422,"Enter a valid score that does not exceed the maximum score.")
    if request.due_date:
        try: datetime.strptime(request.due_date,"%Y-%m-%d")
        except ValueError as exc: raise HTTPException(422,"Enter the due date as YYYY-MM-DD.") from exc
    values=request.model_dump(); values["title"]=request.title.strip(); values.update({"updated_at":datetime.now(timezone.utc).isoformat(),"updated_by":educator["user_id"]})
    result=get_collection("academic_records").update_one({"record_id":record_id,"class_id":class_id},{"$set":values})
    if not result.matched_count: raise HTTPException(404,"Academic record not found.")
    return {"record_id":record_id,"updated":True}

@app.delete("/educator/classes/{class_id}/records/{record_id}")
def educator_delete_academic_record(class_id:str,record_id:str,educator=Depends(allow_roles("educator"))):
    require_class_access(educator,class_id)
    result=get_collection("academic_records").delete_one({"record_id":record_id,"class_id":class_id})
    if not result.deleted_count: raise HTTPException(404,"Academic record not found.")
    return {"record_id":record_id,"deleted":True}

@app.get("/admin/attendance")
def admin_attendance(admin=Depends(allow_roles("admin"))):
    rows=list(get_collection("attendance").find({}, {"_id":0}).sort("date",-1).limit(2000))
    return {"attendance":serialize_mongo(rows)}

@app.get("/admin/academic-records")
def admin_academic_records(admin=Depends(allow_roles("admin"))):
    rows=list(get_collection("academic_records").find({}, {"_id":0}).sort("created_at",-1).limit(2000))
    return {"records":serialize_mongo(rows)}

def predict(request):
    try: result=predictor.predict_one(request.mode,request.features,request.model)
    except (RuntimeError,ValueError,KeyError) as exc: raise HTTPException(422,str(exc)) from exc
    result["created_at"]=datetime.now(timezone.utc).isoformat()
    if request.student_id: result["student_id"]=request.student_id
    result["history_saved"]=False
    try:
        history_collection=mongo_collection("prediction_history")
        if history_collection is not None:
            profiles_collection=mongo_collection("student_profiles") if request.student_id else None
            persist_prediction_record(result,request.features,history_collection,profiles_collection)
    except Exception as exc:
        # Prediction is the primary operation; history persistence is optional.
        logger.warning("Prediction succeeded, but MongoDB history persistence failed (%s)",type(exc).__name__)
    return result

@app.post("/predict")
def predict_route(request:PredictionRequest,user=Depends(allow_roles("student","educator","admin"))):
    if user.get("role")=="student":
        own_id=user.get("student_id")
        if not own_id: raise HTTPException(403,"This account is not linked to a student profile.")
        if request.student_id and request.student_id!=own_id: raise HTTPException(403,"You can only save predictions to your own profile.")
        request.student_id=own_id
    elif request.student_id:
        require_student_access(user,request.student_id)
    return predict(request)

@app.post("/predict/batch")
def batch(request:BatchRequest,user=Depends(allow_roles("educator","admin"))):
    records=[]
    student_ids=[]
    for i,record in enumerate(request.records):
        try:
            raw_student_id=record.get("student_id")
            student_id=str(raw_student_id).strip() if raw_student_id is not None else ""
            if student_id.lower() in {"","nan","none","null"}:
                raise HTTPException(422,f"Record {i}: student_id is required.")
            StudentProfileRequest(student_id=student_id)
            if user.get("role")=="educator": require_student_access(user,student_id)
            features={key:value for key,value in record.items() if key!="student_id"}
            validated=PredictionRequest(mode=request.mode,model=request.model,features=features)
            records.append(validated.features)
            student_ids.append(student_id)
        except HTTPException: raise
        except Exception as exc: raise HTTPException(422,f"Record {i}: {exc}") from exc
    if len(student_ids)!=len(set(student_ids)):
        raise HTTPException(422,"Each student ID can appear only once in a batch.")
    try:
        outputs=predictor.predict_batch(request.mode,records,request.model)
    except Exception as exc: raise HTTPException(422,f"Batch prediction failed: {exc}") from exc
    history_collection=profiles_collection=None
    try:
        history_collection=mongo_collection("prediction_history")
        profiles_collection=mongo_collection("student_profiles") if history_collection is not None else None
    except Exception as exc:
        history_collection=profiles_collection=None
        logger.warning("Batch predictions succeeded, but MongoDB history storage is unavailable (%s)",type(exc).__name__)
    for student_id,features,output in zip(student_ids,records,outputs):
        output["student_id"]=student_id
        output["created_at"]=datetime.now(timezone.utc).isoformat()
        output["history_saved"]=False
        if history_collection is not None:
            try: persist_prediction_record(output,features,history_collection,profiles_collection,cohort="Batch import")
            except Exception as exc: logger.warning("Batch prediction history failed for %s (%s)",student_id,type(exc).__name__)
    return {"mode":request.mode,"count":len(outputs),"predictions":outputs}

@app.get("/students")
def students(limit:int=100,user=Depends(allow_roles("educator","admin"))):
    try:
        coll=mongo_collection("student_profiles")
        if coll is None: return {"students":[],"message":"MONGODB_URI is not configured"}
        query={}
        if user.get("role")=="educator":
            classes=list(get_collection("classes").find({"educator_ids":user["user_id"]},{"student_ids":1,"_id":0}))
            allowed_ids=sorted({sid for classroom in classes for sid in classroom.get("student_ids",[])})
            query={"student_id":{"$in":allowed_ids}}
        items=list(coll.find(query, {"_id":0}).sort("last_seen",-1).limit(min(limit,500)))
        return {"students":serialize_mongo(items)}
    except Exception as exc: raise HTTPException(503,f"MongoDB unavailable: {type(exc).__name__}") from exc

@app.post("/students")
def save_student(profile:StudentProfileRequest,user=Depends(allow_roles("student","educator","admin"))):
    try:
        if user.get("role")=="student" and user.get("student_id")!=profile.student_id:
            raise HTTPException(403,"You can only update your own profile.")
        if user.get("role")=="educator": require_student_access(user,profile.student_id)
        coll=mongo_collection("student_profiles")
        if coll is None: raise HTTPException(503,"MONGODB_URI is not configured")
        now=datetime.now(timezone.utc).isoformat()
        coll.update_one({"student_id":profile.student_id},{"$set":{"cohort":profile.cohort,"last_seen":now},"$setOnInsert":{"created_at":now}},upsert=True)
        return {"student_id":profile.student_id,"cohort":profile.cohort,"last_seen":now}
    except HTTPException: raise
    except Exception as exc: raise HTTPException(503,f"MongoDB unavailable: {type(exc).__name__}") from exc

@app.get("/students/{student_id}")
def student_detail(student_id:str,user=Depends(allow_roles("student","educator","admin"))):
    try:
        require_student_access(user,student_id)
        profile=mongo_collection("student_profiles").find_one({"student_id":student_id},{"_id":0})
        if profile is None: raise HTTPException(404,"Student profile not found")
        profile["recent_predictions"]=unique_prediction_history([item for item in profile.get("recent_predictions",[]) if item.get("student_id")==student_id])
        return serialize_mongo(profile)
    except HTTPException: raise
    except Exception as exc: raise HTTPException(503,f"MongoDB unavailable: {type(exc).__name__}") from exc

@app.get("/students/{student_id}/history")
def student_history(student_id:str,limit:int=100,user=Depends(allow_roles("student","educator","admin"))):
    try:
        require_student_access(user,student_id)
        profile=mongo_collection("student_profiles").find_one({"student_id":student_id},{"_id":0})
        if profile is None: raise HTTPException(404,"Student profile not found")
        stored_history=[item for item in profile.get("recent_predictions",[]) if item.get("student_id")==student_id]
        history=unique_prediction_history(stored_history)[:min(limit,500)]
        if len(history)<len(stored_history):
            mongo_collection("student_profiles").update_one({"student_id":student_id},{"$set":{"recent_predictions":history}})
        return {"student_id":student_id,"history":serialize_mongo(history)}
    except HTTPException: raise
    except Exception as exc: raise HTTPException(503,f"MongoDB unavailable: {type(exc).__name__}") from exc
