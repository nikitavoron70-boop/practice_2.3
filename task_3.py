import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests
import json
import os


class CurrencyMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Мониторинг курса валют")
        self.root.geometry("900x700")

        self.url = "https://www.cbr-xml-daily.ru/daily_json.js"
        self.save_file = "currency_groups.json"
        self.rates = {}
        self.groups = {}

        self.load_groups()
        self.setup_ui()

    def setup_ui(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        rates_frame = ttk.Frame(notebook)
        notebook.add(rates_frame, text="Курсы валют")
        self.setup_rates_tab(rates_frame)

        groups_frame = ttk.Frame(notebook)
        notebook.add(groups_frame, text="Группы валют")
        self.setup_groups_tab(groups_frame)

    def setup_rates_tab(self, parent):
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=5)

        ttk.Button(btn_frame, text="Получить все курсы", command=self.show_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Очистить", command=self.clear_rates).pack(side=tk.LEFT, padx=5)

        search_frame = ttk.Frame(frame)
        search_frame.pack(pady=5)

        ttk.Label(search_frame, text="Код валюты:").pack(side=tk.LEFT, padx=5)
        self.code_entry = ttk.Entry(search_frame, width=10)
        self.code_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Найти", command=self.find_currency).pack(side=tk.LEFT, padx=5)

        self.rates_text = scrolledtext.ScrolledText(frame, height=25)
        self.rates_text.pack(fill=tk.BOTH, expand=True, pady=5)

    def setup_groups_tab(self, parent):
        main_frame = ttk.Frame(parent, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        left_frame = ttk.LabelFrame(main_frame, text="Группы", padding="5")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        self.groups_list = tk.Listbox(left_frame, height=15)
        self.groups_list.pack(fill=tk.BOTH, expand=True, pady=5)
        self.groups_list.bind('<<ListboxSelect>>', self.on_group_select)

        group_btn_frame = ttk.Frame(left_frame)
        group_btn_frame.pack(pady=5)

        ttk.Button(group_btn_frame, text="Создать группу", command=self.create_group).pack(side=tk.LEFT, padx=2)
        ttk.Button(group_btn_frame, text="Удалить группу", command=self.delete_group).pack(side=tk.LEFT, padx=2)

        right_frame = ttk.LabelFrame(main_frame, text="Валюты в группе", padding="5")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        self.currencies_list = tk.Listbox(right_frame, height=15)
        self.currencies_list.pack(fill=tk.BOTH, expand=True, pady=5)

        currency_btn_frame = ttk.Frame(right_frame)
        currency_btn_frame.pack(pady=5)

        ttk.Button(currency_btn_frame, text="Добавить", command=self.add_currency).pack(side=tk.LEFT, padx=2)
        ttk.Button(currency_btn_frame, text="Удалить", command=self.remove_currency).pack(side=tk.LEFT, padx=2)
        ttk.Button(currency_btn_frame, text="Показать курсы", command=self.show_group_rates).pack(side=tk.LEFT, padx=2)

        self.update_groups_list()

    def fetch_rates(self):
        try:
            response = requests.get(self.url, timeout=10)
            data = response.json()
            self.rates = data['Valute']
            return True
        except:
            messagebox.showerror("Ошибка", "Не удалось получить курсы валют")
            return False

    def show_all(self):
        if not self.fetch_rates():
            return

        self.rates_text.delete(1.0, tk.END)
        self.rates_text.insert(tk.END, "КУРСЫ ВАЛЮТ\n")
        self.rates_text.insert(tk.END, "=" * 70 + "\n\n")

        for code, info in self.rates.items():
            line = f"{code:6} {info['Name']:35} {info['Value']:10.2f} руб.\n"
            self.rates_text.insert(tk.END, line)

    def find_currency(self):
        code = self.code_entry.get().strip().upper()
        if not code:
            messagebox.showwarning("Предупреждение", "Введите код валюты")
            return

        if not self.fetch_rates():
            return

        if code in self.rates:
            info = self.rates[code]
            self.rates_text.delete(1.0, tk.END)
            self.rates_text.insert(tk.END, f"{code} - {info['Name']}\n")
            self.rates_text.insert(tk.END, "=" * 40 + "\n")
            self.rates_text.insert(tk.END, f"Курс: {info['Value']:.2f} руб.\n")
            self.rates_text.insert(tk.END, f"Номинал: {info['Nominal']}\n")
        else:
            messagebox.showerror("Ошибка", f"Валюта '{code}' не найдена")

    def clear_rates(self):
        self.rates_text.delete(1.0, tk.END)

    def create_group(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Создание группы")
        dialog.geometry("300x120")

        ttk.Label(dialog, text="Название группы:").pack(pady=10)
        entry = ttk.Entry(dialog)
        entry.pack(pady=5)

        def save():
            name = entry.get().strip()
            if name:
                if name in self.groups:
                    messagebox.showwarning("Предупреждение", "Группа уже существует")
                else:
                    self.groups[name] = []
                    self.save_groups()
                    self.update_groups_list()
                    messagebox.showinfo("Успех", f"Группа '{name}' создана")
                    dialog.destroy()
            else:
                messagebox.showwarning("Предупреждение", "Введите название")

        ttk.Button(dialog, text="Создать", command=save).pack(pady=10)

    def delete_group(self):
        selection = self.groups_list.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите группу")
            return

        group = self.groups_list.get(selection[0])
        if messagebox.askyesno("Подтверждение", f"Удалить группу '{group}'?"):
            del self.groups[group]
            self.save_groups()
            self.update_groups_list()
            self.currencies_list.delete(0, tk.END)

    def on_group_select(self, event):
        selection = self.groups_list.curselection()
        if selection:
            group = self.groups_list.get(selection[0])
            self.update_currencies_list(group)

    def update_groups_list(self):
        self.groups_list.delete(0, tk.END)
        for group in self.groups.keys():
            self.groups_list.insert(tk.END, group)

    def update_currencies_list(self, group):
        self.currencies_list.delete(0, tk.END)
        for currency in self.groups[group]:
            self.currencies_list.insert(tk.END, currency)

    def add_currency(self):
        selection = self.groups_list.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите группу")
            return

        group = self.groups_list.get(selection[0])

        dialog = tk.Toplevel(self.root)
        dialog.title("Добавление валюты")
        dialog.geometry("300x120")

        ttk.Label(dialog, text="Код валюты (USD, EUR):").pack(pady=10)
        entry = ttk.Entry(dialog)
        entry.pack(pady=5)

        def add():
            code = entry.get().strip().upper()
            if code:
                if not self.fetch_rates():
                    dialog.destroy()
                    return

                if code not in self.rates:
                    messagebox.showerror("Ошибка", f"Валюта '{code}' не найдена")
                elif code in self.groups[group]:
                    messagebox.showwarning("Предупреждение", "Валюта уже в группе")
                else:
                    self.groups[group].append(code)
                    self.save_groups()
                    self.update_currencies_list(group)
                    messagebox.showinfo("Успех", f"Валюта '{code}' добавлена")
                    dialog.destroy()
            else:
                messagebox.showwarning("Предупреждение", "Введите код валюты")

        ttk.Button(dialog, text="Добавить", command=add).pack(pady=10)

    def remove_currency(self):
        group_sel = self.groups_list.curselection()
        curr_sel = self.currencies_list.curselection()

        if not group_sel or not curr_sel:
            messagebox.showwarning("Предупреждение", "Выберите группу и валюту")
            return

        group = self.groups_list.get(group_sel[0])
        currency = self.currencies_list.get(curr_sel[0])

        if messagebox.askyesno("Подтверждение", f"Удалить валюту '{currency}'?"):
            self.groups[group].remove(currency)
            self.save_groups()
            self.update_currencies_list(group)

    def show_group_rates(self):
        selection = self.groups_list.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите группу")
            return

        group = self.groups_list.get(selection[0])

        if not self.fetch_rates():
            return

        currencies = self.groups[group]
        if not currencies:
            messagebox.showinfo("Информация", "Группа пуста")
            return

        self.rates_text.delete(1.0, tk.END)
        self.rates_text.insert(tk.END, f"ГРУППА: {group}\n")
        self.rates_text.insert(tk.END, "=" * 70 + "\n\n")

        for code in currencies:
            if code in self.rates:
                info = self.rates[code]
                self.rates_text.insert(tk.END, f"{code:6} {info['Name']:35} {info['Value']:10.2f} руб.\n")
            else:
                self.rates_text.insert(tk.END, f"{code:6} Данные недоступны\n")

    def save_groups(self):
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(self.groups, f, ensure_ascii=False, indent=4)
        except:
            pass

    def load_groups(self):
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, 'r', encoding='utf-8') as f:
                    self.groups = json.load(f)
            except:
                self.groups = {}


if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyMonitorApp(root)
    root.mainloop()