"""Day-one standard-library server, intended only for local learning."""
import argparse
import importlib.util
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from app.assistant import answer_question, load_document


def make_server(port, document, variant="starter", host="0.0.0.0"):
    lab = Path(__file__).resolve().parents[1]
    path = lab / variant / "exercise.py"
    if variant not in {"starter", "solution"} or not path.is_file():
        raise ValueError("Select an existing starter or solution")
    spec = importlib.util.spec_from_file_location("d01_selected", path)
    exercise = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exercise)

    class Handler(BaseHTTPRequestHandler):
        def respond(self, status, payload):
            body = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self.respond(200, {"status":"healthy"}) if self.path == "/health" else self.respond(404,{"error":"Not found"})

        def do_POST(self):
            if self.path != "/ask":
                return self.respond(404,{"error":"Not found"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 4096:
                    raise ValueError("Invalid request size")
                question = exercise.parse_question(self.rfile.read(length))
            except ValueError as error:
                return self.respond(400,{"error":str(error)})
            try:
                facts = load_document(document)
            except OSError:
                return self.respond(500,{"error":"Document unavailable"})
            self.respond(200,{"question":question,"answer":answer_question(question,facts)})

    return HTTPServer((host, port), Handler)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant",choices=["starter","solution"],default="starter")
    parser.add_argument("--port",type=int,default=8000)
    parser.add_argument("--host",default="0.0.0.0")
    parser.add_argument("--document",default="fixtures/knowledge.txt")
    args = parser.parse_args()
    server = make_server(args.port,args.document,args.variant,args.host)
    print(f"Listening on {server.server_port}",flush=True)
    server.serve_forever()
