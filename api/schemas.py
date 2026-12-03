from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from src.preprocessing.feature_schema import CATEGORIES, FEATURES, INTEGER_FEATURES

RANGES={"age":(15,22),"Medu":(0,4),"Fedu":(0,4),"traveltime":(1,4),
    "studytime":(1,4),"failures":(0,4),"famrel":(1,5),"freetime":(1,5),
    "goout":(1,5),"Dalc":(1,5),"Walc":(1,5),"health":(1,5),
    "absences":(0,93),"G1":(0,20),"G2":(0,20)}

class PredictionRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    mode: Literal["full","early"]="full"
    model: Literal["rf","dnn"]="dnn"
    student_id: str | None = Field(default=None,min_length=1,max_length=64,pattern=r"^[A-Za-z0-9_.-]+$")
    features: dict[str,Any]
    @model_validator(mode="after")
    def check_features(self):
        required=set(FEATURES)
        if self.mode=="early": required-={"G1","G2"}
        missing=required-set(self.features)
        extra=set(self.features)-required
        if missing or extra: raise ValueError(f"Feature mismatch; missing={sorted(missing)}, extra={sorted(extra)}")
        if self.mode=="early" and ({"G1","G2"}&set(self.features)): raise ValueError("Early mode must not receive G1/G2")
        normalized=dict(self.features)
        for key,allowed in CATEGORIES.items():
            if key in required and normalized[key] not in allowed:
                raise ValueError(f"{key} must be one of {sorted(allowed)}")
        for key,(lo,hi) in RANGES.items():
            if key in required:
                if isinstance(normalized[key],bool): raise ValueError(f"{key} must be numeric")
                try: value=float(normalized[key])
                except (ValueError,TypeError) as exc: raise ValueError(f"{key} must be numeric") from exc
                if not lo<=value<=hi: raise ValueError(f"{key} must be in [{lo},{hi}]")
                if key in INTEGER_FEATURES and not value.is_integer(): raise ValueError(f"{key} must be a whole number")
                normalized[key]=int(value) if key in INTEGER_FEATURES else value
        self.features=normalized
        return self

class BatchRequest(BaseModel):
    mode: Literal["full","early"]="full"
    model: Literal["rf","dnn"]="dnn"
    records: list[dict[str,Any]]=Field(min_length=1,max_length=500)

class StudentProfileRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    student_id: str=Field(min_length=1,max_length=64,pattern=r"^[A-Za-z0-9_.-]+$")
    cohort: str | None=Field(default=None,max_length=100)

class LoginRequest(BaseModel):
    username: str=Field(min_length=3,max_length=64,pattern=r"^[A-Za-z0-9_.-]+$")
    password: str=Field(min_length=8,max_length=256)
    role: Literal["student","educator","admin"]
    remember_me: bool=False

class ProfileUpdateRequest(BaseModel):
    display_name: str=Field(min_length=1,max_length=100)

class AdminSetupRequest(BaseModel):
    username: str=Field(min_length=3,max_length=64,pattern=r"^[A-Za-z0-9_.-]+$")
    display_name: str=Field(min_length=1,max_length=100)
    password: str=Field(min_length=12,max_length=256)

class UserCreateRequest(BaseModel):
    username: str=Field(min_length=3,max_length=64,pattern=r"^[A-Za-z0-9_.-]+$")
    display_name: str=Field(min_length=1,max_length=100)
    password: str=Field(min_length=12,max_length=256)
    role: Literal["student","educator","admin"]
    student_id: str|None=Field(default=None,min_length=1,max_length=64,pattern=r"^[A-Za-z0-9_.-]+$")

class UserUpdateRequest(BaseModel):
    display_name: str|None=Field(default=None,min_length=1,max_length=100)
    role: Literal["student","educator","admin"]|None=None
    student_id: str|None=Field(default=None,min_length=1,max_length=64,pattern=r"^[A-Za-z0-9_.-]+$")

class ClassCreateRequest(BaseModel):
    name: str=Field(min_length=1,max_length=100)
    subject: str=Field(min_length=1,max_length=100)
    academic_year: str=Field(min_length=4,max_length=20)

class ClassUpdateRequest(BaseModel):
    name: str=Field(min_length=1,max_length=100)
    subject: str=Field(min_length=1,max_length=100)
    academic_year: str=Field(min_length=4,max_length=20)

class ClassAssignmentRequest(BaseModel):
    user_id: str=Field(min_length=1,max_length=64)

class AttendanceItem(BaseModel):
    student_id: str=Field(min_length=1,max_length=64)
    status: Literal["present","absent"]

class AttendanceSaveRequest(BaseModel):
    date: str=Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    records: list[AttendanceItem]=Field(min_length=1,max_length=500)

class AcademicRecordRequest(BaseModel):
    student_id: str=Field(min_length=1,max_length=64)
    title: str=Field(min_length=1,max_length=120)
    kind: Literal["mark","assignment"]
    score: float=Field(ge=0)
    max_score: float=Field(gt=0)
    due_date: str|None=Field(default=None,max_length=30)
    status: Literal["pending","completed"]="completed"
