"""Wrappers for deciders written by other people, pinned to an exact commit and fetched on demand into .cache/ext/.

Nothing external is vendored.  Licences: sligocki/busy-beaver is MIT (Shawn and Terry Ligocki).
Results from here are CLAIMS: they are never reported as Proved until our own certificate checker can verify them
(there is none for these yet; see GAPS.md).  Which external tools are usable for BB(2,6):

  sligocki/busy-beaver  Code/CPS.py (block size, window, fixed/LRU history), Code/CTL1..4.py   symbol-general: usable
  bbchallenge/bbchallenge-deciders  RepWL, FAR, NGramCPS reproductions, Rust/Go deciders       2-symbol (BB(5)) only:
        NOT usable.  RepWL ran on a 6-symbol string and printed 'halting configuration reached' for 500014, i.e. it
        does not understand the alphabet; FAR hard-codes range(2).  They are not wrapped on purpose.
"""
import os, re, subprocess, time, sys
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
