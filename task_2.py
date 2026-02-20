import sqlite3
from typing import List, Optional, Tuple


class DatabaseManager:

    def __init__(self, db_name: str = "drink_shop.db"):
        self.db_name = db_name
        self._create_tables()

    def _get_connection(self):
        return sqlite3.connect(self.db_name)

    def _create_tables(self):
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS ingredients
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           name
                           TEXT
                           NOT
                           NULL
                           UNIQUE,
                           type
                           TEXT
                           NOT
                           NULL,
                           alcohol_percentage
                           REAL
                           DEFAULT
                           0,
                           price
                           REAL
                           NOT
                           NULL,
                           unit
                           TEXT
                           NOT
                           NULL,
                           quantity
                           REAL
                           NOT
                           NULL
                           DEFAULT
                           0
                       )
                       ''')

        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS drinks
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           name
                           TEXT
                           NOT
                           NULL
                           UNIQUE,
                           alcohol_percentage
                           REAL
                           DEFAULT
                           0,
                           price
                           REAL
                           NOT
                           NULL,
                           quantity
                           INTEGER
                           NOT
                           NULL
                           DEFAULT
                           0
                       )
                       ''')

        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS cocktails
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           name
                           TEXT
                           NOT
                           NULL
                           UNIQUE,
                           price
                           REAL
                           NOT
                           NULL
                       )
                       ''')

        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS cocktail_ingredients
                       (
                           cocktail_id
                           INTEGER
                           NOT
                           NULL,
                           ingredient_id
                           INTEGER
                           NOT
                           NULL,
                           quantity
                           REAL
                           NOT
                           NULL,
                           FOREIGN
                           KEY
                       (
                           cocktail_id
                       ) REFERENCES cocktails
                       (
                           id
                       ),
                           FOREIGN KEY
                       (
                           ingredient_id
                       ) REFERENCES ingredients
                       (
                           id
                       )
                           )
                       ''')

        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS operations
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           type
                           TEXT
                           NOT
                           NULL,
                           item_name
                           TEXT
                           NOT
                           NULL,
                           quantity
                           REAL
                           NOT
                           NULL,
                           total_price
                           REAL
                           NOT
                           NULL,
                           date_created
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP
                       )
                       ''')

        conn.commit()
        conn.close()


    def add_ingredient(self, name: str, type_: str, alcohol: float,
                       price: float, unit: str, quantity: float) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                           INSERT INTO ingredients (name, type, alcohol_percentage, price, unit, quantity)
                           VALUES (?, ?, ?, ?, ?, ?)
                           ''', (name, type_, alcohol, price, unit, quantity))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()

    def get_all_ingredients(self) -> List[Tuple]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM ingredients ORDER BY name')
        result = cursor.fetchall()
        conn.close()
        return result

    def get_ingredient(self, ing_id: int) -> Optional[Tuple]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM ingredients WHERE id = ?', (ing_id,))
        result = cursor.fetchone()
        conn.close()
        return result

    def update_ingredient_quantity(self, ing_id: int, change: float) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE ingredients SET quantity = quantity + ? WHERE id = ?',
                       (change, ing_id))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success


    def add_drink(self, name: str, alcohol: float, price: float, quantity: int) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                           INSERT INTO drinks (name, alcohol_percentage, price, quantity)
                           VALUES (?, ?, ?, ?)
                           ''', (name, alcohol, price, quantity))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()

    def get_all_drinks(self) -> List[Tuple]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM drinks ORDER BY name')
        result = cursor.fetchall()
        conn.close()
        return result

    def get_drink(self, drink_id: int) -> Optional[Tuple]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM drinks WHERE id = ?', (drink_id,))
        result = cursor.fetchone()
        conn.close()
        return result

    def update_drink_quantity(self, drink_id: int, change: int) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE drinks SET quantity = quantity + ? WHERE id = ?',
                       (change, drink_id))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success


    def add_cocktail(self, name: str, price: float, ingredients: List[Tuple[int, float]]) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('INSERT INTO cocktails (name, price) VALUES (?, ?)', (name, price))
            cocktail_id = cursor.lastrowid

            for ing_id, qty in ingredients:
                cursor.execute('''
                               INSERT INTO cocktail_ingredients (cocktail_id, ingredient_id, quantity)
                               VALUES (?, ?, ?)
                               ''', (cocktail_id, ing_id, qty))

            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()

    def get_all_cocktails(self) -> List[Tuple]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM cocktails ORDER BY name')
        result = cursor.fetchall()
        conn.close()
        return result

    def get_cocktail(self, cocktail_id: int) -> Optional[Tuple]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM cocktails WHERE id = ?', (cocktail_id,))
        result = cursor.fetchone()
        conn.close()
        return result

    def get_cocktail_ingredients(self, cocktail_id: int) -> List[Tuple]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
                       SELECT i.id, i.name, ci.quantity, i.unit, i.alcohol_percentage
                       FROM cocktail_ingredients ci
                                JOIN ingredients i ON ci.ingredient_id = i.id
                       WHERE ci.cocktail_id = ?
                       ''', (cocktail_id,))
        result = cursor.fetchall()
        conn.close()
        return result

    def calculate_alcohol(self, cocktail_id: int) -> float:
        ingredients = self.get_cocktail_ingredients(cocktail_id)
        total_alcohol = 0
        total_volume = 0

        for ing in ingredients:
            if ing[4] > 0:
                total_alcohol += ing[2] * (ing[4] / 100)
                total_volume += ing[2]

        if total_volume == 0:
            return 0
        return (total_alcohol / total_volume) * 100


    def sell_cocktail(self, cocktail_id: int) -> Tuple[bool, str]:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('SELECT name, price FROM cocktails WHERE id = ?', (cocktail_id,))
            cocktail = cursor.fetchone()
            if not cocktail:
                return False, "Коктейль не найден"

            name, price = cocktail

            cursor.execute('SELECT ingredient_id, quantity FROM cocktail_ingredients WHERE cocktail_id = ?',
                           (cocktail_id,))
            ingredients = cursor.fetchall()

            for ing_id, qty in ingredients:
                cursor.execute('SELECT quantity, name FROM ingredients WHERE id = ?', (ing_id,))
                result = cursor.fetchone()
                if not result:
                    return False, f"Ингредиент не найден"

                ing_qty, ing_name = result
                if ing_qty < qty:
                    return False, f"Не хватает {ing_name}"

            for ing_id, qty in ingredients:
                cursor.execute('UPDATE ingredients SET quantity = quantity - ? WHERE id = ?', (qty, ing_id))

            cursor.execute('''
                           INSERT INTO operations (type, item_name, quantity, total_price)
                           VALUES (?, ?, ?, ?)
                           ''', ('продажа', f"Коктейль {name}", 1, price))

            conn.commit()
            return True, f"Коктейль '{name}' продан за {price} руб."

        except Exception as e:
            conn.rollback()
            return False, f"Ошибка: {str(e)}"
        finally:
            conn.close()

    def sell_drink(self, drink_id: int, quantity: int) -> Tuple[bool, str]:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('SELECT name, price, quantity FROM drinks WHERE id = ?', (drink_id,))
            drink = cursor.fetchone()
            if not drink:
                return False, "Напиток не найден"

            name, price, in_stock = drink

            if in_stock < quantity:
                return False, f"Не хватает {name}"

            cursor.execute('UPDATE drinks SET quantity = quantity - ? WHERE id = ?', (quantity, drink_id))

            total = price * quantity
            cursor.execute('''
                           INSERT INTO operations (type, item_name, quantity, total_price)
                           VALUES (?, ?, ?, ?)
                           ''', ('продажа', f"Напиток {name}", quantity, total))

            conn.commit()
            return True, f"Продано {quantity} шт. '{name}' на {total} руб."

        except Exception as e:
            conn.rollback()
            return False, f"Ошибка: {str(e)}"
        finally:
            conn.close()

    def restock_ingredient(self, ing_id: int, quantity: float) -> Tuple[bool, str]:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('SELECT name, price FROM ingredients WHERE id = ?', (ing_id,))
            ing = cursor.fetchone()
            if not ing:
                return False, "Ингредиент не найден"

            name, price = ing

            cursor.execute('UPDATE ingredients SET quantity = quantity + ? WHERE id = ?', (quantity, ing_id))

            total = price * quantity
            cursor.execute('''
                           INSERT INTO operations (type, item_name, quantity, total_price)
                           VALUES (?, ?, ?, ?)
                           ''', ('пополнение', f"Ингредиент {name}", quantity, total))

            conn.commit()
            return True, f"Пополнено {quantity} '{name}' на {total} руб."

        except Exception as e:
            conn.rollback()
            return False, f"Ошибка: {str(e)}"
        finally:
            conn.close()

    def restock_drink(self, drink_id: int, quantity: int) -> Tuple[bool, str]:
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('SELECT name, price FROM drinks WHERE id = ?', (drink_id,))
            drink = cursor.fetchone()
            if not drink:
                return False, "Напиток не найден"

            name, price = drink

            cursor.execute('UPDATE drinks SET quantity = quantity + ? WHERE id = ?', (quantity, drink_id))

            total = price * quantity
            cursor.execute('''
                           INSERT INTO operations (type, item_name, quantity, total_price)
                           VALUES (?, ?, ?, ?)
                           ''', ('пополнение', f"Напиток {name}", quantity, total))

            conn.commit()
            return True, f"Пополнено {quantity} шт. '{name}' на {total} руб."

        except Exception as e:
            conn.rollback()
            return False, f"Ошибка: {str(e)}"
        finally:
            conn.close()

    def get_operations(self, limit: int = 10) -> List[Tuple]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
                       SELECT id, type, item_name, quantity, total_price, date_created
                       FROM operations
                       ORDER BY date_created DESC LIMIT ?
                       ''', (limit,))
        result = cursor.fetchall()
        conn.close()
        return result


class DrinkApp:

    def __init__(self):
        self.db = DatabaseManager()

    def run(self):
        while True:
            print("\n" + "=" * 40)
            print("🍸 I LOVE DRINK - ПРОСТАЯ ВЕРСИЯ 🍹")
            print("=" * 40)
            print("1. Ингредиенты")
            print("2. Напитки")
            print("3. Коктейли")
            print("4. Продажи")
            print("5. Пополнение")
            print("6. История операций")
            print("7. Выход")
            print("=" * 40)

            choice = input("Выберите действие: ").strip()

            if choice == '1':
                self.ingredients_menu()
            elif choice == '2':
                self.drinks_menu()
            elif choice == '3':
                self.cocktails_menu()
            elif choice == '4':
                self.sell_menu()
            elif choice == '5':
                self.restock_menu()
            elif choice == '6':
                self.show_operations()
            elif choice == '7':
                print("До свидания!")
                break
            else:
                print("Неверный выбор!")

    def ingredients_menu(self):
        while True:
            print("\n--- ИНГРЕДИЕНТЫ ---")
            print("1. Добавить ингредиент")
            print("2. Список ингредиентов")
            print("3. Назад")

            choice = input("Выберите: ")

            if choice == '1':
                self.add_ingredient()
            elif choice == '2':
                self.show_ingredients()
            elif choice == '3':
                break

    def add_ingredient(self):
        print("\n--- НОВЫЙ ИНГРЕДИЕНТ ---")

        name = input("Название: ").strip()
        if not name:
            print("Ошибка: введите название")
            return

        print("Тип: 1 - алкоголь, 2 - безалкогольный")
        type_choice = input("Выберите: ").strip()

        if type_choice == '1':
            type_ = 'alcohol'
            try:
                alcohol = float(input("Крепость (%): "))
            except ValueError:
                print("Ошибка: введите число")
                return
        else:
            type_ = 'non_alcohol'
            alcohol = 0

        try:
            price = float(input("Цена за единицу: "))
            unit = input("Единица (мл/шт/г): ").strip().lower()
            if unit not in ['мл', 'шт', 'г']:
                print("Единица должна быть мл, шт или г")
                return
            quantity = float(input("Начальное количество: ") or "0")
        except ValueError:
            print("Ошибка: введите числа")
            return

        if self.db.add_ingredient(name, type_, alcohol, price, unit, quantity):
            print("✅ Ингредиент добавлен!")
        else:
            print("❌ Ошибка: такое название уже есть")

    def show_ingredients(self):
        ings = self.db.get_all_ingredients()

        if not ings:
            print("Ингредиентов нет")
            return

        print("\n--- СПИСОК ИНГРЕДИЕНТОВ ---")
        print(f"{'ID':<4} {'Название':<20} {'Тип':<10} {'Крепость':<8} {'Цена':<8} {'Кол-во':<10}")
        print("-" * 70)

        for i in ings:
            id_, name, type_, alc, price, unit, qty = i
            type_rus = "🍸 Алкоголь" if type_ == 'alcohol' else "🧃 Безалк."
            alc_str = f"{alc}%" if alc > 0 else "-"
            print(f"{id_:<4} {name:<20} {type_rus:<10} {alc_str:>6}  {price:>6.2f}  {qty:>6.2f} {unit}")

    def drinks_menu(self):
        while True:
            print("\n--- НАПИТКИ ---")
            print("1. Добавить напиток")
            print("2. Список напитков")
            print("3. Назад")

            choice = input("Выберите: ")

            if choice == '1':
                self.add_drink()
            elif choice == '2':
                self.show_drinks()
            elif choice == '3':
                break

    def add_drink(self):
        print("\n--- НОВЫЙ НАПИТОК ---")

        name = input("Название: ").strip()
        if not name:
            print("Ошибка: введите название")
            return

        try:
            alcohol = float(input("Крепость (%): ") or "0")
            price = float(input("Цена: "))
            quantity = int(input("Начальное количество (шт): ") or "0")
        except ValueError:
            print("Ошибка: введите числа")
            return

        if self.db.add_drink(name, alcohol, price, quantity):
            print(" Напиток добавлен!")
        else:
            print(" Ошибка: такое название уже есть")

    def show_drinks(self):
        drinks = self.db.get_all_drinks()

        if not drinks:
            print("Напитков нет")
            return

        print("\n--- СПИСОК НАПИТКОВ ---")
        print(f"{'ID':<4} {'Название':<20} {'Крепость':<8} {'Цена':<8} {'Кол-во':<8}")
        print("-" * 55)

        for d in drinks:
            id_, name, alc, price, qty = d
            print(f"{id_:<4} {name:<20} {alc:>5.1f}%   {price:>6.2f}  {qty:>4} шт")

    def cocktails_menu(self):
        while True:
            print("\n--- КОКТЕЙЛИ ---")
            print("1. Добавить коктейль")
            print("2. Список коктейлей")
            print("3. Просмотреть состав")
            print("4. Назад")

            choice = input("Выберите: ")

            if choice == '1':
                self.add_cocktail()
            elif choice == '2':
                self.show_cocktails()
            elif choice == '3':
                self.show_cocktail_detail()
            elif choice == '4':
                break

    def add_cocktail(self):
        print("\n--- НОВЫЙ КОКТЕЙЛЬ ---")

        name = input("Название: ").strip()
        if not name:
            print("Ошибка: введите название")
            return

        try:
            price = float(input("Цена: "))
        except ValueError:
            print("Ошибка: введите число")
            return

        ings = self.db.get_all_ingredients()
        if not ings:
            print("Сначала добавьте ингредиенты")
            return

        print("\n📋 Доступные ингредиенты:")
        for i in ings:
            print(f"  ID:{i[0]} {i[1]} ({i[6]} {i[5]})")

        ingredients = []
        print("\n➕ Добавьте ингредиенты (0 - закончить):")

        while True:
            try:
                ing_id = input("  ID ингредиента: ").strip()
                if not ing_id:
                    continue
                ing_id = int(ing_id)
                if ing_id == 0:
                    break

                ing = self.db.get_ingredient(ing_id)
                if not ing:
                    print("   Ингредиент не найден")
                    continue

                qty = float(input("  Количество: "))
                ingredients.append((ing_id, qty))
                print(f"   Добавлено: {ing[1]} - {qty} {ing[5]}")
            except ValueError:
                print("  Ошибка ввода")

        if not ingredients:
            print("Нужно добавить хотя бы один ингредиент")
            return

        if self.db.add_cocktail(name, price, ingredients):
            cocktails = self.db.get_all_cocktails()
            for c in cocktails:
                if c[1] == name:
                    alc = self.db.calculate_alcohol(c[0])
                    print(f" Коктейль добавлен! Крепость: {alc:.1f}%")
                    break
        else:
            print(" Ошибка: такое название уже есть")

    def show_cocktails(self):
        cocktails = self.db.get_all_cocktails()

        if not cocktails:
            print("Коктейлей нет")
            return

        print("\n--- СПИСОК КОКТЕЙЛЕЙ ---")
        print(f"{'ID':<4} {'Название':<25} {'Крепость':<8} {'Цена':<8}")
        print("-" * 50)

        for c in cocktails:
            id_, name, price = c
            alc = self.db.calculate_alcohol(id_)
            print(f"{id_:<4} {name:<25} {alc:>5.1f}%   {price:>6.2f}")

    def show_cocktail_detail(self):
        try:
            id_ = int(input("ID коктейля: "))
        except ValueError:
            print("Ошибка: введите число")
            return

        cocktail = self.db.get_cocktail(id_)
        if not cocktail:
            print("Коктейль не найден")
            return

        ings = self.db.get_cocktail_ingredients(id_)

        print(f"\n--- {cocktail[1]} ---")
        print("Состав:")
        for i in ings:
            _, name, qty, unit, alc = i
            alc_str = f" ({alc}%)" if alc > 0 else ""
            print(f"  • {name}{alc_str}: {qty} {unit}")

        alc = self.db.calculate_alcohol(id_)
        print(f"\nКрепость: {alc:.1f}%")
        print(f"Цена: {cocktail[2]} руб.")

    def sell_menu(self):
        print("\n--- ПРОДАЖА ---")
        print("1. Продать коктейль")
        print("2. Продать напиток")

        choice = input("Выберите: ")

        if choice == '1':
            self.sell_cocktail()
        elif choice == '2':
            self.sell_drink()

    def sell_cocktail(self):
        self.show_cocktails()

        try:
            id_ = int(input("ID коктейля: "))
        except ValueError:
            print("Ошибка: введите число")
            return

        success, msg = self.db.sell_cocktail(id_)
        print("✅" if success else "❌", msg)

    def sell_drink(self):
        self.show_drinks()

        try:
            id_ = int(input("ID напитка: "))
            qty = int(input("Количество: ") or "1")
            if qty <= 0:
                print("Количество должно быть больше 0")
                return
        except ValueError:
            print("Ошибка: введите числа")
            return

        success, msg = self.db.sell_drink(id_, qty)
        print("✅" if success else "❌", msg)

    def restock_menu(self):
        print("\n--- ПОПОЛНЕНИЕ ---")
        print("1. Пополнить ингредиент")
        print("2. Пополнить напиток")

        choice = input("Выберите: ")

        if choice == '1':
            self.restock_ingredient()
        elif choice == '2':
            self.restock_drink()

    def restock_ingredient(self):
        self.show_ingredients()

        try:
            id_ = int(input("ID ингредиента: "))
            qty = float(input("Количество: "))
            if qty <= 0:
                print("Количество должно быть больше 0")
                return
        except ValueError:
            print("Ошибка: введите числа")
            return

        success, msg = self.db.restock_ingredient(id_, qty)
        print("✅" if success else "❌", msg)

    def restock_drink(self):
        self.show_drinks()

        try:
            id_ = int(input("ID напитка: "))
            qty = int(input("Количество: "))
            if qty <= 0:
                print("Количество должно быть больше 0")
                return
        except ValueError:
            print("Ошибка: введите числа")
            return

        success, msg = self.db.restock_drink(id_, qty)
        print("✅" if success else "❌", msg)

    def show_operations(self):
        ops = self.db.get_operations(15) 

        if not ops:
            print("Операций пока нет")
            return

        print("\n--- ПОСЛЕДНИЕ ОПЕРАЦИИ ---")
        print(f"{'ID':<4} {'Тип':<10} {'Товар':<30} {'Кол-во':<10} {'Сумма':<8} {'Дата':<20}")
        print("-" * 90)

        for op in ops:
            id_, type_, item, qty, total, date = op

            if len(date) > 16:
                date = date[:16]

            if len(item) > 28:
                item = item[:25] + "..."

            print(f"{id_:<4} {type_:<10} {item:<30} {str(qty):<10} {total:>6.2f}  {date}")


def main():
    print("Добро пожаловать в I LOVE DRINK!")
    print("=" * 40)

    app = DrinkApp()
    app.run()


if __name__ == "__main__":
    main()