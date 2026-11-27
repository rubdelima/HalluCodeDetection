"""Write the final package's checksums, excluding itself and Python caches."""
import hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
target=ROOT/'MANIFEST.sha256'
records=[]
for file in sorted(ROOT.rglob('*')):
    if not file.is_file() or file==target or '__pycache__' in file.parts:
        continue
    records.append(f'{hashlib.sha256(file.read_bytes()).hexdigest()}  {file.relative_to(ROOT)}')
target.write_text('\n'.join(records)+'\n')
print(f'{len(records)} files in checksum manifest')
