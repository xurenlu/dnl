from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from ..models.database import User, APIKey, get_db
from .config import settings
import secrets

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# HTTP Bearer认证
security = HTTPBearer()

class AuthService:
    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = settings.ALGORITHM
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """生成密码哈希"""
        return pwd_context.hash(password)
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        """创建访问令牌"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[dict]:
        """验证令牌"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None
    
    def create_api_key(self, user_id: int, name: str) -> str:
        """创建API密钥"""
        # 生成随机密钥
        api_key = f"hr_{secrets.token_urlsafe(32)}"
        
        # 在数据库中存储哈希值
        db = next(get_db())
        key_hash = pwd_context.hash(api_key)
        
        db_key = APIKey(
            user_id=user_id,
            key_hash=key_hash,
            name=name
        )
        db.add(db_key)
        db.commit()
        db.close()
        
        return api_key
    
    def verify_api_key(self, api_key: str) -> Optional[User]:
        """验证API密钥"""
        db = next(get_db())
        
        # 查找所有活跃的API密钥
        api_keys = db.query(APIKey).filter(APIKey.is_active == True).all()
        
        for key in api_keys:
            if pwd_context.verify(api_key, key.key_hash):
                # 更新最后使用时间
                key.last_used_at = datetime.utcnow()
                db.commit()
                
                # 获取用户信息
                user = db.query(User).filter(User.id == key.user_id).first()
                db.close()
                return user
        
        db.close()
        return None

# 创建认证服务实例
auth_service = AuthService()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """获取当前用户"""
    token = credentials.credentials
    payload = auth_service.verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    db = next(get_db())
    user = db.query(User).filter(User.id == user_id).first()
    db.close()
    
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    
    if not user.is_active:
        raise HTTPException(status_code=401, detail="User is inactive")
    
    return user

async def get_current_user_by_api_key(api_key: str = Depends(security)):
    """通过API密钥获取当前用户"""
    user = auth_service.verify_api_key(api_key.credentials)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(status_code=401, detail="User is inactive")
    
    return user

async def get_current_superuser(current_user: User = Depends(get_current_user)):
    """获取当前超级用户"""
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return current_user 