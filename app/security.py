import os
import hmac
import hashlib
import secrets
from dataclasses import dataclass
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

@dataclass(frozen=True)
class Principal:
    name: str
    role: str

bearer=HTTPBearer(auto_error=False)

def principal(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    # Keys are configured by the operator, never stored in source.
    # Format: name:role:sha256hex, comma-separated.
    if credentials is None:
        raise HTTPException(401,"Authentication required",headers={"WWW-Authenticate":"Bearer"})
    digest=hashlib.sha256(credentials.credentials.encode()).hexdigest()
    for entry in os.getenv("API_KEY_HASHES","").split(","):
        fields=entry.split(":")
        if len(fields)==3 and fields[0] and fields[1] in {"admin","editor","reader"}:
            if hmac.compare_digest(digest,fields[2]):
                return Principal(fields[0],fields[1])
    raise HTTPException(401,"Invalid credentials",headers={"WWW-Authenticate":"Bearer"})

def editor(user: Principal = Depends(principal)):
    if user.role not in {"admin","editor"}:
        raise HTTPException(403,"Write permission required")
    return user

def can_read(conn, doc_id, user):
    return conn.execute("""SELECT d.embedding_model FROM documents d WHERE d.id=%s AND
        (%s='admin' OR d.owner_name=%s OR EXISTS
        (SELECT 1 FROM document_grants g WHERE g.document_id=d.id AND g.user_name=%s))""",
        (doc_id,user.role,user.name,user.name)).fetchone()
