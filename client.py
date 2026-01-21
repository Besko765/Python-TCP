import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
import sys


class TCPClientGUI:
    def __init__(self, master, host='127.0.0.1', port=12345):
        self.master = master
        self.host = host
        self.port = port
        self.client_socket = None
        self.connected = False

        self.master.title("TCP Client")
        self.master.geometry("500x400")
        self.master.configure(bg='#f0f0f0')

        self.setup_ui()

    def setup_ui(self):
        """Konfiguracja interfejsu użytkownika"""
        connection_frame = tk.Frame(self.master, bg='#f0f0f0')
        connection_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(connection_frame, text="Host:", bg='#f0f0f0').grid(row=0, column=0, padx=5)
        self.host_entry = tk.Entry(connection_frame, width=20)
        self.host_entry.insert(0, self.host)
        self.host_entry.grid(row=0, column=1, padx=5)

        tk.Label(connection_frame, text="Port:", bg='#f0f0f0').grid(row=0, column=2, padx=5)
        self.port_entry = tk.Entry(connection_frame, width=10)
        self.port_entry.insert(0, str(self.port))
        self.port_entry.grid(row=0, column=3, padx=5)

        self.connect_button = tk.Button(
            connection_frame,
            text="Połącz",
            command=self.connect_to_server,
            bg='#4CAF50',
            fg='white',
            width=10
        )
        self.connect_button.grid(row=0, column=4, padx=10)

        tk.Label(self.master, text="Wiadomości:", bg='#f0f0f0').pack(anchor=tk.W, padx=10)

        self.message_area = scrolledtext.ScrolledText(
            self.master,
            width=60,
            height=15,
            state='normal',
            bg='white',
            fg='black'
        )
        self.message_area.pack(padx=10, pady=(0, 10), fill=tk.BOTH, expand=True)

        command_frame = tk.Frame(self.master, bg='#f0f0f0')
        command_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(command_frame, text="Komenda:", bg='#f0f0f0').pack(side=tk.LEFT, padx=5)

        self.command_entry = tk.Entry(command_frame, width=40)
        self.command_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.command_entry.bind('<Return>', lambda e: self.send_command())

        self.send_button = tk.Button(
            command_frame,
            text="Wyślij",
            command=self.send_command,
            bg='#2196F3',
            fg='white',
            width=10
        )
        self.send_button.pack(side=tk.LEFT, padx=5)

        info_frame = tk.Frame(self.master, bg='#e0e0e0', relief=tk.RIDGE, borderwidth=2)
        info_frame.pack(padx=10, pady=5, fill=tk.X)

        info_text = "Dostępne komendy:\nHELLO - powitanie, TIME - aktualny czas, EXIT - zakończenie połączenia"
        tk.Label(info_frame, text=info_text, bg='#e0e0e0', justify=tk.LEFT).pack(padx=5, pady=5)

    def connect_to_server(self):
        """Nawiązanie połączenia z serwerem"""
        if self.connected:
            self.disconnect_from_server()
            return

        try:
            self.host = self.host_entry.get()
            self.port = int(self.port_entry.get())

            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            self.connected = True

            self.connect_button.config(text="Rozłącz", bg='#f44336')
            self.log_message(f"Połączono z serwerem {self.host}:{self.port}")

            self.receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
            self.receive_thread.start()

        except Exception as e:
            messagebox.showerror("Błąd", f"Nie można połączyć się z serwerem: {e}")

    def disconnect_from_server(self):
        """Rozłączenie z serwerem"""
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
        self.connected = False
        self.connect_button.config(text="Połącz", bg='#4CAF50')
        self.log_message("Rozłączono z serwerem")

    def send_command(self):
        """Wysłanie komendy do serwera"""
        if not self.connected:
            messagebox.showwarning("Brak połączenia", "Najpierw połącz się z serwerem!")
            return

        command = self.command_entry.get().strip()
        if not command:
            return

        try:
            self.client_socket.send(command.encode('utf-8'))
            self.log_message(f"Wysłano: {command}")
            self.command_entry.delete(0, tk.END)

            if command.upper() == "EXIT":
                self.master.after(1000, self.disconnect_from_server)

        except Exception as e:
            self.log_message(f"Błąd wysyłania: {e}")
            self.disconnect_from_server()

    def receive_messages(self):
        """Odbieranie wiadomości od serwera"""
        while self.connected:
            try:
                data = self.client_socket.recv(1024)
                if not data:
                    break

                message = data.decode('utf-8')
                self.master.after(0, self.log_message, f"Serwer: {message}")

            except ConnectionAbortedError:
                break
            except Exception as e:
                self.master.after(0, self.log_message, f"Błąd odbierania: {e}")
                break

        self.master.after(0, self.disconnect_from_server)

    def log_message(self, message):
        """Dodanie wiadomości do obszaru wiadomości"""
        self.message_area.config(state='normal')
        self.message_area.insert(tk.END, message + "\n")
        self.message_area.config(state='disabled')
        self.message_area.see(tk.END)

    def on_closing(self):
        """Zamykanie aplikacji"""
        if self.connected:
            self.disconnect_from_server()
        self.master.destroy()


def main():
    root = tk.Tk()
    client = TCPClientGUI(root)

    root.protocol("WM_DELETE_WINDOW", client.on_closing)

    root.mainloop()


if __name__ == "__main__":
    main()