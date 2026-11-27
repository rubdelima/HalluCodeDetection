"""Download primary research evidence without modifying manuscript/data."""
import concurrent.futures
import hashlib
import html
import json
import re
import subprocess
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "sources"
SOURCES = {
 "liu2023evalplus": ("10.52202/075280-0943", "https://proceedings.neurips.cc/paper_files/paper/2023/file/43e9d647ccd3e4b7b5baab53f0368686-Paper-Conference.pdf", "https://arxiv.org/abs/2305.01210"),
 "tian2025codehalu": ("10.1609/aaai.v39i24.34717", "https://ojs.aaai.org/index.php/AAAI/article/download/34717/36872", "https://arxiv.org/abs/2405.00253"),
 "dou2026wrongcode": ("10.1007/s11432-025-4632-8", "https://arxiv.org/pdf/2407.06153", "https://link.springer.com/article/10.1007/s11432-025-4632-8"),
 "lee2025hallucination": ("10.48550/arXiv.2504.20799", "https://arxiv.org/pdf/2504.20799", "https://arxiv.org/abs/2504.20799"),
 "liu2024evalperf": (None, "https://openreview.net/pdf?id=IBCBMeAhmC", "https://openreview.net/forum?id=IBCBMeAhmC"),
 "kowalczuk2027codetrans": ("10.1007/s10664-026-10968-3", "https://link.springer.com/content/pdf/10.1007/s10664-026-10968-3.pdf", "https://link.springer.com/article/10.1007/s10664-026-10968-3"),
 "tong2024codejudge": ("10.18653/v1/2024.emnlp-main.1118", "https://aclanthology.org/2024.emnlp-main.1118.pdf", "https://aclanthology.org/2024.emnlp-main.1118/"),
 "jin2026reviewers": ("10.1007/s10515-026-00638-5", "https://link.springer.com/content/pdf/10.1007/s10515-026-00638-5.pdf", "https://link.springer.com/article/10.1007/s10515-026-00638-5"),
 "zhan2026judge": ("10.4230/LIPIcs.ESEM.2026.21", "https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.21/LIPIcs.ESEM.2026.21.pdf", "https://doi.org/10.4230/LIPIcs.ESEM.2026.21"),
 "andriushchenko2026efficient": ("10.18653/v1/2026.findings-acl.2143", "https://aclanthology.org/2026.findings-acl.2143.pdf", "https://aclanthology.org/2026.findings-acl.2143/"),
 "hsieh2023distilling": ("10.18653/v1/2023.findings-acl.507", "https://aclanthology.org/2023.findings-acl.507.pdf", "https://aclanthology.org/2023.findings-acl.507/"),
 "dolcetti2026feedback": ("10.1007/s44163-026-01009-5", "https://link.springer.com/content/pdf/10.1007/s44163-026-01009-5.pdf", "https://link.springer.com/article/10.1007/s44163-026-01009-5"),
 "chen2024selfdebug": (None, "https://proceedings.iclr.cc/paper_files/paper/2024/file/2460396f2d0d421885997dd1612ac56b-Paper-Conference.pdf", "https://proceedings.iclr.cc/paper_files/paper/2024/hash/2460396f2d0d421885997dd1612ac56b-Abstract-Conference.html"),
 "patcas2026codequality": ("10.1007/s10664-026-10858-8", "https://link.springer.com/content/pdf/10.1007/s10664-026-10858-8.pdf", "https://link.springer.com/article/10.1007/s10664-026-10858-8"),
 "huang2024effibench": ("10.52202/079017-0367", "https://proceedings.neurips.cc/paper_files/paper/2024/file/15807b6e09d691fe5e96cdecde6d7b80-Paper-Datasets_and_Benchmarks_Track.pdf", "https://proceedings.neurips.cc/paper_files/paper/2024/hash/15807b6e09d691fe5e96cdecde6d7b80-Abstract-Datasets_and_Benchmarks_Track.html"),
 "giagnorio2026quantization": ("10.1145/3794763.3794810", "https://arxiv.org/pdf/2503.07103", "https://arxiv.org/abs/2503.07103"),
}

def download(url, target):
    record = {"requested_url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 (scholarly citation evidence audit)"}), timeout=45) as response:
            data = response.read()
            record.update(final_url=response.url, status=response.status, content_type=response.headers.get("Content-Type"))
        if target.suffix == ".pdf" and not data.startswith(b"%PDF"):
            target = target.with_suffix(".response.html")
            record["error"] = "Response is not a PDF; retained for diagnosis only"
        target.write_bytes(data)
        record.update(file=target.name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        if target.suffix == ".pdf":
            text_path = target.with_suffix(".txt")
            subprocess.run(["pdftotext", "-layout", str(target), str(text_path)], check=True, capture_output=True)
            numbered = text_path.with_name(text_path.stem + ".numbered.txt")
            numbered.write_text("\n".join(f"{i:06d}\t{line}" for i,line in enumerate(text_path.read_text().splitlines(),1))+"\n")
        elif target.suffix == ".html":
            body = data.decode("utf-8", errors="replace")
            body = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", body, flags=re.S|re.I)
            body = re.sub(r"</(?:p|div|h[1-6]|li|section|tr)>|<br\s*/?>", "\n", body, flags=re.I)
            body = html.unescape(re.sub(r"<[^>]+>", " ", body))
            lines = [re.sub(r"\s+", " ", x).strip() for x in body.splitlines() if x.strip()]
            target.with_suffix(".txt").write_text("\n".join(lines)+"\n")
            target.with_name(target.stem+".numbered.txt").write_text("\n".join(f"{i:06d}\t{x}" for i,x in enumerate(lines,1))+"\n")
    except Exception as exc:
        record["error"] = str(exc)
    return record

def harvest(item):
    key,(doi,pdf,page) = item
    out = ROOT/key
    out.mkdir(parents=True,exist_ok=True)
    manifest = {"key":key,"doi":doi,"artifacts":[]}
    for url,path in [(pdf,out/"paper.pdf"),(page,out/"landing.html")]:
        manifest["artifacts"].append(download(url,path))
    (out/"provenance.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n")
    return key,[(x.get("status"),x.get("file"),x.get("error")) for x in manifest["artifacts"]]

if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(harvest,SOURCES.items()):
            print(result,flush=True)
    for key,(doi,_,_) in SOURCES.items():
        if doi:
            out=ROOT/key
            result=download("https://api.crossref.org/works/"+doi,out/"crossref.json")
            (out/"crossref-fetch.json").write_text(json.dumps(result,indent=2)+"\n")
            print(key,"Crossref",result.get("status"),result.get("error"),flush=True)
            time.sleep(1.1)
