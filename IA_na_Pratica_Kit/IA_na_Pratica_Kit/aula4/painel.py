"""Painel Raio-X da Aurora. Servidor local para demonstracao do professor."""
import argparse
import json
import threading
import time
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from motor_painel import HERE, PanelError, Provider, Run, load_config


def make_server(config, port=8766):
    provider = Provider(config)
    runs = {}
    lock = threading.Lock()
    page = (HERE / "painel.html").read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def send(self, code, data, content_type="application/json; charset=utf-8"):
            raw = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(raw)

        def local_request(self):
            port_number = self.server.server_address[1]
            hosts = {f"127.0.0.1:{port_number}", f"localhost:{port_number}"}
            if self.headers.get("Host", "").lower() not in hosts:
                self.send(403, {"erro": "Use o endereço local impresso no terminal."})
                return False
            origin = self.headers.get("Origin")
            if origin:
                parsed = urlsplit(origin)
                if parsed.scheme != "http" or parsed.netloc.lower() not in hosts:
                    self.send(403, {"erro": "Origem não autorizada."})
                    return False
            return True

        def do_GET(self):
            if not self.local_request():
                return
            if self.path in ("/", "/index.html") or self.path.startswith("/?"):
                self.send(200, page, "text/html; charset=utf-8")
            elif self.path == "/api/config":
                self.send(200, config.public())
            elif self.path == "/downloads/laboratorio.zip":
                pacote = HERE / "downloads" / "aurora-lab-aula4.zip"
                if pacote.is_file():
                    self.send(200, pacote.read_bytes(), "application/zip")
                else:
                    self.send(404, {"erro": "Pacote ainda não gerado. Execute empacotar_laboratorio.py."})
            elif self.path == "/favicon.ico":
                self.send(204, b"", "image/x-icon")
            else:
                self.send(404, {"erro": "Não encontrado."})

        def do_POST(self):
            if not self.local_request():
                return
            try:
                if self.headers.get_content_type() != "application/json":
                    raise PanelError("Envie um corpo application/json.")
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 32000:
                    raise PanelError("Tamanho de pedido inválido.")
                data = json.loads(self.rfile.read(length))
                if not isinstance(data, dict):
                    raise PanelError("Envie um objeto JSON.")
                if self.path == "/api/start":
                    run = Run(config, provider, data.get("pergunta"), data.get("cenario", "rag"), data.get("url"), data.get("k", 3), data.get("documento", "base"))
                    with lock:
                        expired = [key for key, value in runs.items() if time.monotonic() - value.created > 7200 and not value.lock.locked()]
                        for key in expired:
                            del runs[key]
                        if len(runs) >= 32:
                            idle = next((key for key, value in runs.items() if not value.lock.locked()), None)
                            if idle is None:
                                raise PanelError("Muitas execuções simultâneas. Aguarde uma delas terminar.")
                            del runs[idle]
                        ident = uuid.uuid4().hex
                        runs[ident] = run
                    self.send(200, {"id": ident, **run.snapshot()})
                elif self.path == "/api/step":
                    ident = data.get("id")
                    if not isinstance(ident, str):
                        raise PanelError("Identificador de execução inválido.")
                    with lock:
                        run = runs.get(ident)
                    if run is None:
                        self.send(404, {"erro": "Execução não encontrada. Comece uma nova pergunta."})
                        return
                    self.send(200, {"id": ident, **run.step()})
                else:
                    self.send(404, {"erro": "Não encontrado."})
            except (PanelError, ValueError, UnicodeDecodeError) as error:
                self.send(400, {"erro": str(error)})

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description="Painel Raio-X da Aurora: Web, MCP e RAG.")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--simular", action="store_true", help="Roteiro sem modelo ou internet (padrão).")
    modes.add_argument("--real", action="store_true", help="Use modelo e integrações reais.")
    parser.add_argument("--azure-cli", action="store_true", help="Obtenha e renove token Entra com az login, sem gravá-lo no .env.")
    parser.add_argument("--porta", type=int, default=8766)
    parser.add_argument("--sem-abrir", action="store_true", help="Não abra o navegador automaticamente.")
    args = parser.parse_args()
    if not 1 <= args.porta <= 65535:
        parser.error("--porta deve estar entre 1 e 65535")
    if args.azure_cli and not args.real:
        parser.error("Use --azure-cli junto com --real")
    config = load_config(simulated=not args.real, azure_cli=args.azure_cli)
    try:
        server = make_server(config, args.porta)
    except OSError as error:
        parser.exit(1, f"Nao foi possivel abrir a porta {args.porta}. Tente --porta 8767. ({error})\n")
    url = f"http://127.0.0.1:{args.porta}"
    print(f"Painel Raio-X da Aurora | modo {'SIMULADO' if config.simulated else 'REAL'} | {url}", flush=True)
    print("Somente acesso local. Ctrl+C para encerrar. Credenciais nao sao enviadas ao navegador.", flush=True)
    if not args.sem_abrir:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
