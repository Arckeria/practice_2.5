import json
import os
from typing import List, Dict, Optional


class Student:

    def __init__(self, student_id: int, first_name: str, last_name: str,
                 middle_name: str, group_name: str, grades: List[int]):
        self.id = student_id
        self.first_name = first_name
        self.last_name = last_name
        self.middle_name = middle_name
        self.group_name = group_name
        self.grades = grades

    @property
    def full_name(self) -> str:
        return f"{self.last_name} {self.first_name} {self.middle_name}"

    @property
    def average_grade(self) -> float:
        if not self.grades:
            return 0.0
        return sum(self.grades) / len(self.grades)

    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'middle_name': self.middle_name,
            'group_name': self.group_name,
            'grades': self.grades
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Student':
        return cls(
            student_id=data['id'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            middle_name=data['middle_name'],
            group_name=data['group_name'],
            grades=data['grades']
        )

    def __str__(self) -> str:
        return (f"{self.full_name} | Группа: {self.group_name} | "
                f"Оценки: {self.grades} | Ср. балл: {self.average_grade:.2f}")


class JSONDatabase:

    def __init__(self, filename: str = "students.json"):
        self.filename = filename
        self._next_id = 1
        self._init_db()

    def _init_db(self):
        if not os.path.exists(self.filename):
            self._save_data([])
        else:
            students = self._load_data()
            if students:
                self._next_id = max(s['id'] for s in students) + 1

    def _load_data(self) -> List[Dict]:
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save_data(self, data: List[Dict]):
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_student(self, student: Student) -> int:
        data = self._load_data()
        student.id = self._next_id
        data.append(student.to_dict())
        self._save_data(data)
        self._next_id += 1
        return student.id

    def get_all_students(self) -> List[Student]:
        data = self._load_data()
        return [Student.from_dict(item) for item in data]

    def get_student(self, student_id: int) -> Optional[Student]:
        data = self._load_data()
        for item in data:
            if item['id'] == student_id:
                return Student.from_dict(item)
        return None

    def update_student(self, student_id: int, updated_student: Student) -> bool:
        data = self._load_data()
        for i, item in enumerate(data):
            if item['id'] == student_id:
                updated_student.id = student_id
                data[i] = updated_student.to_dict()
                self._save_data(data)
                return True
        return False

    def delete_student(self, student_id: int) -> bool:
        data = self._load_data()
        new_data = [item for item in data if item['id'] != student_id]
        if len(new_data) < len(data):
            self._save_data(new_data)
            return True
        return False

    def get_group_average(self, group_name: str) -> float:
        data = self._load_data()
        group_students = [item for item in data if item['group_name'] == group_name]

        if not group_students:
            return 0.0

        all_grades = []
        for student in group_students:
            all_grades.extend(student['grades'])

        if not all_grades:
            return 0.0

        return sum(all_grades) / len(all_grades)


class StudentApp:

    def __init__(self):
        self.db = JSONDatabase()

    def run(self):
        while True:
            self._print_menu()
            choice = input("Выберите действие (1-7): ").strip()

            if choice == '1':
                self._add_student()
            elif choice == '2':
                self._view_all_students()
            elif choice == '3':
                self._view_student()
            elif choice == '4':
                self._edit_student()
            elif choice == '5':
                self._delete_student()
            elif choice == '6':
                self._view_group_average()
            elif choice == '7':
                print("До свидания!")
                break
            else:
                print("Неверный выбор. Пожалуйста, выберите 1-7.")

            input("\nНажмите Enter для продолжения...")

    def _print_menu(self):
        print("\n" + "=" * 50)
        print("СИСТЕМА УПРАВЛЕНИЯ СТУДЕНТАМИ")
        print("=" * 50)
        print("1. Добавить нового студента")
        print("2. Просмотреть всех студентов")
        print("3. Просмотреть информацию о студенте")
        print("4. Редактировать данные студента")
        print("5. Удалить студента")
        print("6. Просмотреть средний балл группы")
        print("7. Выход")
        print("=" * 50)

    def _add_student(self):
        print("\n--- ДОБАВЛЕНИЕ НОВОГО СТУДЕНТА ---")

        first_name = input("Введите имя: ").strip()
        last_name = input("Введите фамилию: ").strip()
        middle_name = input("Введите отчество: ").strip()
        group_name = input("Введите название группы: ").strip()

        if not all([first_name, last_name, middle_name, group_name]):
            print("Ошибка: Все поля должны быть заполнены!")
            return

        grades = []
        print("Введите 4 оценки (целые числа от 2 до 5):")
        for i in range(4):
            while True:
                try:
                    grade = int(input(f"Оценка {i + 1}: "))
                    if 2 <= grade <= 5:
                        grades.append(grade)
                        break
                    else:
                        print("Оценка должна быть от 2 до 5!")
                except ValueError:
                    print("Пожалуйста, введите целое число!")

        student = Student(0, first_name, last_name, middle_name, group_name, grades)
        student_id = self.db.add_student(student)

        print(f"Студент успешно добавлен с ID: {student_id}")

    def _view_all_students(self):
        print("\n--- ВСЕ СТУДЕНТЫ ---")

        students = self.db.get_all_students()

        if not students:
            print("В базе данных нет студентов.")
            return

        print(f"Всего студентов: {len(students)}")
        print("-" * 70)

        for student in students:
            print(f"ID: {student.id} | {student}")

    def _view_student(self):
        print("\n--- ИНФОРМАЦИЯ О СТУДЕНТЕ ---")

        try:
            student_id = int(input("Введите ID студента: "))
        except ValueError:
            print("Неверный ID!")
            return

        student = self.db.get_student(student_id)

        if not student:
            print(f"Студент с ID {student_id} не найден.")
            return

        print("-" * 50)
        print(f"ID: {student.id}")
        print(f"ФИО: {student.full_name}")
        print(f"Группа: {student.group_name}")
        print(f"Оценки: {student.grades}")
        print(f"Средний балл: {student.average_grade:.2f}")
        print("-" * 50)

    def _edit_student(self):
        print("\n--- РЕДАКТИРОВАНИЕ СТУДЕНТА ---")

        try:
            student_id = int(input("Введите ID студента для редактирования: "))
        except ValueError:
            print("Неверный ID!")
            return

        student = self.db.get_student(student_id)

        if not student:
            print(f"Студент с ID {student_id} не найден.")
            return

        print(f"Текущие данные: {student}")
        print("Введите новые данные (или оставьте пустым для сохранения текущего значения):")

        new_first = input(f"Имя [{student.first_name}]: ").strip()
        if new_first:
            student.first_name = new_first

        new_last = input(f"Фамилия [{student.last_name}]: ").strip()
        if new_last:
            student.last_name = new_last

        new_middle = input(f"Отчество [{student.middle_name}]: ").strip()
        if new_middle:
            student.middle_name = new_middle

        new_group = input(f"Группа [{student.group_name}]: ").strip()
        if new_group:
            student.group_name = new_group

        edit_grades = input("Хотите изменить оценки? (д/н): ").strip().lower()
        if edit_grades == 'д':
            new_grades = []
            print("Введите 4 новые оценки (целые числа от 2 до 5):")
            for i in range(4):
                while True:
                    try:
                        grade = int(input(f"Оценка {i + 1}: "))
                        if 2 <= grade <= 5:
                            new_grades.append(grade)
                            break
                        else:
                            print("Оценка должна быть от 2 до 5!")
                    except ValueError:
                        print("Пожалуйста, введите целое число!")
            student.grades = new_grades

        if self.db.update_student(student_id, student):
            print("Данные студента успешно обновлены!")
        else:
            print("Ошибка при обновлении данных.")

    def _delete_student(self):
        print("\n--- УДАЛЕНИЕ СТУДЕНТА ---")

        try:
            student_id = int(input("Введите ID студента для удаления: "))
        except ValueError:
            print("Неверный ID!")
            return

        student = self.db.get_student(student_id)

        if not student:
            print(f"Студент с ID {student_id} не найден.")
            return

        print(f"Студент для удаления: {student}")
        confirm = input("Вы уверены? (д/н): ").strip().lower()

        if confirm == 'д':
            if self.db.delete_student(student_id):
                print("Студент успешно удален!")
            else:
                print("Ошибка при удалении.")
        else:
            print("Удаление отменено.")

    def _view_group_average(self):
        print("\n--- СРЕДНИЙ БАЛЛ ГРУППЫ ---")

        group_name = input("Введите название группы: ").strip()

        if not group_name:
            print("Название группы не может быть пустым.")
            return

        avg_grade = self.db.get_group_average(group_name)

        if avg_grade == 0:
            print(f"В группе '{group_name}' нет студентов или у них нет оценок.")
        else:
            print(f"Средний балл группы '{group_name}': {avg_grade:.2f}")


def main():
    print("Добро пожаловать в систему управления студентами!")

    try:
        app = StudentApp()
        app.run()
    except KeyboardInterrupt:
        print("\n\nПрограмма завершена.")
    except Exception as e:
        print(f"\nПроизошла ошибка: {e}")


if __name__ == "__main__":
    main()