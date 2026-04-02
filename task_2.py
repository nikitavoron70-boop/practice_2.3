import tkinter as tk
from tkinter import ttk
import psutil
import threading
import time


class SystemMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Системный монитор")
        self.root.geometry("500x400")

        self.monitoring = False
        self.monitor_thread = None

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="Загрузка CPU:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W,
                                                                                     pady=5)
        self.cpu_label = ttk.Label(main_frame, text="0%", font=("Arial", 10))
        self.cpu_label.grid(row=0, column=1, sticky=tk.W, padx=10, pady=5)

        self.cpu_bar = ttk.Progressbar(main_frame, length=300, mode='determinate')
        self.cpu_bar.grid(row=0, column=2, pady=5)

        ttk.Label(main_frame, text="Использование RAM:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=tk.W,
                                                                                          pady=5)
        self.ram_label = ttk.Label(main_frame, text="0%", font=("Arial", 10))
        self.ram_label.grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)

        self.ram_bar = ttk.Progressbar(main_frame, length=300, mode='determinate')
        self.ram_bar.grid(row=1, column=2, pady=5)

        ttk.Label(main_frame, text="Загрузка диска:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W,
                                                                                       pady=5)
        self.disk_label = ttk.Label(main_frame, text="0%", font=("Arial", 10))
        self.disk_label.grid(row=2, column=1, sticky=tk.W, padx=10, pady=5)

        self.disk_bar = ttk.Progressbar(main_frame, length=300, mode='determinate')
        self.disk_bar.grid(row=2, column=2, pady=5)

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=20)

        self.start_btn = ttk.Button(button_frame, text="Запустить мониторинг", command=self.start_monitoring)
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = ttk.Button(button_frame, text="Остановить мониторинг", command=self.stop_monitoring,
                                   state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.update_btn = ttk.Button(button_frame, text="Обновить", command=self.update_stats)
        self.update_btn.pack(side=tk.LEFT, padx=5)

        self.update_stats()

    def update_stats(self):
        try:
            cpu = psutil.cpu_percent(interval=0.5)
            memory = psutil.virtual_memory().percent
            disk = psutil.disk_usage('/').percent

            self.cpu_label.config(text=f"{cpu:.1f}%")
            self.cpu_bar['value'] = cpu

            self.ram_label.config(text=f"{memory:.1f}%")
            self.ram_bar['value'] = memory

            self.disk_label.config(text=f"{disk:.1f}%")
            self.disk_bar['value'] = disk
        except:
            pass

    def monitor_loop(self):
        while self.monitoring:
            self.update_stats()
            time.sleep(2)

    def start_monitoring(self):
        self.monitoring = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.update_btn.config(state=tk.DISABLED)

        self.monitor_thread = threading.Thread(target=self.monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()

    def stop_monitoring(self):
        self.monitoring = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.update_btn.config(state=tk.NORMAL)


if __name__ == "__main__":
    root = tk.Tk()
    app = SystemMonitorApp(root)
    root.mainloop()