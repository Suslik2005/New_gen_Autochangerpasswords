import time


from one_password import ConfiguratorAutomation
from logig import PasswordChanger
from changer import ModbusData

def modify_file_line(filename, line_number, new_value):
    """Изменяет указанную строку в файле"""
    # Читаем все строки
    with open(filename, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    # Убеждаемся, что файл имеет достаточно строк
    while len(lines) < line_number:
        lines.append('\n')

    # Изменяем нужную строку (индексация с 0, поэтому line_number-1)
    lines[line_number - 1] = f"{new_value}\n"

    # Записываем обратно
    with open(filename, 'w', encoding='utf-8') as file:
        file.writelines(lines)

    print(f"Строка {line_number} изменена на: {new_value}")



# Основная программа
filename = "passwords.txt"  # Укажите ваш файл
line_to_change = 6  # Меняем 4 строку
# Запускаем 3 раза с разными значениями
for value in [1, 2, 3]:
    print(f"\n--- Подготовка к запуску со значением {value} ---")

    # Изменяем файл
    modify_file_line(filename, line_to_change, value)

    # Создаем и запускаем экземпляр класса
    changer = PasswordChanger()
    changer.run()
#ввод одного пароля

automation = ConfiguratorAutomation()
automation.run()
time.sleep(1)
mb = ModbusData("192.168.53.164")

if mb.connect():
    print("Подключено успешно\n")

    # FLOAT
    mb.write_int(11961,   1)
    print(f"Float: {mb.read_int(11961)}")
    a = mb.read_int(11961)
    print(a)


    for value in [4, 5]:
        print(f"\n--- Подготовка к запуску со значением {value} ---")

        # Изменяем файл
        modify_file_line(filename, line_to_change, value)

        # Создаем и запускаем экземпляр класса
        changer = PasswordChanger()
        changer.run()
    time.sleep(2)
    mb.write_int(11961, 0)
    print(f"Float: {mb.read_int(11961)}")
    mb.disconnect()
else:
    print("Не удалось подключиться")