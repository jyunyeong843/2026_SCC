from sqlalchemy import Column, BigInteger, String, SmallInteger, Boolean, Text, Date, DateTime, Numeric, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    email = Column(String(255), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    nickname = Column(String(100), nullable=False)
    age = Column(SmallInteger)
    job = Column(String(100))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    allergies = relationship("UserAllergy", back_populates="user", cascade="all, delete")
    plans = relationship("Plan", back_populates="user", cascade="all, delete")
    records = relationship("Record", back_populates="user", cascade="all, delete")
    images = relationship("Image", back_populates="user", cascade="all, delete")


class UserAllergy(Base):
    __tablename__ = "user_allergies"
    __table_args__ = (UniqueConstraint("user_id", "allergy"),)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    allergy = Column(String(100), nullable=False)

    user = relationship("User", back_populates="allergies")


class Plan(Base):
    __tablename__ = "plans"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    with_whom = Column(String(100))
    people = Column(SmallInteger)
    location = Column(String(255))
    food = Column(String(255))
    time_range = Column(String(100))
    must_do = Column(Text)
    is_saved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    user = relationship("User", back_populates="plans")
    courses = relationship("PlanCourse", back_populates="plan", cascade="all, delete")
    records = relationship("Record", back_populates="plan")


class PlanCourse(Base):
    __tablename__ = "plan_courses"
    __table_args__ = (UniqueConstraint("plan_id", "idx"),)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    plan_id = Column(BigInteger, ForeignKey("plans.id", ondelete="CASCADE"), nullable=False)
    idx = Column(SmallInteger, nullable=False)
    type = Column(String(50), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    address = Column(String(500))
    latitude = Column(Numeric(10, 7))
    longitude = Column(Numeric(10, 7))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    plan = relationship("Plan", back_populates="courses")


class Record(Base):
    __tablename__ = "records"
    __table_args__ = (UniqueConstraint("user_id", "date"),)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    plan_id = Column(BigInteger, ForeignKey("plans.id", ondelete="SET NULL"), nullable=True)
    date = Column(Date, nullable=False)
    satisfaction = Column(SmallInteger)
    comment = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    user = relationship("User", back_populates="records")
    plan = relationship("Plan", back_populates="records")
    record_images = relationship("RecordImage", back_populates="record", cascade="all, delete")


class Image(Base):
    __tablename__ = "images"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    url = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.now)

    user = relationship("User", back_populates="images")
    record_images = relationship("RecordImage", back_populates="image", cascade="all, delete")


class RecordImage(Base):
    __tablename__ = "record_images"
    __table_args__ = (UniqueConstraint("record_id", "image_id"),)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    record_id = Column(BigInteger, ForeignKey("records.id", ondelete="CASCADE"), nullable=False)
    image_id = Column(BigInteger, ForeignKey("images.id", ondelete="CASCADE"), nullable=False)

    record = relationship("Record", back_populates="record_images")
    image = relationship("Image", back_populates="record_images")