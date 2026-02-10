import os

def load_students():
    students_path = "Students"
    students = []

    if not os.path.exists(students_path):
        print("Students folder not found")
        return students

    for file in os.listdir(students_path):
        if file.lower().endswith(".jpg"):
            students.append(os.path.splitext(file)[0])

    return students
