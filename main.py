import json
import os
import random
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
import requests

SETTINGS_FILE = "settings.json"
BASE_URL = "https://uselessfacts.jsph.pl/api/v2/facts/random"

class FactApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор интересных фактов (API)")
        self.root.geometry("800x600")

        self.settings = self.load_settings()
        self.current_fact = None
        self.found_facts = []

        self.create_widgets()
        self.apply_theme()

    def load_settings(self):
        """Загрузка настроек и избранного из JSON-файла."""
        default_settings = {"theme": "light", "favorites": []}
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return default_settings
        return default_settings

    def save_settings(self):
        """Сохранение пользовательских настроек в JSON-файл."""
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=4)
        except IOError as e:
            messagebox.showerror(
                "Ошибка сохранения", f"Не удалось сохранить настройки: {e}"
            )

    def create_widgets(self):
        """Создание элементов графического интерфейса."""
        top_frame = tk.Frame(self.root, pady=10, padx=10)
        top_frame.pack(fill=tk.X)

        tk.Label(top_frame, text="Поиск фактов:").pack(side=tk.LEFT, padx=5)
        
        # Вместо поиска по названию - просто кнопка случайного факта
        tk.Button(top_frame, text="Получить случайный факт", command=self.get_random_fact).pack(side=tk.LEFT, padx=5)
        
        # Кнопка смены темы (как у него)
        tk.Button(top_frame, text="Сменить тему", command=self.toggle_theme).pack(side=tk.RIGHT, padx=5)

        main_frame = tk.Frame(self.root, padx=10, pady=5)
        main_frame.pack(fill=tk.BOTH, expand=True)

        left_frame = tk.Frame(main_frame, width=250)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        tk.Label(left_frame, text="Избранные факты:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.fav_listbox = tk.Listbox(left_frame, width=35, height=20)
        self.fav_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        self.fav_listbox.bind("<<ListboxSelect>>", self.on_select_favorite)
        self.update_favorites_list()

        right_frame = tk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        header_frame = tk.Frame(right_frame)
        header_frame.pack(fill=tk.X)

        self.title_label = tk.Label(
            header_frame,
            text="Нажмите кнопку, чтобы получить факт",
            font=("Arial", 14, "bold"),
            wraplength=450,
            justify=tk.LEFT,
        )
        self.title_label.pack(side=tk.LEFT, anchor=tk.W)

        self.fav_btn = tk.Button(
            header_frame,
            text="В избранное",
            command=self.add_to_favorites,
            state=tk.DISABLED,
        )
        self.fav_btn.pack(side=tk.RIGHT)

        self.fact_text = scrolledtext.ScrolledText(
            right_frame, wrap=tk.WORD, font=("Arial", 11), state=tk.DISABLED
        )
        self.fact_text.pack(fill=tk.BOTH, expand=True, pady=10)

    def fetch_api(self):
        """Универсальный метод запроса к API с обработкой исключений."""
        try:
            response = requests.get(BASE_URL, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            messagebox.showerror(
                "Ошибка сети",
                "Отсутствует подключение к интернету или сервер недоступен.",
            )
        except requests.exceptions.Timeout:
            messagebox.showerror(
                "Ошибка сети", "Превышено время ожидания ответа от сервера."
            )
        except requests.exceptions.HTTPError as e:
            messagebox.showerror("Ошибка сервера", f"HTTP ошибка: {e}")
        except ValueError:
            messagebox.showerror(
                "Ошибка данных", "Получен некорректный ответ от API."
            )
        except Exception as e:
            messagebox.showerror("Неизвестная ошибка", f"Произошла ошибка: {e}")
        return None

    def get_random_fact(self):
        """Получение случайного факта."""
        data = self.fetch_api()
        if data and "text" in data:
            self.current_fact = data["text"]
            self.display_fact(self.current_fact)

    def on_select_favorite(self, event):
        """Загрузка факта из списка избранного."""
        selection = self.fav_listbox.curselection()
        if not selection:
            return
        fav_item = self.settings["favorites"][selection[0]]
        self.current_fact = fav_item
        self.display_fact(fav_item)

    def display_fact(self, text):
        """Вывод факта в текстовое поле."""
        self.title_label.config(text="Интересный факт")
        self.fav_btn.config(state=tk.NORMAL)

        full_text = f"{text}\n\n{'-' * 50}\n"

        self.fact_text.config(state=tk.NORMAL)
        self.fact_text.delete(1.0, tk.END)
        self.fact_text.insert(tk.END, full_text)
        self.fact_text.config(state=tk.DISABLED)

    def add_to_favorites(self):
        """Добавление текущего факта в избранное и сохранение настроек."""
        if not self.current_fact:
            return

        for item in self.settings["favorites"]:
            if item == self.current_fact:
                messagebox.showinfo("Избранное", "Этот факт уже есть в избранном.")
                return

        self.settings["favorites"].append(self.current_fact)
        self.save_settings()
        self.update_favorites_list()
        messagebox.showinfo("Успех", "Факт добавлен в избранное!")

    def update_favorites_list(self):
        """Обновление виджета списка избранного."""
        self.fav_listbox.delete(0, tk.END)
        for item in self.settings["favorites"]:
            short_text = item[:40] + "..." if len(item) > 40 else item
            self.fav_listbox.insert(tk.END, short_text)

    def toggle_theme(self):
        """Переключение светлой и темной темы с сохранением в файл."""
        self.settings["theme"] = (
            "dark" if self.settings["theme"] == "light" else "light"
        )
        self.save_settings()
        self.apply_theme()

    def apply_theme(self):
        """Применение цветовой схемы ко всем элементам окна."""
        is_dark = self.settings["theme"] == "dark"
        bg_color = "#2b2b2b" if is_dark else "#f0f0f0"
        fg_color = "#ffffff" if is_dark else "#000000"
        text_bg = "#3c3f41" if is_dark else "#ffffff"

        self.root.configure(bg=bg_color)
        for widget in self.root.winfo_children():
            self._style_widget(widget, bg_color, fg_color, text_bg)

    def _style_widget(self, widget, bg, fg, text_bg):
        try:
            if isinstance(widget, (tk.Frame, tk.Label)):
                widget.configure(bg=bg, fg=fg)
            elif isinstance(widget, (tk.Listbox, scrolledtext.ScrolledText, tk.Entry)):
                widget.configure(bg=text_bg, fg=fg)
        except tk.TclError:
            pass
        for child in widget.winfo_children():
            self._style_widget(child, bg, fg, text_bg)


if __name__ == "__main__":
    root = tk.Tk()
    app = FactApp(root)
    root.mainloop()