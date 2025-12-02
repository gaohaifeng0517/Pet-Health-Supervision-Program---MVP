from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from datetime import datetime, timedelta
from models.schemas import LoginRequest, RegisterRequest, AuthResponse
from services.database import get_user_by_phone, get_user_by_id, create_user
from config import settings
import logging
import hashlib

router = APIRouter(prefix="/auth", tags=["认证"])
logger = logging.getLogger(__name__)

security = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return get_password_hash(plain_password) == hashed_password

def get_password_hash(password: str) -> str:
    """使用SHA256哈希密码"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_access_token(user_id: str) -> str:
    expire = datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRE_HOURS)
    to_encode = {"sub": user_id, "exp": expire}
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm="HS256")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    try:
        payload = jwt.decode(credentials.credentials, settings.JWT_SECRET, algorithms=["HS256"])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="无效的认证凭证")
        return user_id
    except JWTError:
        raise HTTPException(status_code=401, detail="认证已过期，请重新登录")

@router.post("/login", response_model=AuthResponse)
async def login(request: LoginRequest):
    user = await get_user_by_phone(request.phone)
    if not user or not verify_password(request.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="手机号或密码错误")
    
    token = create_access_token(str(user['id']))
    return {
        "token": token,
        "user": {
            "id": str(user['id']),
            "phone": user['phone'],
            "nickname": user['nickname'],
            "avatar_url": user.get('avatar_url')
        }
    }

@router.post("/register", response_model=AuthResponse)
async def register(request: RegisterRequest):
    existing = await get_user_by_phone(request.phone)
    if existing:
        raise HTTPException(status_code=400, detail="该手机号已注册")
    
    if len(request.password) < 6:
        raise HTTPException(status_code=400, detail="密码长度至少6位")
    
    password_hash = get_password_hash(request.password)
    user = await create_user(request.phone, password_hash, request.nickname)
    
    token = create_access_token(str(user['id']))
    return {
        "token": token,
        "user": {
            "id": str(user['id']),
            "phone": user['phone'],
            "nickname": user['nickname'],
            "avatar_url": user.get('avatar_url')
        }
    }

@router.get("/me")
async def get_me(user_id: str = Depends(get_current_user)):
    user = await get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    return {
        "user": {
            "id": str(user['id']),
            "phone": user['phone'],
            "nickname": user['nickname'],
            "avatar_url": user.get('avatar_url')
        }
    }
