from sqlalchemy.orm import Session
from fastapi import FastAPI, HTTPException, Response,Depends,Query
from sqlalchemy import func
from database import  get_db
from models import Students, Courses, Grades
from schemas import (StudentCreate,StudentOut,StudentUpdate,
      CourseCreate,CourseOut,CourseUpdate,
                     GradeCreate,GradeUpdate,GradeOut,
                     StudentAverages,CourseAverages
                     )
app = FastAPI(title="Students API")
@app.post("/students",response_model=StudentOut,status_code=201)
def create_student(student: StudentCreate,db: Session = Depends(get_db)):
    existing_student = db.query(Students).filter(Students.email == student.email).first()
    if existing_student:
        raise HTTPException(status_code=409, detail="Email already exists")
    new_student=Students(**student.model_dump())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student

@app.get("/students",response_model=list[StudentOut],status_code=200)
def list_students(skip: int = Query(0,ge=0), limit: int = Query(100,gt=0,le=100),
                  name:str | None=None,db: Session = Depends(get_db)):
    query=db.query(Students)
    if name:
        query=query.filter(Students.name.ilike(f"%{name}%"))
    students=query.order_by(Students.id).offset(skip).limit(limit).all()
    return students

@app.get("/students/{student_id}",response_model=StudentOut,status_code=200)
def get_student(student_id: int,db: Session = Depends(get_db)):
    student_by_id=db.get(Students,student_id)
    if student_by_id is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student_by_id

@app.patch("/students/{student_id}",response_model=StudentOut,status_code=200)
def update_student(student_id: int, payload: StudentUpdate,db: Session = Depends(get_db)):
    student_by_id=db.get(Students,student_id)
    if student_by_id is None:
        raise HTTPException(status_code=404, detail="Student not found")
    if payload.email is not None:
     email_check=db.query(Students).filter(Students.email == payload.email).first()
     if email_check and email_check.id != student_id:
         raise HTTPException(status_code=409, detail="Email already exists")
    for field,value in payload.model_dump(exclude_unset=True).items():
        setattr(student_by_id,field,value)
    db.commit()
    db.refresh(student_by_id)
    return student_by_id

@app.delete("/students/{student_id}",status_code=204)
def delete_student(student_id: int,db: Session = Depends(get_db)):
    student_by_id=db.get(Students,student_id)
    if student_by_id is None:
        raise HTTPException(status_code=404, detail="Student not found")
    db.query(Grades).filter(Grades.student_id == student_id).delete()
    db.delete(student_by_id)
    db.commit()
    return Response(status_code=204)

@app.post("/courses",response_model=CourseOut,status_code=201)
def create_course(course: CourseCreate,db: Session = Depends(get_db)):
    existing_course = db.query(Courses).filter(Courses.course == course.course).first()
    if existing_course:
        raise HTTPException(status_code=409, detail="Course already exists")
    new_course=Courses(**course.model_dump())
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    return new_course

@app.get("/courses",response_model=list[CourseOut],status_code=200)
def list_courses(skip: int =Query(0,ge=0), limit: int =Query(100,gt=0,le=100),
                 teacher_name: str | None=None,
                 db: Session = Depends(get_db)):
    query=db.query(Courses)
    if teacher_name:
        query=query.filter(Courses.teacher_name.ilike(f"%{teacher_name}%"))
    courses=query.order_by(Courses.id).offset(skip).limit(limit).all()
    return courses

@app.get("/courses/{course_id}",response_model=CourseOut,status_code=200)
def get_course(course_id: int,db: Session = Depends(get_db)):
    course=db.get(Courses,course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

@app.patch("/courses/{course_id}",response_model=CourseOut,status_code=200)
def update_course(course_id: int, payload: CourseUpdate,db: Session = Depends(get_db)):
    course=db.get(Courses,course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    for field,value in payload.model_dump(exclude_unset=True).items():
        setattr(course,field,value)
        db.add(course)
        db.commit()
        db.refresh(course)
        return course

@app.delete("/courses/{course_id}",status_code=204)
def delete_course(course_id: int,db: Session = Depends(get_db)):
    course=db.get(Courses,course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    if db.query(Grades).filter(Grades.course_id == course_id).first():
        raise HTTPException(status_code=409,
                            detail="Course has grades; delete them first"
                            )
    db.delete(course)
    db.commit()
    return None

@app.post("/grades",response_model=GradeOut,status_code=201)
def grades_create(payload:GradeCreate,db: Session = Depends(get_db)):
    student=db.get(Students,payload.student_id)
    if not student:
        raise HTTPException(status_code=400, detail="Unknown student")
    course=db.get(Courses,payload.course_id)
    if not course:
        raise HTTPException(status_code=400, detail="Unknown course")
    existing_grade=db.query(Grades).filter(Grades.student_id == payload.student_id,
                                    Grades.course_id ==payload.course_id).first()
    if existing_grade:
        raise HTTPException(status_code=409, detail="Grade already exists")
    if payload.grade < 0 or payload.grade > 100:
        raise HTTPException(status_code=422, detail="Invalid grade")
    new_grade=Grades(**payload.model_dump())
    db.add(new_grade)
    db.commit()
    db.refresh(new_grade)
    return new_grade

@app.get("/students/{student_id}/grades",response_model=list[GradeOut],status_code=200)
def get_grades(student_id: int,db: Session = Depends(get_db)):
    student=db.get(Students,student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    grades=db.query(Grades).filter(Grades.student_id == student_id).all()
    return grades
@app.patch("/grades/{grade_id}",response_model=GradeOut,status_code=200)
def update_grade(grade_id: int, payload: GradeUpdate,db: Session = Depends(get_db)):
    grade=db.get(Grades,grade_id)
    if grade is None:
        raise HTTPException(status_code=404, detail="Grade not found")
    if "grade" in payload.model_fields_set and payload.grade is None:
        raise HTTPException(status_code=422, detail="Grade cant be null")
    if payload.grade is not None:
        if payload.grade < 0 or payload.grade > 100:
            raise HTTPException(status_code=422, detail="Invalid grade")
    for field,value in payload.model_dump(exclude_unset=True).items():
        setattr(grade,field,value)
    db.add(grade)
    db.commit()
    db.refresh(grade)
    return grade

@app.delete("/grades/{grade_id}",status_code=204)
def delete_grade(grade_id: int,db: Session = Depends(get_db)):
    grade=db.get(Grades,grade_id)
    if grade is None:
        raise HTTPException(status_code=404, detail="Grade not found")
    db.delete(grade)
    db.commit()
    return Response(status_code=204)

@app.get("/reports/student-averages",response_model=list[StudentAverages],status_code=200)
def get_student_averages(db: Session = Depends(get_db)):
    rows = (
        db.query(
            Students.id,
            Students.name,
            func.round(func.avg(Grades.grade), 2).label("average_grade"),
            func.count(Grades.id).label("courses_taken"),
        )
        .join(Grades, Grades.student_id == Students.id)
        .group_by(Students.id, Students.name)
        .order_by(Students.id)
        .all()
    )
    report=[]
    for row in rows:
        report.append({
            "student_id": row.id,
            "full_name": row.name,
            "courses_taken": row.courses_taken,
            "average_grade": float(row.average_grade) if row.average_grade is not None else 0.0,
        })
    return report

@app.get("/reports/course-averages",response_model=list[CourseAverages],status_code=200)
def get_course_averages(db: Session = Depends(get_db)):
    rows = (
        db.query(
            Courses.id,
            Courses.course,
            func.round(func.avg(Grades.grade), 2).label("average_grade"),
            func.count(Grades.id).label("students_graded"),
        )
        .join(Grades, Grades.course_id == Courses.id)
        .group_by(Courses.id, Courses.course)
        .order_by(Courses.id)
        .all()
    )
    report=[]
    for row in rows:
        report.append({
            "course_id": row.id,
            "course_name": row.course,
            "students_graded":row.students_graded,
            "average_grade": float(row.average_grade) if row.average_grade is not None else 0.0,
        })
    return report

