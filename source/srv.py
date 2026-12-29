# persistent Blender: POST python source, get stdout back
import bpy,sys,io,traceback,contextlib,time,os
from http.server import HTTPServer,BaseHTTPRequestHandler
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));G={'__name__':'srv','bpy':bpy}
class H(BaseHTTPRequestHandler):
    def do_POST(s):
        c=s.rfile.read(int(s.headers['Content-Length'])).decode();b=io.StringIO();t=time.time()
        with contextlib.redirect_stdout(b):
            try:exec(compile(c,'<req>','exec'),G)
            except BaseException:b.write(traceback.format_exc()[-3500:])
        o=(b.getvalue()+f'[{time.time()-t:.1f}s]\n').encode();s.send_response(200);s.send_header('Content-Length',str(len(o)));s.end_headers();s.wfile.write(o)
    def log_message(s,*a):pass
HTTPServer(('127.0.0.1',int(sys.argv[1]) if len(sys.argv)>1 else 8777),H).serve_forever()
