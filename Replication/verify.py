"""Verify distributed files or only the numeric results rebuilt by run.py."""
from pathlib import Path
import hashlib,sys
root=Path(__file__).resolve().parent
res='--results' in sys.argv
failed=[];n=0
for line in (root/'SHA256SUMS').read_text(encoding='utf8').splitlines():
    digest,path=line.split('  ',1)
    if res and not path.startswith(('outputs/','tables/')):continue
    n+=1
    f=root/path
    if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=digest:failed.append(path)
if failed or n==0:raise SystemExit('Check the following files for changes '+repr(failed))
print('Verified',n,'files.')
