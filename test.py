students = []

subjects = ("Math", "Science")


class Student():
    def __init__(self, name, age, marks):
        self.name = name
        self.age = age
        self.marks = marks


def take_marks():
    marks = {}
    for i in range(len(subjects)):
        marks[subjects[i]] = int(input(f"Mark of {subjects[i]}: "))
    return marks


running = True
while running:
    print('-------------------------------------------------')
    print("press a for add student")
    print("press c for calculate",)
    print("press p print students information")
    print("press e for exit")

    t = input("Give me your command my Dear! Ara Ara : ")
    match(t):
        case "a":
            name = input("Name of Student: ")
            age = input("Age of student: ")
            student = Student(name, age, take_marks())

            students.append(student)

        case "c":
            for student in students:
                av = (student.marks["Math"] + student.marks["Science"]) / 2
                print(f"Average marks of {student.name} is: {av}")

        case "p":
            for student in students:
                print(
                    f"Name: {student.name}, Age: {student.age}, Marks: Math: {student.marks["Math"]}, Science: {student.marks["Science"]}")

        case "e":
            print("Thank you for using bye forever!")
            running = False
