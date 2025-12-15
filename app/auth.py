from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from app.schemas import TokenData

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password):
    return password_hash.hash(password)


def get_user_by_email(db: Session, email: str):
    """Получить пользователя из БД по email"""
    from app.models import User
    return db.query(User).filter(User.email == email).first()


def get_user_by_phone(db: Session, phone: str):
    """Получить пользователя из БД по телефону"""
    from app.models import User
    return db.query(User).filter(User.phone == phone).first()


def get_user_by_login(db: Session, login: str):
    """Получить пользователя из БД по email или телефону"""
    from app.models import User
    # Сначала пробуем найти по email
    user = db.query(User).filter(User.email == login).first()
    if user:
        return user
    # Если не нашли, пробуем по телефону
    return db.query(User).filter(User.phone == login).first()


def authenticate_user(db: Session, login: str, password: str):
    """Аутентификация пользователя через БД (по email или телефону)"""
    user = get_user_by_login(db, login)
    if not user:
        return False
    if not verify_password(password, user.password_hash):
        return False
    return user


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Session = Depends()
):
    """Получить текущего пользователя из токена"""
    from app.main import get_db
    
    # Получаем db сессию
    db = next(get_db())
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        login = payload.get("sub")  # Это может быть email или phone
        if login is None:
            raise credentials_exception
        token_data = TokenData(username=login)
    except InvalidTokenError:
        raise credentials_exception
    
    user = get_user_by_login(db, login=token_data.username)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
    current_user = Depends(get_current_user),
):
    """Проверить что пользователь активен"""
    # В модели User нет поля disabled, так что просто возвращаем пользователя
    return current_user




