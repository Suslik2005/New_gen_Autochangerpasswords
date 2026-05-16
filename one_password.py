import pyautogui
import win32con
import win32gui
import time

from pywinauto import Application


class ConfiguratorAutomation:
    """
    Класс для автоматизации работы с конфигуратором ИВК «АБАК+»
    """

    def __init__(self):
        self.configurator_window_title = None
        self.configurator_hwnd = None

    def ensure_window_visible(self, window_title=None, window_class=None, maximize=True):
        """
        Проверяет, видно ли окно, и при необходимости разворачивает его.
        """
        print("=== ПРОВЕРКА ВИДИМОСТИ ОКНА ===")

        try:
            if window_title:
                hwnd = win32gui.FindWindow(window_class, window_title)
            else:
                hwnd = win32gui.GetForegroundWindow()
                window_title = win32gui.GetWindowText(hwnd)

            if not hwnd:
                print(f"Окно не найдено: {window_title}")
                return False

            print(f"Найдено окно: '{window_title}' (handle: {hwnd})")

            placement = win32gui.GetWindowPlacement(hwnd)
            current_state = placement[1]

            if current_state == win32con.SW_SHOWMINIMIZED:
                print("Окно свернуто - восстанавливаем")
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                time.sleep(0.5)

            if maximize and current_state != win32con.SW_SHOWMAXIMIZED:
                print("Разворачиваем окно на весь экран")
                win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
            elif not maximize and current_state == win32con.SW_SHOWMAXIMIZED:
                print("Восстанавливаем нормальный размер окна")
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)

            win32gui.SetForegroundWindow(hwnd)

            if win32gui.IsWindowVisible(hwnd):
                print("Окно видимо и активно")
            else:
                print("Окно существует, но может быть не видно")

            active_hwnd = win32gui.GetForegroundWindow()
            if active_hwnd == hwnd:
                print("Окно активно (на переднем плане)")
            else:
                print("Окно не активно - пытаемся активировать")
                win32gui.SetForegroundWindow(hwnd)

            time.sleep(1)
            return True

        except Exception as e:
            print(f"Ошибка при работе с окном: {e}")
            return False

    def find_configurator_window(self):
        """
        Находит окно конфигуратора по части заголовка (поддерживает №118 и №116)
        """
        windows = []

        def callback(hwnd, extra):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if "Конфигуратор ИВК«АБАК+»" in title:
                    windows.append((hwnd, title))
            return True

        win32gui.EnumWindows(callback, None)
        return windows

    def click_connection_button(self):
        """
        Нажимает на 5-ю кнопку в разделе Image конфигуратора
        """
        print("=== НАЖАТИЕ НА КНОПКУ В КОНФИГУРАТОРЕ ===")

        config_windows = self.find_configurator_window()

        if not config_windows:
            print("Не найдено окон конфигуратора")
            return False

        hwnd, window_title = config_windows[0]
        self.configurator_hwnd = hwnd
        self.configurator_window_title = window_title
        print(f"Найдено окно конфигуратора: '{window_title}'")

        try:
            if not self.ensure_window_visible(window_title=window_title, maximize=True):
                return False

            app1 = Application(backend='uia').connect(handle=hwnd)
            windo1 = app1.window(handle=hwnd)

            images = windo1.descendants(control_type="Image")
            fifth_button = images[5]

            rect = fifth_button.rectangle()
            center_x = (rect.left + rect.right) // 2
            center_y = (rect.top + rect.bottom) // 2

            print(f"Координаты 5-й кнопки: ({center_x}, {center_y})")

            pyautogui.moveTo(center_x, center_y)
            time.sleep(1)
            pyautogui.click(center_x, center_y)

            print("5-я кнопка в разделе Image нажата успешно")
            return True

        except Exception as e:
            print(f"Ошибка при нажатии кнопки: {e}")
            return False

    def enter_verifier_password(self, passwords_file="passwords.txt"):
        """
        Вводит только 3-й пароль (поверителя) из файла passwords.txt
        Пароль берется из 3-й строки файла
        """
        print("=== ВВОД ПАРОЛЯ ПОВЕРИТЕЛЯ ===")

        window_title = "Пароли"

        if not self.ensure_window_visible(window_title=window_title, maximize=False):
            return False

        hwnd = win32gui.FindWindow(None, window_title)
        if not hwnd:
            print("Окно не найдено")
            return False

        rect = win32gui.GetWindowRect(hwnd)
        x, y, right, bottom = rect
        width = right - x
        height = bottom - y

        print(f"Окно: X={x}, Y={y}, Width={width}, Height={height}")

        win32gui.SetForegroundWindow(hwnd)
        time.sleep(0.5)

        with open(passwords_file, 'r', encoding='utf-8') as f:
            lines = f.read().splitlines()

        if len(lines) < 3:
            print(f"Ошибка: в файле {passwords_file} менее 3 строк")
            return False

        third_password = lines[2]
        print(f"Пароль поверителя (3-я строка файла): {third_password}")

        third_field_rel_x = width // 2
        third_field_rel_y = height * 3 // 4 + 10
        abs_x = x + third_field_rel_x
        abs_y = y + third_field_rel_y

        print(f"Поле 3: клик в ({abs_x}, {abs_y})")

        pyautogui.click(abs_x, abs_y)
        time.sleep(0.3)

        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.1)

        pyautogui.write(third_password, interval=0.05)
        print(f"Введен пароль поверителя")
        time.sleep(0.3)

        pyautogui.press('enter')
        print("Пароль поверителя введен и Enter нажат")

        time.sleep(2)
        config_windows = self.find_configurator_window()
        if config_windows:
            hwnd, window_title = config_windows[0]
            self.ensure_window_visible(window_title=window_title, maximize=True)
            print("Главное окно конфигуратора снова активировано")

        return True

    def run(self, passwords_file="passwords.txt"):
        """
        Основной метод для запуска автоматизации
        """
        print("ЗАПУСК АВТОМАТИЗАЦИИ КОНФИГУРАТОРА")
        print("=" * 50)

        connection_success = self.click_connection_button()

        if connection_success:
            time.sleep(2)
            print("Ввод пароля поверителя...")
            self.enter_verifier_password(passwords_file)
        else:
            print("Не удалось найти или активировать конфигуратор")


if __name__ == "__main__":
    automation = ConfiguratorAutomation()
    automation.run()