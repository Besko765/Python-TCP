import socket
import threading
import time
from datetime import datetime
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TCPServer:
    def __init__(self, host='127.0.0.1', port=12345):
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = False
        self.client_threads = []

    def start(self):
        """Uruchomienie serwera"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True

            logger.info(f"Serwer uruchomiony na {self.host}:{self.port}")
            print(f"Serwer nasłuchuje na {self.host}:{self.port}")
            print("Naciśnij Ctrl+C aby zatrzymać serwer\n")

            while self.running:
                try:
                    client_socket, client_address = self.server_socket.accept()
                    logger.info(f"Nowe połączenie od {client_address}")

                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    self.client_threads.append(client_thread)

                except OSError:
                    break

        except KeyboardInterrupt:
            logger.info("Serwer zatrzymany przez użytkownika")
        except Exception as e:
            logger.error(f"Błąd serwera: {e}")
        finally:
            self.stop()

    def handle_client(self, client_socket, client_address):
        """Obsługa pojedynczego klienta"""
        client_ip, client_port = client_address

        try:
            while True:
                data = client_socket.recv(1024).decode('utf-8').strip()

                if not data:
                    logger.info(f"Klient {client_ip}:{client_port} rozłączył się")
                    break

                logger.info(f"Otrzymano od {client_ip}:{client_port}: {data}")

                response = self.process_command(data, client_ip, client_port)

                client_socket.send(response.encode('utf-8'))

                if data.upper() == "EXIT":
                    logger.info(f"Zamknięcie połączenia z {client_ip}:{client_port}")
                    break

        except ConnectionResetError:
            logger.info(f"Połączenie z {client_ip}:{client_port} zostało zerwane")
        except Exception as e:
            logger.error(f"Błąd obsługi klienta {client_ip}:{client_port}: {e}")
        finally:
            client_socket.close()

    def process_command(self, command, client_ip, client_port):
        """Przetwarzanie komend od klienta"""
        cmd = command

        if cmd == "HELLO":
            return f"HELLO, CLIENT {client_ip}:{client_port}"

        elif cmd == "TIME":
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return current_time

        elif cmd == "EXIT":
            return "GOODBYE"

        else:
            return "UNKNOWN COMMAND"

    def stop(self):
        """Zatrzymanie serwera"""
        self.running = False

        if self.server_socket:
            self.server_socket.close()
            logger.info("Serwer zatrzymany")

        for thread in self.client_threads:
            thread.join(timeout=1)


def main():
    server = TCPServer(host='127.0.0.1', port=12345)
    server.start()


if __name__ == "__main__":
    main()