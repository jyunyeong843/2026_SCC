from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import User, UserAllergy
from schemas.user import SignupRequest, LoginRequest, TokenResponse, UserUpdateRequest, UserResponse
from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

router = APIRouter()

# 비밀번호 암호화
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)

# JWT 설정
SECRET_KEY = "harukong-secret-key-2026"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24시간

security = HTTPBearer()

# JWT 생성
def create_access_token(user_id: int):
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": str(user_id), "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)

# JWT 검증 & 현재 유저 가져오기
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# 회원가입
@router.post("/signup", response_model=TokenResponse, status_code=201)
def signup(body: SignupRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=409, detail="Email already exists")
    user = User(
        email=body.email,
        password=pwd_context.hash(body.password[:72]),
        nickname=body.nickname
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"access_token": create_access_token(user.id)}

# 로그인
@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not pwd_context.verify(body.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"access_token": create_access_token(user.id)}

# 내 정보 조회
@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "nickname": current_user.nickname,
        "age": current_user.age,
        "job": current_user.job,
        "allergy": [a.allergy for a in current_user.allergies]
    }

# 내 정보 수정
@router.put("/me")
def update_me(body: UserUpdateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if body.nickname: current_user.nickname = body.nickname
    if body.age: current_user.age = body.age
    if body.job: current_user.job = body.job
    if body.allergy is not None:
        db.query(UserAllergy).filter(UserAllergy.user_id == current_user.id).delete()
        for a in body.allergy:
            db.add(UserAllergy(user_id=current_user.id, allergy=a))
    db.commit()
    return {"message": "Updated successfully"}