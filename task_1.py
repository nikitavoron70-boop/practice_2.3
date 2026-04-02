import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests


class HTTPMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("HTTP мониторинг")
        self.root.geometry("800x600")

        self.urls = [
            "https://github.com/",
            "https://www.binance.com/en",
            "https://tomtit.tomsk.ru/",
            "https://jsonplaceholder.typicode.com/",
            "https://moodle.tomtit-tomsk.ru/"
        ]

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="Список URL для проверки:").pack(anchor=tk.W)

        self.url_listbox = tk.Listbox(main_frame, height=6)
        self.url_listbox.pack(fill=tk.X, pady=5)

        for url in self.urls:
            self.url_listbox.insert(tk.END, url)

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=5)

        ttk.Button(button_frame, text="Проверить все", command=self.check_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Проверить выбранный", command=self.check_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Очистить", command=self.clear_results).pack(side=tk.LEFT, padx=5)

        ttk.Label(main_frame, text="Результаты:").pack(anchor=tk.W, pady=(10, 0))

        self.results_text = scrolledtext.ScrolledText(main_frame, height=20)
        self.results_text.pack(fill=tk.BOTH, expand=True, pady=5)

    def check_url(self, url):
        try:
            response = requests.get(url, timeout=10, allow_redirects=True)

            if response.status_code == 200:
                status = "доступен"
            elif response.status_code == 403:
                status = "вход запрещен"
            elif response.status_code == 404:
                status = "не найден"
            elif response.status_code >= 500:
                status = "ошибка сервера"
            else:
                status = "доступен с кодом"

            return f"{url} – {status} – {response.status_code}\n"

        except requests.exceptions.Timeout:
            return f"{url} – не доступен – таймаут\n"
        except requests.exceptions.ConnectionError:
            return f"{url} – не доступен – ошибка соединения\n"
        except Exception as e:
            return f"{url} – не доступен – {str(e)[:50]}\n"

    def check_all(self):
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "Проверка всех адресов...\n\n")

        for url in self.urls:
            result = self.check_url(url)
            self.results_text.insert(tk.END, result)
            self.results_text.see(tk.END)
            self.root.update()

    def check_selected(self):
        selection = self.url_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите URL для проверки")
            return

        url = self.url_listbox.get(selection[0])
        self.results_text.insert(tk.END, f"\nПроверка: {url}\n")
        result = self.check_url(url)
        self.results_text.insert(tk.END, result)
        self.results_text.see(tk.END)

    def clear_results(self):
        self.results_text.delete(1.0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = HTTPMonitorApp(root)
    root.mainloop()