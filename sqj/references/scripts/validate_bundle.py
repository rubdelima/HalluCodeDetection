"""Check delivered evidence coverage, local links, hashes, PDFs and metadata flags."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[1]


def main():
    errors=[]; links=0; pdf_count=0; retractions=[]
    for markdown in ROOT.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',markdown.read_text()):
            if target.startswith(('https://','http://','#','mailto:')): continue
            path=target.split('#')[0]
            if not path: continue
            resolved=markdown.parent/unquote(path)
            links+=1
            if not resolved.exists(): errors.append(f'Missing link {markdown.name}: {target}')
    for pdf in (ROOT/'sources').glob('*/*.pdf'):
        if not pdf.read_bytes().startswith(b'%PDF'):
            errors.append(f'Non-PDF with .pdf extension: {pdf.relative_to(ROOT)}'); continue
        result=subprocess.run(['pdfinfo',str(pdf)],capture_output=True,text=True)
        if result.returncode: errors.append(f'Unreadable PDF: {pdf.relative_to(ROOT)}')
        pdf_count+=1
    for metadata in (ROOT/'sources').glob('*/crossref.json'):
        try:
            message=json.loads(metadata.read_text()).get('message',{})
            indicators={key:message[key] for key in ('update-to','updated-by','relation') if message.get(key)}
            retractions.append({'key':metadata.parent.name,'record':str(metadata.relative_to(ROOT)), 'doi':message.get('DOI'),'title':message.get('title'), 'update_indicators':indicators})
        except (ValueError,AttributeError) as error: errors.append(f'Invalid Crossref metadata: {metadata}: {error}')
    # The Optuna metadata capture uses a distinct filename.
    optuna=ROOT/'sources/akiba2019optuna/metadata.json'
    if optuna.exists():
        message=json.loads(optuna.read_text()).get('message',{})
        retractions.append({'key':'akiba2019optuna','record':str(optuna.relative_to(ROOT)),'doi':message.get('DOI'),'title':message.get('title'),'update_indicators':{key:message[key] for key in ('update-to','updated-by','relation') if message.get(key)}})
    (ROOT/'retraction_metadata_check.json').write_text(json.dumps({'scope':'Only Crossref records successfully archived; no comprehensive Retraction Watch query. Review relation/update indicators manually; absence is not proof of no retraction.','records':retractions},ensure_ascii=False,indent=2)+'\n')
    original_files=[]
    for metadata in (ROOT/'sources').glob('*/*.json'):
        try: data=json.loads(metadata.read_text())
        except ValueError: continue
        def check(value):
            if isinstance(value,dict):
                name=value.get('file'); expected=value.get('sha256')
                if name and expected:
                    path=metadata.parent/name
                    if path.is_file():
                        original_files.append(str(path.relative_to(ROOT)))
                        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
                            errors.append(f'Capture hash differs: {path.relative_to(ROOT)}')
                for nested in value.values(): check(nested)
            elif isinstance(value,list):
                for item in value: check(item)
        check(data)
    summary={'markdown_local_links_checked':links,'pdf_files_checked':pdf_count,'capture_hashes_checked':len(set(original_files)),'crossref_records_reviewed':len(retractions),'errors':errors}
    (ROOT/'bundle_validation.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False))
    if errors: raise SystemExit(1)


if __name__=='__main__':main()
