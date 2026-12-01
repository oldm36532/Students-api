Для начало нужно создать базу данных с именем school
docker start pg
docker exec pg psql -U postgres -c "CREATE DATABASE school"
После загружаем скрипт в базу данных:
docker exec -i pg psql -U postgres -d school < student_grades.sql
Дальше создаём файл .env с данным содержанием:
DATABASE_URL=postgresql://postgres:dev@localhost:5432/school
Устанавливаем зависимости:
pip install -r requirements.txt
Запускаем серевер:
fastapi dev main.py
Я отказался от каскадого удаления если в курсе есть оценки,
чтобы не напортачить в базе данных и не удалить лишнего,
лучше сначали удалить одним эндпоинтом оценки,а потом
другим курс