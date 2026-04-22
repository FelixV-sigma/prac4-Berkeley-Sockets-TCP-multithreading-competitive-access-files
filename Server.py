import socket
import threading
import time
from datetime import datetime

# --- Глобальные разделяемые ресурсы ---
# 1. Общий счетчик транзакций (усложнение)
transaction_counter = 0
# 2. Мьютекс (замок) для защиты файла и счетчика
lock = threading.Lock()

HOST = '127.0.0.1'
PORT = 9090
LOG_FILE = 'server_storage.txt'

def handle_client(conn, addr):
    """
    Функция, выполняемая в отдельном потоке для каждого подключенного клиента.
    """
    global transaction_counter
    thread_id = threading.get_ident() # Получаем ID текущего потока
    
    print(f"[+] Подключен клиент {addr} | Поток ID: {thread_id}")
    
    try:
        # Принимаем данные от клиента (максимум 4096 байт за раз)
        # В реальной жизни лучше принимать в цикле, но для демонстрации текстовых файлов до 4Кб этого хватит
        data = conn.recv(4096).decode('utf-8')
        
        if not data:
            return

        # Формируем строку для записи в лог
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        data_size = len(data.encode('utf-8')) # Реальный размер в байтах
        
        log_entry = (
            f"{'='*50}\n"
            f"Timestamp: {timestamp}\n"
            f"Thread ID: {thread_id}\n"
            f"Client: {addr}\n"
            f"Data Size: {data_size} bytes\n"
            f"Content:\n{data}\n"
        )

        # --- КРИТИЧЕСКАЯ СЕКЦИЯ ---
        # Используем контекстный менеджер 'with' как требуется в усложнении
        with lock:
            # Увеличиваем общий счетчик
            transaction_counter += 1
            current_transaction_num = transaction_counter
            
            print(f"[Lock Acquired] Поток {thread_id} вошел в критическую секцию. Транзакция #{current_transaction_num}")
            
            # ИМИТАЦИЯ ЗАДЕРЖКИ (искусственно повышает шанс Race Condition без блокировки)
            # Представьте, что запись на диск идет очень медленно (0.5 секунды)
            time.sleep(0.5) 
            
            # Запись в общий файл
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(f"Transaction #{current_transaction_num}\n")
                f.write(log_entry)
                f.write(f"{'='*50}\n\n")
                
            print(f"[Lock Released] Поток {thread_id} завершил запись. Транзакция #{current_transaction_num}.")

        # Отправляем клиенту подтверждение
        response = f"OK: File accepted. Total server transactions: {current_transaction_num}"
        conn.send(response.encode('utf-8'))
        
    except Exception as e:
        print(f"[-] Ошибка с клиентом {addr}: {e}")
    finally:
        conn.close()
        print(f"[-] Отключен клиент {addr}")

def start_server():
    # Очищаем файл лога при каждом новом запуске сервера для чистоты эксперимента
    open(LOG_FILE, 'w').close()
    print(f"[Server] Файл лога '{LOG_FILE}' очищен.")
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)
    
    print(f"[Server] Запущен на {HOST}:{PORT}")
    print("[Server] Ожидание подключений...")
    
    try:
        while True:
            conn, addr = server.accept()
            # Создаем новый поток для каждого клиента
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.start()
    except KeyboardInterrupt:
        print("\n[Server] Остановка сервера.")
    finally:
        server.close()

if __name__ == "__main__":
    start_server()