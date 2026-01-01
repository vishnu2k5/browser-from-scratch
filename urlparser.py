import socket
import ssl
import sys


class URL:
    def __init__(self, url):
        # Parse scheme
        self.scheme, url = url.split("://", 1)
        assert self.scheme in ("http", "https")

        # Default port
        if self.scheme == "http":
            self.port = 80
        else:
            self.port = 443

        # Ensure path exists
        if "/" not in url:
            url += "/"

        self.host, path = url.split("/", 1)
        self.path = "/" + path

        # Custom port handling
        if ":" in self.host:
            self.host, port = self.host.split(":", 1)
            self.port = int(port)

    def request(self):
        # Create socket
        s = socket.socket(
            family=socket.AF_INET,
            type=socket.SOCK_STREAM,
            proto=socket.IPPROTO_TCP,
        )

        # Connect
        s.connect((self.host, self.port))

        # TLS for HTTPS
        if self.scheme == "https":
            ctx = ssl.create_default_context()
            s = ctx.wrap_socket(s, server_hostname=self.host)

        # HTTP request
        request = f"GET {self.path} HTTP/1.0\r\n"
        request += f"Host: {self.host}\r\n"
        request += "\r\n"

        s.send(request.encode("utf8"))

        # Read response
        response = s.makefile("r", encoding="utf8", newline="\r\n")

        # Status line
        status_line = response.readline()
        version, status, explanation = status_line.split(" ", 2)

        # Headers
        headers = {}
        while True:
            line = response.readline()
            if line == "\r\n":
                break
            header, value = line.split(":", 1)
            headers[header.casefold()] = value.strip()

        # Unsupported features (for now)
        assert "transfer-encoding" not in headers
        assert "content-encoding" not in headers

        # Body
        body = response.read()
        s.close()

        return body


def show(body):
    in_tag = False
    for c in body:
        if c == "<":
            in_tag = True
        elif c == ">":
            in_tag = False
        elif not in_tag:
            print(c, end="")


def load(url):
    body = url.request()
    show(body)


if __name__ == "__main__":
    load(URL(sys.argv[1]))


print("URL parser module loaded.")