# server/server.py
import json
import ssl
import argparse
from http.server import HTTPServer, BaseHTTPRequestHandler
import os
from datetime import datetime
import random


class StocksHandler(BaseHTTPRequestHandler):
    """Обработчик HTTP запросов"""

    def do_GET(self):
        """Обработка GET запросов"""

        if self.path == '/stocks-data.json':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            # Загружаем и отправляем данные
            with open('data/stocks-data.json', 'r', encoding='utf-8') as f:
                data = f.read()
            self.wfile.write(data.encode('utf-8'))

        elif self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b'<h1>SSL Pinning Lab Server</h1><p>Server is running</p>')

        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        """Кастомное логирование"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {args[0]}")


def update_stocks_data():
    """Обновление данных о акциях (реальные данные)"""

    stocks = [
        {"symbol": "AAPL", "name": "Apple Inc.", "price": round(175.32 + random.uniform(-5, 5), 2)},
        {"symbol": "GOOGL", "name": "Alphabet Inc.", "price": round(142.56 + random.uniform(-4, 4), 2)},
        {"symbol": "MSFT", "name": "Microsoft Corp.", "price": round(378.85 + random.uniform(-6, 6), 2)},
        {"symbol": "AMZN", "name": "Amazon.com Inc.", "price": round(145.23 + random.uniform(-3, 3), 2)},
        {"symbol": "TSLA", "name": "Tesla Inc.", "price": round(238.45 + random.uniform(-8, 8), 2)},
        {"symbol": "META", "name": "Meta Platforms Inc.", "price": round(312.67 + random.uniform(-5, 5), 2)},
        {"symbol": "NVDA", "name": "NVIDIA Corp.", "price": round(892.34 + random.uniform(-10, 10), 2)},
        {"symbol": "JPM", "name": "JPMorgan Chase", "price": round(165.78 + random.uniform(-3, 3), 2)},
    ]

    data = {
        "timestamp": datetime.now().isoformat(),
        "stocks": stocks,
        "market_status": "open" if 9 <= datetime.now().hour <= 17 else "closed"
    }

    os.makedirs("data", exist_ok=True)
    with open("data/stocks-data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Данные обновлены: {len(stocks)} акций")


def run_server(use_valid_cert=True):
    """Запуск сервера с выбранным сертификатом"""

    server_address = ('localhost', 8443)

    # Обновляем данные при старте
    update_stocks_data()

    # Создаем HTTP сервер
    httpd = HTTPServer(server_address, StocksHandler)

    # Настраиваем SSL
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

    if use_valid_cert:
        cert_file = 'certs/cert_a.pem'
        key_file = 'certs/key_a.pem'
        print(f"\n🔒 Используется ВАЛИДНЫЙ сертификат (cert A)")
    else:
        cert_file = 'certs/cert_b.pem'
        key_file = 'certs/key_b.pem'
        print(f"\n⚠️ Используется НЕВАЛИДНЫЙ сертификат (cert B)")

    context.load_cert_chain(cert_file, key_file)
    httpd.socket = context.wrap_socket(httpd.socket, server_side=True)

    print(f"🚀 Сервер запущен на https://{server_address[0]}:{server_address[1]}")
    print(f"📊 Данные доступны по адресу: https://{server_address[0]}:{server_address[1]}/stocks-data.json")
    print("Нажмите Ctrl+C для остановки\n")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Сервер остановлен")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='SSL Pinning Lab Server')
    parser.add_argument('--invalid', action='store_true',
                        help='Использовать невалидный сертификат (cert B)')
    parser.add_argument('--update', action='store_true',
                        help='Обновить данные и выйти')

    args = parser.parse_args()

    if args.update:
        update_stocks_data()
        print("Данные обновлены!")
    else:
        # Запускаем сервер с выбранным сертификатом
        run_server(use_valid_cert=not args.invalid)