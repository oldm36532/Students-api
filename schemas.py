from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, EmailStr,field_serializer

class StudentCreate(BaseModel):
    name: str =Field(...,alias="full_name")
    email: EmailStr
    birthday: datetime | None = Field(default=None,alias="birth_date")
    model_config = ConfigDict(from_attributes=True,populate_by_name=True)

class StudentUpdate(BaseModel):
    name: str | None = Field(default=None,alias="full_name")
    email: EmailStr | None = None
    birthday: datetime | None = Field(default=None,alias="birth_date")
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class StudentOut(BaseModel):
    id: int = Field(...,alias="student_id")
    name: str =Field(...,alias="full_name")
    email: str
    birthday: datetime | None=Field(default=None,alias="birth_date")
    created_at: datetime = Field(...,alias="enrollment_date")
    @field_serializer('birthday')
    def serialize_birthday(self,birthday: datetime | None,_info):
        if birthday is None:
            return None
        return birthday.strftime('%Y-%m-%d')
    @field_serializer('created_at')
    def serialize_created_at(self, created_at: datetime | None, _info):
        if created_at is None:
            return None
        return created_at.strftime('%Y-%m-%d')
    model_config = ConfigDict(from_attributes=True,populate_by_name=True)


class CourseCreate(BaseModel):
    course: str = Field(...,alias="course_name")
    teacher_name: str = Field(...,alias="instructor_name")
    credits: int = Field(gt=0)
    model_config = ConfigDict(from_attributes=True,populate_by_name=True)

class CourseUpdate(BaseModel):
    course: str | None =Field(default=None,alias="course_name")
    teacher_name: str | None =Field(default=None,alias="instructor_name")
    credits: int | None = Field(default=None,gt=0)
    model_config = ConfigDict(populate_by_name=True,from_attributes=True)

class CourseOut(BaseModel):
    id: int = Field(...,alias="course_id")
    course: str =Field(...,alias="course_name")
    teacher_name: str = Field(...,alias="instructor_name")
    credits: int = Field(gt=0)
    model_config = ConfigDict(from_attributes=True,populate_by_name=True)

class GradeCreate(BaseModel):
    student_id: int
    course_id: int
    grade: float = Field(ge=0,le=100)

class GradeUpdate(BaseModel):
    grade: float | None= Field(default=None,ge=0,le=100)

class GradeOut(BaseModel):
    id: int =Field(...,alias="grade_id")
    student_id: int
    course_id: int
    grade: float = Field(ge=0,le=100)
    model_config = ConfigDict(from_attributes=True,populate_by_name=True)

class StudentAverages(BaseModel):
    student_id: int
    full_name: str
    courses_taken: int
    average_grade: float

class CourseAverages(BaseModel):
    course_id: int
    average_grade: float
    course_name: str
    students_graded: int