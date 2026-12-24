import functools, http.server as h, threading
class C(h.SimpleHTTPRequestHandler):
    def end_headers(s): s.send_header("Access-Control-Allow-Origin","*"); super().end_headers()
    def log_message(*a): pass
C.extensions_map={**C.extensions_map,".js":"text/javascript",".mjs":"text/javascript"}
def run(d,p): h.ThreadingHTTPServer(("127.0.0.1",p),functools.partial(C,directory=d)).serve_forever()
threading.Thread(target=run,args=("dist/venues",8122),daemon=True).start()
print("Open http://127.0.0.1:8121"); run("dist/referee",8121)
