# generate_certs.py
import subprocess
import os


def generate_cert(cert_name, common_name):
    """Генерация самоподписанного сертификата"""

    # Создаем директорию для сертификатов
    os.makedirs("server/certs", exist_ok=True)

    # Генерируем приватный ключ
    subprocess.run([
        "openssl", "genrsa", "-out", f"server/certs/key_{cert_name}.pem", "2048"
    ], check=True)

    # Генерируем сертификат
    subprocess.run([
        "openssl", "req", "-new", "-x509", "-key", f"server/certs/key_{cert_name}.pem",
        "-out", f"server/certs/cert_{cert_name}.pem", "-days", "365",
        "-subj", f"/C=RU/ST=Moscow/L=Moscow/O=Lab/CN={common_name}"
    ], check=True)

    print(f"Сертификат {cert_name} сгенерирован")


if __name__ == "__main__":
    # Генерируем два сертификата
    generate_cert("a", "localhost")
    generate_cert("b", "localhost")
    print("\nГенерация завершена!")