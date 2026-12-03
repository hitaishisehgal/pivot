"""Password hashing, signed sessions, and role checks for PIVOT."""
import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from fastapi import Depends, Header, HTTPException
from api.services import mongo_collection

_ITERATIONS=310_000
_FALLBACK_SECRET=secrets.token_hex(32)

def _secret():
    # Read at request time because api.main loads .env after importing this module.
    return os.getenv("PIVOT_AUTH_SECRET") or _FALLBACK_SECRET

def _b64(data): return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")
def _unb64(value): return base64.urlsafe_b64decode(value+"="*((4-len(value)%4)%4))

def hash_password(password):
    salt=secrets.token_bytes(16)
    digest=hashlib.pbkdf2_hmac("sha256",password.encode("utf-8"),salt,_ITERATIONS)
    return f"pbkdf2_sha256${_ITERATIONS}${salt.hex()}${digest.hex()}"

def verify_password(password,encoded):
    try:
        algorithm,iterations,salt,digest=encoded.split("$",3)
        if algorithm!="pbkdf2_sha256": return False
        actual=hashlib.pbkdf2_hmac("sha256",password.encode("utf-8"),bytes.fromhex(salt),int(iterations)).hex()
        return hmac.compare_digest(actual,digest)
    except (AttributeError,ValueError,TypeError): return False

def issue_token(user,lifetime_seconds=8*60*60):
    now=int(time.time())
    payload={"sub":user["user_id"],"role":user["role"],"iat":now,"exp":now+lifetime_seconds}
    body=_b64(json.dumps(payload,separators=(",",":"),sort_keys=True).encode("utf-8"))
    signature=_b64(hmac.new(_secret().encode("utf-8"),body.encode("ascii"),hashlib.sha256).digest())
    return f"{body}.{signature}"

def decode_token(token):
    try:
        body,signature=token.split(".",1)
        expected=_b64(hmac.new(_secret().encode("utf-8"),body.encode("ascii"),hashlib.sha256).digest())
        if not hmac.compare_digest(signature,expected): raise ValueError("signature")
        payload=json.loads(_unb64(body))
        if int(payload["exp"])<=int(time.time()): raise ValueError("expired")
        return payload
    except Exception as exc: raise HTTPException(401,"Please sign in again.") from exc

def current_user(authorization:str|None=Header(default=None)):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401,"Please sign in to continue.")
    payload=decode_token(authorization.split(None,1)[1])
    try: users=mongo_collection("users")
    except Exception as exc: raise HTTPException(503,"Account storage is unavailable.") from exc
    if users is None: raise HTTPException(503,"Account storage is unavailable.")
    user=users.find_one({"user_id":payload.get("sub")},{"_id":0,"password_hash":0})
    if not user or not user.get("active",False): raise HTTPException(401,"This account is unavailable. Please contact an administrator.")
    return user

def allow_roles(*roles):
    def dependency(user=Depends(current_user)):
        if user.get("role") not in roles: raise HTTPException(403,"You do not have permission to view this information.")
        return user
    return dependency

def public_user(user):
    return {key:value for key,value in user.items() if key not in {"_id","password_hash"}}
