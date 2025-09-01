from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from ..models.user import User
from ..schemas.user import UserCreate, UserLogin
from ..core.security import verify_password, get_password_hash
from ..core.logger import log_info, log_warning


class AuthService:
    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        """Create a new user"""
        log_info(f"Creating new user: {user_data.email}")

        # Check if user already exists
        existing_user = db.query(User).filter(
            User.email == user_data.email).first()
        if existing_user:
            log_warning(f"Existing email: {user_data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Create new user
        hashed_password = get_password_hash(user_data.password)
        db_user = User(
            email=user_data.email,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            password_hash=hashed_password
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        log_info(f"User created successfully: {user_data.email}")
        return db_user

    @staticmethod
    def authenticate_user(db: Session, login_data: UserLogin) -> User:
        """Authenticate user and return user object"""
        log_info(f"Authentication attempt for user: {login_data.email}")

        user = db.query(User).filter(User.email == login_data.email).first()
        if not user or not verify_password(
                login_data.password, user.password_hash):
            log_warning(f"Failed authentication for user: {login_data.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        if not user.is_active:
            log_warning(f"Login attempt by inactive user: {login_data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Inactive user"
            )

        log_info(f"User authenticated successfully: {login_data.email}")
        return user

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> User:
        """Get user by email"""
        user = db.query(User).filter(User.email == email).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return user
