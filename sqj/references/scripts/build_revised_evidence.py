"""Assemble source evidence for the corrected bibliography, with literal checks."""
import json
import re
import unicodedata
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def normalize(text):
    text=unicodedata.normalize('NFKC',text).replace('\u00ad','')
    text=re.sub(r'-\s*\n\s*','',text)
    return re.sub(r'\s+',' ',text).strip().lower()


def main():
    notes={
      'liu2023evalplus':'Origem de EvalPlus/HumanEval+; as citações sobre MBPP+ e 563 tarefas são agora acompanhadas de Liu 2024. O software oficial de 2023 já recomendava este artigo para citar o projeto.',
      'tian2025codehalu':'Estudo de alucinações de código com verificação por execução; o tipo BibTeX foi alinhado à exportação Crossref, sem mudar a obra.',
      'dou2026wrongcode':'Estudo de código incorreto e taxonomia de bugs; usado como exemplo de resultados derivados de execução, sem alegar prevalência universal.',
      'lee2025hallucination':'Survey pertinente à taxonomia e avaliação de alucinações; integra uma citação coletiva, sem atribuição de um novo experimento primário a este survey.',
      'liu2024evalperf':'Documenta explicitamente HumanEval+ (164) e MBPP+ (399), o total de 563 e avaliação de eficiência por execução; cobre o componente MBPP+ nas citações coletivas.',
      'kowalczuk2027codetrans':'Tradução e reparo avaliados por critérios/testes de execução. Ano 2027 é o ano real do volume, com publicação online em novembro de 2026.',
      'tong2024codejudge':'Julgamento de código com análise e sumarização estruturadas. Nas citações agrupadas, Jin cobre sobre-rejeição e Zhan os efeitos da evidência.',
      'jin2026reviewers':'Sobrecorreção e rejeição de código correto em julgamento de conformidade; componente correspondente das citações agrupadas.',
      'zhan2026judge':'Efeitos da evidência fornecida ao juiz na correção de patches; não se extrapola sua população de patches Java para uma medição neste corpus Python.',
      'andriushchenko2026efficient':'Detector especializado e localização de alucinações; não é apresentado como o mesmo classificador externo de quatro rótulos deste estudo.',
      'hsieh2023distilling':'Supervisão por racionales melhora modelos menores em outras tarefas; a redação não atribui benefício causal de rationales ao treinamento local sem ablação.',
      'dolcetti2026feedback':'Pipeline de geração, avaliação, análise estática e reparo iterativo; a fonte combina testes e análise estática, sem isolar o efeito de Pyright.',
      'chen2024selfdebug':'Self-debugging com execução/explicação e testes disponíveis; publicação ICLR 2024 confirmada e grafia Schärli preservada.',
      'patcas2026codequality':'Avaliação de questões de qualidade com protocolo de testes executáveis na versão editorial; sustenta o exemplo de estudo de qualidade baseado em execução.',
      'huang2024effibench':'Medições de tempo e memória por execução de código; mantida a referência publicada NeurIPS 2024, em vez de trocá-la pelo preprint por contagens de citações.',
      'giagnorio2026quantization':'Estudo de quantização pós-treinamento para geração de código; usado apenas como precedente dessa configuração, sem validar sua execução local.'
    }
    old=(ROOT/'audit_papers.md').read_text()
    records={}
    for match in re.finditer(r'^### `([^`]+)`\n([\s\S]*?)(?=^### `|\Z)',old,re.M):
        key,body=match.groups()
        document=re.search(r'Documento local: \[[^\]]+\]\(([^)]+)\)',body)
        quote=re.search(r'^> (.+)$',body,re.M)
        if document and quote:
            records[key]={'document':document[1],'quote':quote[1],'role':notes[key]}
    # The new supporting use of EvalPerf is anchored in its printed benchmark counts.
    records['liu2024evalperf'].update(document='sources/liu2024evalperf/alternative.txt',quote='We put HumanEval+ (164 tasks) and MBPP+ (399 tasks) together as the initial tasks to DPE,')
    extra={
      'hu2022lora':('sources/hu2022lora/paper.txt','greatly reducing the number of trainable parameters for downstream tasks.','Adaptação com menos parâmetros treináveis; publicação ICLR 2022 confirmada pela página dos autores. A extração une pa-/rameters no fim da linha.'),
      'dettmers2023qlora':('sources/dettmers2023qlora/published-paper.txt','4-bit NormalFloat (NF4)','NF4 de 4 bits e adaptadores LoRA; DOI editorial NeurIPS acrescentado a partir do registro canônico.'),
      'akiba2019optuna':('sources/akiba2019optuna/paper.txt','methods including TPE','Capacidade de busca com TPE e reprodução condicionada a sementes/objetivo determinístico; não é garantia automática do experimento.'),
      'chen2021humaneval':('sources/chen2021humaneval/paper.raw.txt','we create a dataset of 164 original programming problems with unit tests.','Origem do HumanEval; as extensões + são sustentadas pelas referências EvalPlus/EvalPerf na mesma chamada.'),
      'austin2021mbpp':('sources/austin2021mbpp/paper.txt','contains 974 short Python programs constructed by crowd-sourcing','Origem do MBPP; não se atribui a este artigo o recorte de 399 MBPP+. As referências EvalPlus/EvalPerf cobrem a extensão.'),
      'pythoncompile':('sources/pythoncompile/landing.html.txt','into a code or AST object.','Documentação da compilação; corrigida a frase sobre imports para compilabilidade. O documento é Web e não exige DOI.'),
      'microsoftpyright':('sources/microsoftpyright/README.md','static type checker for Python','Identidade de analisador estático; não implica cobertura completa de erros de execução ou prova de correção funcional.'),
      'rastogi2025devstral':('sources/rastogi2025devstral/paper.txt','Devstral-Small is a small 24B model','Relatório da família Devstral-Small; o lançamento Small 2 é documentado pela outra referência da mesma chamada.'),
      'mistralai2025devstral2':('sources/mistralai2025devstral2/release.html.txt','Devstral Small 2: 24B parameter model','Fonte específica de Devstral Small 2 24B, distinto de Devstral 2 123B.'),
      'zai2026glm47flash':('sources/zai2025glm47flash/card.md','GLM-4.7-Flash is a 30B-A3B MoE model.','Ano corrigido para 2026, confirmado também pelo resumo oficial de treinamento GLM. 30B é a designação nominal da família.'),
      'gemmateam2025gemma3':('sources/gemmateam2025gemma3/paper.txt','4B-IT competitive with Gemma2-27B-IT','Família Gemma 3 e variante 4B IT; preservada a designação nominal. A palavra Gemma3- está separada desse fragmento por um cabeçalho na extração; o PDF conserva a leitura.'),
      'gemmateam2026gemma4':('sources/gemmateam2026gemma4/paper.txt','out of 5B and 8B total parameters respectively.','Família Gemma 4 31B e designações E2B/E4B; a legenda explicita que as últimas são nomes de checkpoints.'),
      'openai2025gptoss':('sources/openai2025gptoss/paper.txt','20.91B','Nome nominal GPT-OSS 20B preservado; a legenda informa que os tamanhos são nominais/aproximados, sem tratar 20 versus 20,91 como erro de identidade.'),
      'meta2026museglimmer':('sources/meta2026museglimmer/card.md','29.6B','Muse Glimmer 30B é nome nominal compatível com cerca de 29,6B. O item bibliográfico descreve o cartão, não outro relatório.'),
      'ornithteam2026ornith15':('sources/ornithteam2026ornith15/release.html.txt','35B MoE','Relatório oficial com a escala nominal 35B; o papel de teacher é uma configuração local, não propriedade inferida do relatório.'),
      'hui2024qwen25coder':('sources/hui2024qwen25coder/paper.txt','Qwen2.5-Coder-(0.5B/1.5B/3B/7B/14B/32B).','Relatório confirma as duas escalas usadas, 7B e 32B. Lista completa de autores obtida do arXiv.'),
      'qwenteam2026qwen38':('revision_sources/qwen38_pinned_card.md','Number of Parameters: 27B','Cartão específico Qwen3.8-27B substitui a referência genérica ao Qwen3 original; não foi acrescentada uma 37ª entrada.'),
      'qwenteam2025qwen3coder30b':('revision_sources/qwen30_pinned_card.md','Number of Parameters: 30.5B in total and 3.3B activated','Cartão específico Qwen3-Coder-30B-A3B-Instruct substitui o lançamento centrado em 480B. 30B é a escala nominal usada no estudo.'),
      'deepseekai2026deepseekv41flash':('sources/deepseekai2026deepseekv41flash/card.md','552B backbone parameters','A legenda qualifica corretamente a contagem de backbone. Não se inventou uma soma com a memória condicional Engram.'),
      'xiaomimimo2026mimov26flash':('sources/xiaomimimo2026mimov26flash/card.md','309B total / 15B activated parameters','Título do documento corrigido para Flash-RL. O texto distingue o cartão público do alias de inferência mimo-v2.6-flash, confirmado pelos registros e API do provedor.')
    }
    for key,(document,quote,role) in extra.items():records[key]={'document':document,'quote':quote,'role':role}
    inventory=json.loads((ROOT/'inventory.json').read_text())
    expected={e['key'] for e in inventory['entries']}
    assert set(records)==expected,{'missing':sorted(expected-set(records)),'extra':sorted(set(records)-expected)}
    failures=[]
    for key,record in records.items():
        file=ROOT/record['document'];text=file.read_text()
        record['quote_found']=normalize(record['quote']) in normalize(text)
        # Locate the whole quote, allowing whitespace and PDF end-of-line hyphens.
        searchable=unicodedata.normalize('NFKC',text).replace('\u00ad','')
        quote=unicodedata.normalize('NFKC',record['quote'])
        pattern=''.join(r'\s+' if c.isspace() else re.escape(c)+r'(?:-\s*\n\s*)?' for c in quote)
        match=re.search(pattern,searchable,re.I)
        record['line']=searchable.count('\n',0,match.start())+1 if match else None
        record['line_end']=searchable.count('\n',0,match.end())+1 if match else None
        if not match:record['quote_found']=False
        if not record['quote_found']:failures.append(key)
    (ROOT/'revised_evidence.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'references':len(records),'literal_evidence_failures':failures},ensure_ascii=False))
    if failures:raise SystemExit(1)


if __name__=='__main__':main()
