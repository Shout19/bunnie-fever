"""Stand-in for greetd, so that the preview never sees a real password.
Every login attempt is answered with "wrong password"."""
import json, os, socket, struct, sys, threading

path = sys.argv[1]
if os.path.exists(path):
    os.unlink(path)
server = socket.socket(socket.AF_UNIX)
server.bind(path)
server.listen(5)


def serve(c):
    while True:
        head = c.recv(4)
        if len(head) < 4:
            return
        kind = json.loads(c.recv(struct.unpack("=I", head)[0]))["type"]
        if kind == "create_session":
            reply = {"type": "auth_message", "auth_message_type": "secret", "auth_message": "Password:"}
        elif kind == "post_auth_message_response":
            reply = {"type": "error", "error_type": "auth_error", "description": "Wrong password"}
        else:
            reply = {"type": "success"}
        data = json.dumps(reply).encode()
        c.sendall(struct.pack("=I", len(data)) + data)


while True:
    threading.Thread(target=serve, args=(server.accept()[0],), daemon=True).start()
