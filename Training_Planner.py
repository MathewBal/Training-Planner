import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = "trainings.json"

class TrainingPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner")
        self.root.geometry("800x500")

        self.trainings = []
        self.filtered_trainings = []

        # Поля ввода
        tk.Label(root, text="Дата (ГГГГ-ММ-ДД):").pack(pady=5)
        self.date_entry = tk.Entry(root, width=20)
        self.date_entry.pack()

        tk.Label(root, text="Тип тренировки:").pack(pady=5)
        self.type_entry = tk.Entry(root, width=20)
        self.type_entry.pack()

        tk.Label(root, text="Длительность (мин):").pack(pady=5)
        self.duration_entry = tk.Entry(root, width=20)
        self.duration_entry.pack()

        self.add_btn = tk.Button(root, text="Добавить тренировку", command=self.add_training)
        self.add_btn.pack(pady=10)

        # Фильтры
        filter_frame = tk.Frame(root)
        filter_frame.pack(pady=5)

        tk.Label(filter_frame, text="Фильтр по типу:").grid(row=0, column=0, padx=5)
        self.filter_type_entry = tk.Entry(filter_frame, width=15)
        self.filter_type_entry.grid(row=0, column=1, padx=5)
        self.filter_type_entry.bind("<KeyRelease>", self.apply_filters)

        tk.Label(filter_frame, text="Фильтр по дате:").grid(row=0, column=2, padx=5)
        self.filter_date_entry = tk.Entry(filter_frame, width=15)
        self.filter_date_entry.grid(row=0, column=3, padx=5)
        self.filter_date_entry.bind("<KeyRelease>", self.apply_filters)

        # Таблица
        self.tree = ttk.Treeview(root, columns=("date", "type", "duration"), show="headings")
        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип тренировки")
        self.tree.heading("duration", text="Длительность (мин)")
        self.tree.pack(expand=True, fill=tk.BOTH)

        # Загрузка данных
        self.load_from_json()
        self.refresh_table()

    def add_training(self):
        date = self.date_entry.get().strip()
        training_type = self.type_entry.get().strip()
        duration = self.duration_entry.get().strip()

        # Проверка даты
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Ошибка", "Дата должна быть в формате ГГГГ-ММ-ДД (например, 2025-03-30)")
            return

        # Проверка длительности
        try:
            duration_val = float(duration)
            if duration_val <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Длительность должна быть положительным числом")
            return

        if not training_type:
            messagebox.showerror("Ошибка", "Введите тип тренировки")
            return

        new_entry = {"date": date, "type": training_type, "duration": duration_val}
        self.trainings.append(new_entry)
        self.save_to_json()
        self.refresh_table()

        # Очистка полей
        self.date_entry.delete(0, tk.END)
        self.type_entry.delete(0, tk.END)
        self.duration_entry.delete(0, tk.END)

    def apply_filters(self, event=None):
        filter_type = self.filter_type_entry.get().strip().lower()
        filter_date = self.filter_date_entry.get().strip()

        self.filtered_trainings = []
        for t in self.trainings:
            type_match = filter_type in t["type"].lower() if filter_type else True
            date_match = filter_date == t["date"] if filter_date else True
            if type_match and date_match:
                self.filtered_trainings.append(t)
        self.refresh_table()

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        data = self.filtered_trainings if self.filtered_trainings else self.trainings
        for t in data:
            self.tree.insert("", tk.END, values=(t["date"], t["type"], t["duration"]))

    def save_to_json(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.trainings, f, ensure_ascii=False, indent=4)

    def load_from_json(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                self.trainings = json.load(f)

if __name__ == "__main__":
    root = tk.Tk()
    app = TrainingPlanner(root)
    root.mainloop()
