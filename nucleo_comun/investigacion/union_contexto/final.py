import signal; signal.alarm(0)
import os, runpy, contextlib, traceback
AQ = os.path.dirname(os.path.abspath(__file__))
for a in ('analiza',):
    with open(f'{AQ}/{a}.txt', 'w') as f, contextlib.redirect_stdout(f):
        try: runpy.run_path(f'{AQ}/{a}.py', run_name='__main__')
        except Exception: print(traceback.format_exc())
