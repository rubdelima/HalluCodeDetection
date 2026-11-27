"""Extract only regular source files from retrieved archives, never execute them."""
import hashlib
import json
import tarfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]


def main():
    records=[]
    for archive in sorted((ROOT/'sources').glob('*/*.tar')):
        record={'archive':str(archive.relative_to(ROOT)), 'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(), 'extracted':[], 'skipped':[]}
        destination=archive.parent/'editable-source'
        try:
            with tarfile.open(archive, 'r:*') as package:
                members=package.getmembers()
                if sum(m.size for m in members)>100_000_000:
                    raise ValueError('Archive exceeds extraction size budget')
                for member in members:
                    name=PurePosixPath(member.name)
                    if member.isdir(): continue
                    if name.is_absolute() or '..' in name.parts or not member.isfile():
                        record['skipped'].append(member.name)
                        continue
                    target=destination/Path(*name.parts)
                    if not target.resolve().is_relative_to(destination.resolve()):
                        record['skipped'].append(member.name)
                        continue
                    target.parent.mkdir(parents=True,exist_ok=True)
                    content=package.extractfile(member).read()
                    target.write_bytes(content)
                    record['extracted'].append({'file':str(target.relative_to(ROOT)),'sha256':hashlib.sha256(content).hexdigest(),'bytes':len(content)})
            record['tex_files']=len(list(destination.rglob('*.tex')))
        except (tarfile.TarError, ValueError, OSError) as error:
            record['error']=str(error)
        records.append(record)
    (ROOT/'editable_sources_manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    print(f'{len(records)} archives; {sum(r.get("tex_files",0) for r in records)} TeX files; {sum("error" in r for r in records)} extraction failures')


if __name__=='__main__': main()
