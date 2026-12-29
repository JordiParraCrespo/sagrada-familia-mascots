"""changes that came after the scene was built: done once, right before the next photograph (plate2 calls this each time it is read again); what they say goes to late.log"""
import traceback,importlib,io,contextlib,time,os
def run():
    for n in('dangle','dust','leadglass','flank')+(('court',) if os.path.exists('./court.on') else ()):
        f=io.StringIO()
        with contextlib.redirect_stdout(f):
            try:m=importlib.import_module(n);importlib.reload(m);m.put()
            except Exception:f.write('Error: late change %s failed\n'%n+traceback.format_exc())
        open('./late.log','a').write(time.strftime('%H:%M:%S ')+f.getvalue())
        if 'Error' in f.getvalue():print('Error: late change',n,'failed, see late.log')
