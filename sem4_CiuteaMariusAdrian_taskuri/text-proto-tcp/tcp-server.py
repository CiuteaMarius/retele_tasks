import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

class State:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
        return f"{key} added"

    def get(self, key):
        with self.lock:
            return self.data.get(key, "Key not found")

    def remove(self, key):
        with self.lock:
            if key in self.data:
                del self.data[key]
                return f"{key} removed"
            return "Key not found"
    
    def list(self):
        with self.lock:
            rezultat = ""
            if not self.data:
                return "Nu exista perechi key-value in dictionar. Lista este goala."
            else:
                for e in self.data:
                    rezultat += f"\ncheie = {e}, valoare = {self.data[e]};"
                return rezultat
            
    def count(self):
        with self.lock:
            contor = 0
            for e in self.data:
                contor += 1
            return f"Numarul de elemente din dictionar este: {contor}"
        
    def clear(self):
        with self.lock:
            if not self.data:
                return "Dictionarul este deja gol."
            else:
                self.data.clear()
                return "Dictionarul a fost golit cu succes."
    
    def update(self, key, value):
        with self.lock:
            if key not in self.data:
                return "Nu exista o inregsitrare in dictionar cu aceasta cheie."
            elif self.data[key] == value:
                return "Valoarea veche coincide exact cu valoarea noua. Va rugam sa introduceti o alta valoare."
            else:
                oldValue = self.data[key]
                self.data[key] = value
                return f"La elementul cu cheia {key}, ati modificat cu succes din vechea valoare {oldValue} in noua valoare {self.data[key]}."

    def pop(self, key):
        with self.lock:
            if key not in self.data:
                return "Nu exista o inregsitrare in dictionar cu aceasta cheie."
            else:
                v = self.data[key]
                del self.data[key]
                return f"Valoarea cautata este {v}. Aceasta a fost stearsa cu succes."
    
    def quit(self):
        with self.lock:
            return "Serverul s-a inchis."



        

state = State()

def process_command(command):
    parts = command.split()
    

    cmd = parts[0]
    if cmd == "list":
        return state.list()
    elif cmd == "count":
        return state.count()
    elif cmd == "clear":
        return state.clear()
    elif cmd == "quit":
        return state.quit()
    
    


    if len(parts) < 2:
        return "Invalid command format"
    
    key = parts[1]

    if cmd == "add" and len(parts) > 2:
        return state.add(key, ' '.join(parts[2:]))
    elif cmd == "get" and len(parts) == 2:
        return state.get(key)
    elif cmd == "remove" and len(parts) == 2:
        return state.remove(key)
    elif cmd == "update" and len(parts) > 2:
        return state.update(key, ' '.join(parts[2:]))
    elif cmd == "pop" and len(parts) == 2:
        return state.pop(key)

    
    return "Invalid command"

def handle_client(client_socket):
    with client_socket:
        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)
                if not data:
                    break

                command = data.decode('utf-8').strip()
                response = process_command(command)
                
                response_data = f"{len(response)} {response}".encode('utf-8')
                client_socket.sendall(response_data)

                if command == "quit":
                    break

            except Exception as e:
                client_socket.sendall(f"Error: {str(e)}".encode('utf-8'))
                break

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}")

        while True:
            client_socket, addr = server_socket.accept()
            print(f"[SERVER] Connection from {addr}")
            threading.Thread(target=handle_client, args=(client_socket,)).start()

if __name__ == "__main__":
    start_server()
