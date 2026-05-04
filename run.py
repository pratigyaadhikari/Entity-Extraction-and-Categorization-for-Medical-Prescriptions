import socket
from app import create_app

def find_free_port():
    s = socket.socket()
    s.bind(('', 0))
    return s.getsockname()[1]

app = create_app()
port = find_free_port()

app.run(debug=True, port=port)
