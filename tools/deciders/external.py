"""Wrappers for deciders written by other people, pinned to an exact commit and fetched on demand into .cache/ext/.

Nothing external is vendored.  Licences: sligocki/busy-beaver is MIT (Shawn and Terry Ligocki).
Results from here are CLAIMS: they are never reported as Proved until our own certificate checker can verify them
(there is none for these yet; see GAPS.md).  Which external tools are usable for BB(2,6):

  sligocki/busy-beaver  Code/CPS.py (block size, window, fixed/LRU history), Code/CTL1..4.py   symbol-general: usable
  bbchallenge/bbchallenge-deciders  RepWL, FAR, NGramCPS reproductions, Rust/Go deciders       2-symbol (BB(5)) only:
        NOT usable.  RepWL ran on a 6-symbol string and printed 'halting configuration reached' for a 6-symbol machine, i.e. it
        does not understand the alphabet; FAR hard-codes range(2).  They are not wrapped on purpose.
"""
import os, re, subprocess, time, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm

LIGOCKI = {'url': 'https://github.com/sligocki/busy-beaver', 'commit': '96063354a23eabca79a623dfbd18ed5fb306ec0a', 'license': 'MIT'}
EXT = os.path.join(tm.ROOT, '.cache', 'ext')
VERSION = 'external-1'


def ensure_ligocki():
    d = os.path.join(EXT, 'busy-beaver')
    code = os.path.join(d, 'Code')
    if os.path.exists(os.path.join(code, 'CPS.py')):
        head = subprocess.run(['git', '-C', d, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
        if head == LIGOCKI['commit']:
            return code
    os.makedirs(d, exist_ok=True)
    for cmd in (['git', 'init', '-q'], ['git', 'remote', 'add', 'origin', LIGOCKI['url']], ['git', 'fetch', '-q', '--depth', '1', 'origin', LIGOCKI['commit']],
                ['git', 'checkout', '-q', 'FETCH_HEAD']):
        r = subprocess.run(cmd, cwd=d, capture_output=True, text=True)
        if r.returncode and cmd[1] != 'remote':
            raise RuntimeError('fetching Ligocki code failed: %s\n%s' % (' '.join(cmd), r.stderr))
    # the code needs gmpy2 / psutil / protobuf; report a clear error rather than a traceback inside a subprocess
    return code


def run_cps(string, max_block=6, block=None, window=None, lru=False, fixed_history=None, max_iters=500, max_configs=10000, secs=60):
    """Ligocki's CPS decider.  Returns dict(result: CLAIMED_NONHALT | INCONCLUSIVE | ERROR | TIMEOUT, secs, argv)."""
    code = ensure_ligocki()
    argv = ['python3', 'CPS.py', string, '--max-iters', str(max_iters), '--max-configs', str(max_configs)]
    if block:
        argv += ['--block-size', str(block)]
        if window: argv += ['--window-size', str(window)]
    else:
        argv += ['--max-block-size', str(max_block)]
    if lru: argv += ['--lru-history']
    if fixed_history: argv += ['--fixed-history', str(fixed_history)]
    t0 = time.time()
    try:
        r = subprocess.run(argv, cwd=code, capture_output=True, text=True, timeout=secs)
    except subprocess.TimeoutExpired:
        return {'result': 'TIMEOUT', 'secs': round(time.time() - t0, 2), 'argv': argv[1:]}
    out = r.stdout
    if 'Proven Infinite' in out:
        res = 'CLAIMED_NONHALT'
    elif 'Inconclusive' in out:
        res = 'INCONCLUSIVE'
    else:
        res = 'ERROR'
    d = {'result': res, 'secs': round(time.time() - t0, 2), 'argv': argv[1:]}
    if res == 'ERROR':
        d['stderr'] = (r.stderr or out)[-300:]
    return d


def run_ctl(string, kind, cutoff, block_size, offset, secs=60):
    """Ligocki's CTL1..CTL4 (closed tape language).  kind in 1..4.  Output 'Success' on proof, 'Failure' otherwise."""
    code = ensure_ligocki()
    argv = ['python3', 'CTL%d.py' % kind, string, str(cutoff), str(block_size), str(offset)]
    t0 = time.time()
    try:
        r = subprocess.run(argv, cwd=code, capture_output=True, text=True, timeout=secs)
    except subprocess.TimeoutExpired:
        return {'result': 'TIMEOUT', 'secs': round(time.time() - t0, 2), 'argv': argv[1:]}
    out = r.stdout
    res = 'CLAIMED_NONHALT' if re.search(r'Success|Proven', out) and 'Failure' not in out else ('INCONCLUSIVE' if 'Failure' in out else 'ERROR')
    return {'result': res, 'secs': round(time.time() - t0, 2), 'argv': argv[1:]}


# ---- Ligocki's accelerated simulator / rule prover (Macro_Simulator, Enumerate options) -----------------------------
# Needs Python >= 3.14 and gmpy2/protobuf/psutil, so it runs in its own venv (made with `uv`) under .cache/ext/.  Claim only: the
# upstream prover emits no certificate.  A halt report is returned as HALT_REPORTED (a lead to verify with a plain simulator, not a result).
LIGOCKI_MACRO = {'commit': '62f9c36e70d15b266a33a05b29e9c6de3e934916'}
MACRO_CONFIGS = ('default', 'rec', 'rec_nolim', 'rec_exp', 'rec_b8', 'rec_exp_b8', 'rec_big', 'rec_nosteps')   # defined in run_upstream.py


def ensure_macro():
    """Returns (python, code_dir): pinned checkout + py3.14 venv.  Raises RuntimeError with a clear reason when not possible."""
    d = os.path.join(EXT, 'busy-beaver-macro'); code = os.path.join(d, 'Code'); venv = os.path.join(EXT, 'venv314'); py = os.path.join(venv, 'bin', 'python')
    head = subprocess.run(['git', '-C', d, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip() if os.path.isdir(d) else ''
    if head != LIGOCKI_MACRO['commit']:
        os.makedirs(d, exist_ok=True)
        for cmd in (['git', 'init', '-q'], ['git', 'remote', 'add', 'origin', LIGOCKI['url']], ['git', 'fetch', '-q', '--depth', '1', 'origin', LIGOCKI_MACRO['commit']], ['git', 'checkout', '-q', 'FETCH_HEAD']):
            r = subprocess.run(cmd, cwd=d, capture_output=True, text=True)
            if r.returncode and cmd[1] != 'remote':
                raise RuntimeError('fetching Ligocki macro code failed: %s' % r.stderr[-200:])
    if not os.path.exists(py):
        import shutil
        if not shutil.which('uv'):
            raise RuntimeError('uv not installed (needed for the Python 3.14 environment)')
        for cmd in (['uv', 'venv', '--python', '3.14', venv], ['uv', 'pip', 'install', '--python', py, '-r', os.path.join(d, 'requirements.txt')]):
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError('python 3.14 environment failed: %s' % r.stderr[-200:])
    return py, code


def run_macro(string, config='rec', secs=15):
    """Ligocki's Macro_Simulator pipeline with the Enumerate option defaults plus CONFIG (tools/run_upstream.py).
    result: CLAIMED_NONHALT | HALT_REPORTED | INCONCLUSIVE | TIMEOUT | ERROR"""
    py, code = ensure_macro()
    argv = [py, '-I', os.path.join(tm.ROOT, 'tools', 'run_upstream.py'), code, string, config, str(secs)]
    t0 = time.time()
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=secs * 3 + 30)
        d = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception as e:
        return {'result': 'ERROR', 'secs': round(time.time() - t0, 2), 'reason': type(e).__name__}
    if d.get('error'): res = 'ERROR'
    elif d.get('decided') and d.get('halting'): res = 'HALT_REPORTED'
    elif d.get('decided'): res = 'CLAIMED_NONHALT'
    else: res = 'INCONCLUSIVE'
    out = {'result': res, 'secs': round(time.time() - t0, 2), 'config': config}
    for k in ('inf_reason', 'block', 'loops', 'rules', 'rules_by_level', 'log10_steps', 'unknown', 'error'):
        if d.get(k) not in (None, [], ''): out[k] = d[k]
    return out
