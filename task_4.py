import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests


class GitHubApp:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub API клиент")
        self.root.geometry("900x700")

        self.base_url = "https://api.github.com"
        self.setup_ui()

    def setup_ui(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        profile_frame = ttk.Frame(notebook)
        notebook.add(profile_frame, text="Профиль пользователя")
        self.setup_profile_tab(profile_frame)

        repos_frame = ttk.Frame(notebook)
        notebook.add(repos_frame, text="Репозитории")
        self.setup_repos_tab(repos_frame)

        search_frame = ttk.Frame(notebook)
        notebook.add(search_frame, text="Поиск репозиториев")
        self.setup_search_tab(search_frame)

    def setup_profile_tab(self, parent):
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)

        input_frame = ttk.Frame(frame)
        input_frame.pack(pady=10)

        ttk.Label(input_frame, text="Имя пользователя:").pack(side=tk.LEFT, padx=5)
        self.profile_entry = ttk.Entry(input_frame, width=30)
        self.profile_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(input_frame, text="Получить", command=self.get_profile).pack(side=tk.LEFT, padx=5)

        self.profile_text = scrolledtext.ScrolledText(frame, height=25)
        self.profile_text.pack(fill=tk.BOTH, expand=True, pady=5)

    def setup_repos_tab(self, parent):
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)

        input_frame = ttk.Frame(frame)
        input_frame.pack(pady=10)

        ttk.Label(input_frame, text="Имя пользователя:").pack(side=tk.LEFT, padx=5)
        self.repos_entry = ttk.Entry(input_frame, width=30)
        self.repos_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(input_frame, text="Получить", command=self.get_repos).pack(side=tk.LEFT, padx=5)

        self.repos_text = scrolledtext.ScrolledText(frame, height=25)
        self.repos_text.pack(fill=tk.BOTH, expand=True, pady=5)

    def setup_search_tab(self, parent):
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)

        input_frame = ttk.Frame(frame)
        input_frame.pack(pady=10)

        ttk.Label(input_frame, text="Поисковый запрос:").pack(side=tk.LEFT, padx=5)
        self.search_entry = ttk.Entry(input_frame, width=40)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(input_frame, text="Найти", command=self.search_repos).pack(side=tk.LEFT, padx=5)

        self.search_text = scrolledtext.ScrolledText(frame, height=25)
        self.search_text.pack(fill=tk.BOTH, expand=True, pady=5)

    def get_profile(self):
        username = self.profile_entry.get().strip()
        if not username:
            messagebox.showwarning("Предупреждение", "Введите имя пользователя")
            return

        try:
            response = requests.get(f"{self.base_url}/users/{username}", timeout=10)

            if response.status_code == 200:
                data = response.json()

                self.profile_text.delete(1.0, tk.END)
                self.profile_text.insert(tk.END, f"ПРОФИЛЬ: {username}\n")
                self.profile_text.insert(tk.END, "=" * 50 + "\n\n")
                self.profile_text.insert(tk.END, f"Имя: {data.get('name', 'Не указано')}\n")
                self.profile_text.insert(tk.END, f"Логин: {data['login']}\n")
                self.profile_text.insert(tk.END, f"Ссылка: {data['html_url']}\n")
                self.profile_text.insert(tk.END, f"Репозитории: {data['public_repos']}\n")
                self.profile_text.insert(tk.END, f"Подписчики: {data['followers']}\n")
                self.profile_text.insert(tk.END, f"Подписки: {data['following']}\n")
                self.profile_text.insert(tk.END, f"Создан: {data['created_at'][:10]}\n")
            elif response.status_code == 404:
                messagebox.showerror("Ошибка", f"Пользователь '{username}' не найден")
            else:
                messagebox.showerror("Ошибка", f"Ошибка: {response.status_code}")
        except:
            messagebox.showerror("Ошибка", "Ошибка соединения")

    def get_repos(self):
        username = self.repos_entry.get().strip()
        if not username:
            messagebox.showwarning("Предупреждение", "Введите имя пользователя")
            return

        try:
            response = requests.get(f"{self.base_url}/users/{username}/repos", timeout=10)

            if response.status_code == 200:
                repos = response.json()

                self.repos_text.delete(1.0, tk.END)
                self.repos_text.insert(tk.END, f"РЕПОЗИТОРИИ: {username}\n")
                self.repos_text.insert(tk.END, "=" * 60 + "\n\n")

                if not repos:
                    self.repos_text.insert(tk.END, "Нет репозиториев\n")
                else:
                    for i, repo in enumerate(repos, 1):
                        self.repos_text.insert(tk.END, f"{i}. {repo['name']}\n")
                        self.repos_text.insert(tk.END, f"   Ссылка: {repo['html_url']}\n")
                        self.repos_text.insert(tk.END, f"   Язык: {repo.get('language', 'Не указан')}\n")
                        self.repos_text.insert(tk.END,
                                               f"   Видимость: {'Приватный' if repo['private'] else 'Публичный'}\n")
                        self.repos_text.insert(tk.END, f"   Ветка: {repo['default_branch']}\n")
                        self.repos_text.insert(tk.END,
                                               f"   Звезды: {repo['stargazers_count']} | Форки: {repo['forks_count']}\n\n")
            elif response.status_code == 404:
                messagebox.showerror("Ошибка", f"Пользователь '{username}' не найден")
            else:
                messagebox.showerror("Ошибка", f"Ошибка: {response.status_code}")
        except:
            messagebox.showerror("Ошибка", "Ошибка соединения")

    def search_repos(self):
        query = self.search_entry.get().strip()
        if not query:
            messagebox.showwarning("Предупреждение", "Введите поисковый запрос")
            return

        try:
            response = requests.get(f"{self.base_url}/search/repositories",
                                    params={"q": query, "per_page": 10},
                                    timeout=10)

            if response.status_code == 200:
                data = response.json()
                repos = data['items']

                self.search_text.delete(1.0, tk.END)
                self.search_text.insert(tk.END, f"ПОИСК: '{query}'\n")
                self.search_text.insert(tk.END, "=" * 60 + "\n\n")

                if not repos:
                    self.search_text.insert(tk.END, "Ничего не найдено\n")
                else:
                    for i, repo in enumerate(repos, 1):
                        self.search_text.insert(tk.END, f"{i}. {repo['full_name']}\n")
                        self.search_text.insert(tk.END, f"   Ссылка: {repo['html_url']}\n")
                        desc = repo.get('description', 'Нет описания')
                        if len(desc) > 100:
                            desc = desc[:100] + "..."
                        self.search_text.insert(tk.END, f"   Описание: {desc}\n")
                        self.search_text.insert(tk.END, f"   Язык: {repo.get('language', 'Не указан')}\n")
                        self.search_text.insert(tk.END,
                                                f"   Звезды: {repo['stargazers_count']} | Форки: {repo['forks_count']}\n\n")
            else:
                messagebox.showerror("Ошибка", f"Ошибка: {response.status_code}")
        except:
            messagebox.showerror("Ошибка", "Ошибка соединения")


if __name__ == "__main__":
    root = tk.Tk()
    app = GitHubApp(root)
    root.mainloop()