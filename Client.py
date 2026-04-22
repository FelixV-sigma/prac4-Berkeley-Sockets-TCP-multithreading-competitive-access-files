import socket
import sys
import os

HOST = '127.0.0.1'
PORT = 9090

def send_file(filepath):
    if not os.path.exists(filepath):
        print(f"Ошибка: Файл '{filepath}' не найден.")
        return

    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect((HOST, PORT))
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        print(f"[Client] Отправка файла '{filepath}' ({len(content.encode('utf-8'))} байт)...")
        client.send(content.encode('utf-8'))
        
        # Ждем ответ от сервера
        response = client.recv(1024).decode('utf-8')
        print(f"[Server Response] {response}")
        
        client.close()
    except ConnectionRefusedError:
        print("Ошибка: Не удалось подключиться к серверу. Убедитесь, что сервер запущен.")
    except Exception as e:
        print(f"Ошибка клиента: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python client.py <путь_к_файлу>")
        sys.exit(1)
    
    send_file(sys.argv[1])