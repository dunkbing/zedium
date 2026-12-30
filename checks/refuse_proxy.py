"""http proxy that logs the host of every request and refuses it. prints its port."""
import http.server
import sys


class Refuse(http.server.BaseHTTPRequestHandler):
    def refuse(self):
        with open(sys.argv[1], "a") as log:
            log.write(self.path + "\n")
        self.send_error(403)

    do_CONNECT = do_GET = do_POST = do_HEAD = refuse

    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Refuse)
print(server.server_port, flush=True)
server.serve_forever()
