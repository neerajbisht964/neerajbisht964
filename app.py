"""Local browser UI. Serve only the form and the public Python reference."""
from http.server import BaseHTTPRequestHandler,HTTPServer
from urllib.parse import parse_qs
from html import escape
from assistant import Assistant,ROOT
from time import perf_counter
assistant=Assistant()
def view(q=''):
    answer=''
    if q:
        t=perf_counter()
        r=assistant.answer(q)
        ms=(perf_counter()-t)*1000
        if r:
            answer=f'<article><small>EVIDENCE &nbsp; / &nbsp; {ms:.1f} ms</small><h2>{escape(r["title"])}</h2><p>{escape(r["excerpt"])}</p><a href="/reference.html#p{r["page"]}" target="_blank">Open page {r["page"]} &#8599;</a></article>'
        else:
            answer='<article><h2>No verified answer</h2><p>Try a keyword from the Python reference. For college policies, ask your department.</p></article>'
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Pagewise</title>
    <style>body{font:18px/1.55 system-ui;color:#112f42;background:#eff5f5;margin:0}main{max-width:780px;margin:7vh auto;padding:24px}header{display:flex;justify-content:space-between;align-items:center}small,a{color:#006956;font-weight:bold;letter-spacing:.04em}h1{font-size:clamp(32px,6vw,52px);letter-spacing:-.045em;line-height:1.1;margin:40px 0 10px}p{overflow-wrap:anywhere}form,article{background:white;padding:22px;border-radius:15px;border:1px solid #d1e0df;margin:24px 0}form{display:flex;gap:10px;flex-wrap:wrap}input,button{font:inherit;padding:12px;border-radius:9px}input{flex:1;min-width:0;border:1px solid #94b2b8}button{background:#076954;color:white;border:none;cursor:pointer}footer{font-size:14px;color:#456169}</style>
    <main><header><strong>Pagewise</strong><small>LOCAL &nbsp; / &nbsp; PYTHON 3.12</small></header>
    <h1>Ask the Python reference.</h1><p>Find the passage, then check its page.</p>
    <form method="post" action="/"><input aria-label="Question" name="q" required maxlength="350" placeholder="What do lambda expressions create?" value="'''+escape(q,quote=True)+'''"><button>Ask</button></form>'''+answer+'''
    <footer>314 pages &nbsp; · &nbsp; No cloud requests &nbsp; · &nbsp; No question log &nbsp; · &nbsp; <a href="/reference.html">Browse the reference</a><p>Answers are extracts. Read the surrounding context before relying on one.</p></footer></main></html>'''
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send_page(self,body):
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path=='/reference.html': self.send_page((ROOT/'reference.html').read_bytes())
        elif self.path=='/':self.send_page(view().encode())
        else:self.send_error(404)
    def do_POST(self):
        if self.path!='/': return self.send_error(404)
        n=int(self.headers.get('Content-Length','0'))
        if not 0<n<=5000:return self.send_error(400)
        query=parse_qs(self.rfile.read(n).decode('utf-8','replace')).get('q',[''])[0][:350]
        self.send_page(view(query).encode())
if __name__=='__main__':
    print('Open http://127.0.0.1:8765 on this machine. Ctrl-C stops the app.')
    HTTPServer(('127.0.0.1',8765),Handler).serve_forever()
