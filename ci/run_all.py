import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable

def run(label, cwd, *args):
    start = time.perf_counter()
    print(f'== {label} ==', flush=True)
    code = subprocess.run([PY, *args], cwd=cwd).returncode
    print(f'[{label}] exit={code} elapsed_s={time.perf_counter()-start:.3f}', flush=True)
    return code

def prepare():
    start = time.perf_counter()
    wheel = ROOT / '.wheels'
    wheel.mkdir(exist_ok=True)
    install = ['-m','pip','--disable-pip-version-check','install','--no-index',
               '--find-links',str(wheel),'-r','requirements-ci.txt']
    probe = subprocess.run([PY,*install,'--dry-run','--ignore-installed'],
                           cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print('[wheel-cache] ' + ('hit' if probe.returncode == 0 else 'miss'), flush=True)
    if probe.returncode:
        code = run('download',ROOT,'-m','pip','--disable-pip-version-check','download',
                   '--only-binary=:all:','--no-cache-dir','--dest',str(wheel),'-r','requirements-ci.txt')
        if code:
            return code
    code = run('install',ROOT,*install)
    print(f'[dependency-total] elapsed_s={time.perf_counter()-start:.3f}',flush=True)
    return code

def tests(lab, *targets):
    return run(lab,ROOT/lab,'-m','pytest','-q','-ra','-p','no:cacheprovider',*targets)

def served(lab, script, url):
    with tempfile.TemporaryFile() as logs:
        process = subprocess.Popen([PY,'-u',script],cwd=ROOT/lab,stdout=logs,stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic()+15
            while process.poll() is None and time.monotonic()<deadline:
                try:
                    with urlopen(url,timeout=.5) as response:
                        if response.status != 200:
                            continue
                    try:
                        process.wait(timeout=.25)
                    except subprocess.TimeoutExpired:
                        return tests(lab,'tests')
                    break
                except (URLError,TimeoutError):
                    time.sleep(.15)
            logs.seek(0)
            print(f'[{lab}] startup failed: {logs.read().decode("utf-8",errors="replace")}',flush=True)
            return 2
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()

def main():
    args=argparse.ArgumentParser()
    args.add_argument('--install',action='store_true')
    args.add_argument('--prepare-only',action='store_true')
    args.add_argument('--inventory',action='store_true')
    args.add_argument('--ui',action='store_true')
    opt=args.parse_args()
    if opt.install or opt.prepare_only:
        code=prepare()
        if code or opt.prepare_only:
            return code
    if opt.inventory:
        return int(any([run(lab,ROOT/lab,'-m','pytest','--collect-only','-q','-p','no:cacheprovider')
                        for lab in ('lab1','lab3','lab4','lab5','lab7','lab8')]))
    if opt.ui:
        return served('lab8','server.py','http://127.0.0.1:8010/')
    start=time.perf_counter()
    results=[tests('lab1','tests/test_price.py'),tests('lab3','tests'),tests('lab4','tests'),
             tests('lab7','tests/test_bank.py::test_deposit_rounding','tests/test_bank.py::test_seq_unique'),
             served('lab5','app/api.py','http://127.0.0.1:5050/api/products')]
    code=int(any(results))
    print(f'[required-tests] exit={code} elapsed_s={time.perf_counter()-start:.3f}',flush=True)
    return code

if __name__=='__main__':
    sys.exit(main())

