# client/client.py
import ssl
import json
import tkinter as tk
from tkinter import ttk, messagebox
import urllib.request
import urllib.error
import threading
from datetime import datetime
import random

# ⚠️ ВАЖНО: Сначала запустите generate_certs.py, затем откройте файл server/certs/cert_a.pem
# и скопируйте его содержимое сюда (включая BEGIN и END CERTIFICATE)

PINNED_CERT = """-----BEGIN CERTIFICATE-----
MIIDgzCCAmugAwIBAgIUFE849p8g6GzKhP+TSYPbg3pukm0wDQYJKoZIhvcNAQEL
BQAwUTELMAkGA1UEBhMCUlUxDzANBgNVBAgMBk1vc2NvdzEPMA0GA1UEBwwGTW9z
Y293MQwwCgYDVQQKDANMYWIxEjAQBgNVBAMMCWxvY2FsaG9zdDAeFw0yNjAzMjMx
MDE0MDNaFw0yNzAzMjMxMDE0MDNaMFExCzAJBgNVBAYTAlJVMQ8wDQYDVQQIDAZN
b3Njb3cxDzANBgNVBAcMBk1vc2NvdzEMMAoGA1UECgwDTGFiMRIwEAYDVQQDDAls
b2NhbGhvc3QwggEiMA0GCSqGSIb3DQEBAQUAA4IBDwAwggEKAoIBAQDjaAH26O+Y
EALSKqzNeHu+cTDS2YXh2bmQrgo2p8JcAHpGEcJXjqS1dP0SxLJT4z1kuuo1XGwP
yfE+O0zhnzswzLVtao7m9PpWOFC8+tcC3JQr7E+eU7wRmTccC8WuQu8AC7gFDL8s
+4kkTEEzYDvRGvJzo1rbQESwC0r6RPYOOCOJ2gev5/m1DCwJu2PmwwZ2sSibJ4sq
yWpFe5Hw8Ao6CIHTF2o3+EX26L7VvhCE9TLy2/7RJm2sTMGWqjhw4j5bhLzloXEN
cvWWWjstAmwqMTzHC2xcG2nLOti//tuoPQ00BgKu2tv4ifin281qPALv70lNUeHE
iWdBXQNILkbDAgMBAAGjUzBRMB0GA1UdDgQWBBRyemJfUOLfbzAIsKM0MWXmxhIJ
JDAfBgNVHSMEGDAWgBRyemJfUOLfbzAIsKM0MWXmxhIJJDAPBgNVHRMBAf8EBTAD
AQH/MA0GCSqGSIb3DQEBCwUAA4IBAQC6KO+ZExWVs9nzC6JsxvGNCCvmQY4As4MU
Lm22kw9+No85XVYhBfXYQUNbhEMep77fPZtcgOYB1VZ0MTS0a+0F2UXQktpnyiMN
bpFkdF9ypng4U64HiAAWj1h5pZ372ZA3x7OKdn3QLdSazYTQhmY9OqvrHMvpJ1Tf
+JaZw5Qeu+f4o5QD0loaehYz4Qfm5sYYMVbV3oXIT0pbct+MVSK+XDZKLGQc5yVb
iWlai3d8BMk+4Z0Q+BdyS/IHpcAsrFyio0UHUWhtYHMgXDcO9I2xwMSPkCVjz09G
mNTNpkpcUzF9YCz8brMUP763xTbNL4c323IhEBdzOxV3Mz+dhiq1
-----END CERTIFICATE-----"""


class StockApp:
    """Приложение для отображения данных об акциях"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Stock Market Viewer - SSL Pinning Lab")
        self.root.geometry("800x600")
        self.root.configure(bg='#1e1e2e')

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        """Настройка интерфейса"""

        # Заголовок
        title_frame = tk.Frame(self.root, bg='#1e1e2e')
        title_frame.pack(fill='x', padx=20, pady=(20, 10))

        title = tk.Label(title_frame, text="📈 Stock Market Data",
                         font=('Arial', 24, 'bold'), bg='#1e1e2e', fg='#cdd6f4')
        title.pack(side='left')

        self.status_label = tk.Label(title_frame, text="🔄 Loading...",
                                     font=('Arial', 10), bg='#1e1e2e', fg='#89b4fa')
        self.status_label.pack(side='right', pady=10)

        # Информация о сервере
        info_frame = tk.Frame(self.root, bg='#313244')
        info_frame.pack(fill='x', padx=20, pady=5)

        self.server_info = tk.Label(info_frame, text="Server: Not connected",
                                    font=('Arial', 9), bg='#313244', fg='#a6adc8')
        self.server_info.pack(pady=5)

        self.timestamp_label = tk.Label(info_frame, text="Last update: --",
                                        font=('Arial', 9), bg='#313244', fg='#a6adc8')
        self.timestamp_label.pack(pady=5)

        # Таблица для отображения данных
        columns = ('symbol', 'name', 'price', 'change')
        self.tree = ttk.Treeview(self.root, columns=columns, show='headings', height=15)

        # Настройка стилей
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Treeview', background='#1e1e2e', fieldbackground='#1e1e2e',
                        foreground='#cdd6f4', rowheight=30)
        style.configure('Treeview.Heading', background='#313244', foreground='#cdd6f4',
                        font=('Arial', 11, 'bold'))
        style.map('Treeview', background=[('selected', '#45475a')])

        # Определение колонок
        self.tree.heading('symbol', text='Symbol')
        self.tree.heading('name', text='Company')
        self.tree.heading('price', text='Price (USD)')
        self.tree.heading('change', text='Change')

        self.tree.column('symbol', width=80, anchor='center')
        self.tree.column('name', width=250, anchor='w')
        self.tree.column('price', width=120, anchor='e')
        self.tree.column('change', width=100, anchor='center')

        # Скроллбар
        scrollbar = ttk.Scrollbar(self.root, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Размещение
        self.tree.pack(side='left', fill='both', expand=True, padx=(20, 0), pady=10)
        scrollbar.pack(side='right', fill='y', padx=(0, 20), pady=10)

        # Кнопки управления
        button_frame = tk.Frame(self.root, bg='#1e1e2e')
        button_frame.pack(fill='x', padx=20, pady=10)

        refresh_btn = tk.Button(button_frame, text="🔄 Refresh", command=self.refresh_data,
                                font=('Arial', 11), bg='#89b4fa', fg='#1e1e2e',
                                activebackground='#74c7ec', cursor='hand2')
        refresh_btn.pack(side='left', padx=5)

        quit_btn = tk.Button(button_frame, text="❌ Quit", command=self.root.quit,
                             font=('Arial', 11), bg='#f38ba8', fg='#1e1e2e',
                             activebackground='#eba0ac', cursor='hand2')
        quit_btn.pack(side='right', padx=5)

        # Информация о рынке
        self.market_label = tk.Label(self.root, text="",
                                     font=('Arial', 10, 'bold'), bg='#1e1e2e', fg='#a6adc8')
        self.market_label.pack(pady=5)

    def load_data(self):
        """Загрузка данных в отдельном потоке"""
        thread = threading.Thread(target=self.fetch_data)
        thread.daemon = True
        thread.start()

    def fetch_data(self):
        """Получение данных с сервера с SSL Pinning"""
        url = "https://localhost:8443/stocks-data.json"

        try:
            # Создаем SSL контекст
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_REQUIRED

            # Загружаем зашитый сертификат
            import tempfile
            import os

            with tempfile.NamedTemporaryFile(mode='w', suffix='.pem', delete=False) as f:
                f.write(PINNED_CERT)
                temp_cert_path = f.name

            try:
                # Указываем только наш сертификат как доверенный
                context.load_verify_locations(temp_cert_path)

                # Создаем запрос
                req = urllib.request.Request(url)

                # Добавляем таймаут
                with urllib.request.urlopen(req, context=context, timeout=10) as response:
                    data = json.loads(response.read().decode('utf-8'))

                    # Обновляем UI в основном потоке
                    self.root.after(0, self.update_ui, data, True)

            finally:
                # Удаляем временный файл
                try:
                    os.unlink(temp_cert_path)
                except:
                    pass

        except ssl.SSLError as e:
            error_msg = f"SSL ERROR: Certificate mismatch!\n\nServer certificate is not trusted.\n\nDetails: {str(e)}"
            self.root.after(0, self.update_ui, None, False, error_msg)

        except urllib.error.URLError as e:
            error_msg = f"Connection error!\n\nCannot connect to server.\n\nDetails: {str(e)}"
            self.root.after(0, self.update_ui, None, False, error_msg)

        except Exception as e:
            error_msg = f"Unexpected error!\n\n{str(e)}"
            self.root.after(0, self.update_ui, None, False, error_msg)

    def update_ui(self, data, success, error_msg=None):
        """Обновление интерфейса"""

        if success and data:
            self.status_label.config(text="✅ Connected")
            self.server_info.config(text="Server: localhost:8443 (SSL Pinning: ACTIVE)")

            timestamp = data.get('timestamp', '')
            if timestamp:
                dt = datetime.fromisoformat(timestamp)
                self.timestamp_label.config(text=f"Last update: {dt.strftime('%Y-%m-%d %H:%M:%S')}")

            # Очищаем таблицу
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Добавляем данные
            for stock in data.get('stocks', []):
                symbol = stock.get('symbol', '')
                name = stock.get('name', '')
                price = f"${stock.get('price', 0):.2f}"

                # Генерация случайного изменения
                change_val = random.uniform(-5, 5)
                if change_val >= 0:
                    change = f"+{change_val:.2f}% 📈"
                else:
                    change = f"{change_val:.2f}% 📉"

                self.tree.insert('', 'end', values=(symbol, name, price, change))

            # Информация о рынке
            market_status = data.get('market_status', 'unknown')
            status_text = f"Market Status: {market_status.upper()}"
            if market_status == 'open':
                status_text += " 🟢"
            else:
                status_text += " 🔴"

            self.market_label.config(text=status_text)

        else:
            self.status_label.config(text="❌ Connection Failed")
            self.server_info.config(text="Server: Connection ERROR")
            messagebox.showerror("SSL Pinning Error", error_msg)

    def refresh_data(self):
        """Обновление данных"""
        self.status_label.config(text="🔄 Refreshing...")
        self.load_data()

    def run(self):
        """Запуск приложения"""
        self.root.mainloop()


if __name__ == "__main__":
    print("=" * 50)
    print("SSL Pinning Lab - Stock Market Client")
    print("=" * 50)
    print("⚠️  Убедитесь, что сервер запущен!")
    print("⚠️  Сертификат должен быть зашит в приложение")
    print("=" * 50)

    app = StockApp()
    app.run()