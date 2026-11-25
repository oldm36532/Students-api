from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, func, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from database import Base

class Students(Base):
    __tablename__ = 'students'
    id: Mapped[int]= mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False,unique=True)
    birthday: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False,server_default=func.now())

class Courses(Base):
    __tablename__ = 'courses'
    id: Mapped[int]= mapped_column(Integer, primary_key=True)
    course: Mapped[str] = mapped_column(String, nullable=False)
    teacher_name: Mapped[str] = mapped_column(String, nullable=False)
    credits: Mapped[int] = mapped_column(Integer, CheckConstraint('credits>0'),nullable=False)

class Grades(Base):
    __tablename__ = 'grades'
    id: Mapped[int]= mapped_column(Integer, primary_key=True)
    student_id: Mapped[int]= mapped_column(ForeignKey('students.id'), nullable=False)
    course_id: Mapped[int]= mapped_column(ForeignKey('courses.id'), nullable=False)
    grade: Mapped[Decimal] = mapped_column(Numeric(10,2),
          CheckConstraint('grade>-1 and grade<101'),
          nullable=False
                                           )
    __table_args__ = (UniqueConstraint('student_id', 'course_id'),)
