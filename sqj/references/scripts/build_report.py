"""Consolidate the human-reviewed audit without upgrading any verdict."""
import collections
import hashlib
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]
SQJ=OUT.parent


def load_pairs(name):
    value=json.loads((OUT/name).read_text())
    return value.get('pairs',[]) if isinstance(value,dict) else value


def subreport(text):
    return re.sub(r'^(#{1,4}) ',lambda m:'##'+m[1]+' ',text,flags=re.M)


def automated_section(online):
    if online:
        return ['O verificador bibliográfico foi executado **online**, após o fornecimento do contato solicitado. Resultado literal da rodada:', '',
                '```text', 'VERDICT-LINE: '+online['verdict_line'], '```', '',
                'O resultado original está em [bibliography_online.json](bibliography_online.json) e [bibliography_online.log](bibliography_online.log). A [triagem dos alertas](VALIDACAO_ONLINE.md) distingue divergências reais, limitações de índices e alertas não confirmados pelas fontes primárias. O veredicto automático não foi promovido a uma aprovação mais limpa que a registrada pelo programa.', '',
                'Apesar do contador literal `0 checks skipped`, o programa registra buscas auxiliares indisponíveis no Semantic Scholar por HTTP 429. Esse contador mede entradas sem resolução marcada como CHECK_SKIPPED, não todas as consultas auxiliares. As cinco entradas com WARN acumulam oito alertas; “5 warnings” é a contagem original por entrada. Por essas razões, a rodada não é apresentada como aprovação completa.', '',
                'A validação estrutural anterior foi offline: `VERDICT-LINE: PASS: 0/36 verified, 0 errors, 0 warnings (0 checks skipped)`. Esse resultado anterior apenas verifica sintaxe e duplicatas, e não substitui a rodada online.', '',
                'A verificação automatizada de retratações permaneceu habilitada. A cobertura e as consultas que não puderam ser concluídas estão no resultado original e na triagem. Não foi encontrada indicação positiva de retratação nos registros primários anteriormente consultados; a ausência de aviso não garante a inexistência de retratações. Fontes Web sem DOI/arXiv, cartões e documentação foram conferidos manualmente contra os documentos oficiais arquivados.']
    return ['O verificador bibliográfico fornecido pela habilidade foi executado em modo **offline**, para sintaxe, duplicatas e integridade estrutural. Seu resultado literal é:', '',
            '```text', 'VERDICT-LINE: PASS: 0/36 verified, 0 errors, 0 warnings (0 checks skipped)', '```', '',
            '**Esta linha não é uma aprovação online das 36 referências.** O próprio contador registra zero verificações online. A rodada online desse programa requer um e-mail real de contato. Os documentos, registros oficiais e consultas diretas descritos nas fichas foram efetivamente consultados online por um caminho separado; seus resultados estão nos respectivos manifestos.', '',
            'Os registros Crossref obtidos foram examinados para avisos relacionados a retratação/correção. Não foi encontrada indicação positiva de retratação nos registros consultados, mas não se emite garantia de inexistência de retratações.']


def main():
    if (OUT/'revised_evidence.json').exists():
        raise SystemExit('Historical builder: use scripts/build_revised_report.py for the corrected manuscript.')
    inventory=json.loads((OUT/'inventory.json').read_text())
    online_path=OUT/'bibliography_online.json'
    online=json.loads(online_path.read_text()) if online_path.exists() else None
    pairs=sum([load_pairs(name) for name in ['papers_verdicts.json','models_verdicts.json','methods_verdicts.json']],[])
    actual={(p['occurrence'],p['key']) for p in pairs}
    expected={(o['id'],key) for o in inventory['occurrences'] for key in o['keys']}
    assert actual==expected, {'missing':sorted(expected-actual),'extra':sorted(actual-expected)}
    assert len(pairs)==len(actual), 'Duplicate verdict pair'
    counts=collections.Counter(p['verdict'] for p in pairs)
    snapshot=OUT/'manuscript_snapshot'
    for relative,expected_hash in inventory['source_sha256'].items():
        origin=SQJ/relative
        assert hashlib.sha256(origin.read_bytes()).hexdigest()==expected_hash, f'Manuscript changed: {relative}'
        target=snapshot/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(origin,target)
    paper_meta={r['key']:r for r in json.loads((OUT/'papers_verdicts.json').read_text())['references']}
    archives=json.loads((OUT/'editable_sources_manifest.json').read_text())
    tex_keys={Path(row['archive']).parts[1] for row in archives if row.get('tex_files',0)>0}
    pdf_keys={folder.name for folder in (OUT/'sources').iterdir() if folder.is_dir() and any(p.read_bytes().startswith(b'%PDF') for p in folder.glob('*.pdf'))}
    counts_doc=f'{counts["CONFIRMED"]} CONFIRMED; {counts["PARTIAL"]} PARTIAL; {counts["REJECTED"]} REJECTED; {counts["BLOCKED"]} BLOCKED'
    lines=['# Auditoria das referências de SQJ', '',
           'Consulta: **27 de novembro de 2026**. Manuscrito: `sqj/main.tex`, seus arquivos efetivamente incluídos e `sqj/refs.bib`. Este relatório examina existência, identidade bibliográfica, suporte das afirmações e links oficiais dos modelos. Não modifica o artigo, a bibliografia ou os resultados experimentais.', '',
           '**Resultado principal:** foram localizadas fontes públicas reais correspondentes às **36 entradas**. Não foi identificada referência fabricada. Isso não equivale a confirmar toda afirmação: há diferenças de escopo, atribuições incompletas e metadados que precisam de revisão.', '',
           f'**Cobertura completa:** 36/36 chaves citadas, 35 comandos de citação e 52 associações entre ocorrência e fonte. Não há chave ausente nem entrada não citada. Veredictos dessas 52 associações: **{counts_doc}**.', '',
           'Uma associação PARTIAL pode conter um componente sustentado e outro rejeitado, ou sustentar apenas uma parte de uma frase com várias fontes. As 3 rejeições de subafirmações da revisão cética não são 3 novas associações e não devem ser somadas à contagem de 52. A verdade sobre o software atual também não deve ser confundida com o conteúdo de um artigo antigo.', '',
           '## O que corrigir primeiro', '',
           '| Prioridade | Local | Achado | Providência sugerida |',
           '|---|---|---|---|',
           '| Alta | Background, linhas 49–50 | `compile()` não verifica disponibilidade nem executa imports. O Setup já descreve corretamente esse limite. | Remover “import-level” e manter a descrição de compilabilidade/sintaxe. Contraprova em `compile_import_check.json`. |',
           '| Alta | C008, C009 e C020 | Liu 2023 apresenta HumanEval+, mas MBPP é extensão futura; não documenta MBPP+ nem o conjunto combinado de 563. | Manter as referências de origem e acrescentar fonte versionada do dataset/software e identificação do conjunto congelado usado. |',
           '| Alta | Tabela de modelos e C028–C031 | Referências genéricas não demonstram todos os checkpoints e aliases executados; lançamento Qwen3-Coder enfatiza 480B, enquanto a tabela usa 30B. | Acrescentar os cartões específicos arquivados, inclusive Qwen3.8-27B, e documentar a relação entre alias e checkpoint. |',
           '| Média | C024 | O cartão GLM-4.7-Flash é real; o ano 2025 não está demonstrado. Seu repositório foi criado em janeiro de 2026. | Confirmar a data do cartão específico, distinguir o relatório GLM-4.5 citado dentro dele e acrescentar data de acesso. |',
           '| Média | Legenda/tamanhos da tabela | A legenda promete totais, mas há classes nominais, arredondamentos e uma contagem de backbone. | Declarar a convenção; GPT-OSS informa 20,91B; Qwen3-Coder-30B, 30,5B; Muse, cerca de 29,6B. DeepSeek qualifica 552B como backbone. |',
           '| Média | C031 | O documento citado chama-se MiMo-V2.6-Flash-RL; o título local e o endpoint omitem RL. | Usar o título do documento e registrar a relação com o serviço usado, sem presumir equivalência dos pesos. |',
           '| Editorial | C003, C010, C012 e C018 | Há afirmações coletivas e generalizações mais amplas que cada fonte isolada. | Separar julgamento estruturado, sobrecorreção e efeitos da evidência; restringir generalizações sobre a área e distinguir feedback estático de testes. |', '',
           '## Como conferir as evidências', '',
           'Cada uma das 36 fontes tem uma pasta em [`sources/`](sources/). Os documentos originais recebidos são PDFs, HTML ou Markdown oficiais. `paper.txt` e variantes são extrações desses documentos, não reconstruções de memória. Os manifestos registram URL solicitada/final, horário UTC, tipo, tamanho e SHA-256. Falhas e páginas de desafio foram mantidas como diagnóstico e não usadas como evidência textual.', '',
           f'**Documentos completos:** {len(pdf_keys)} fontes citadas têm PDF; as demais são cartões, páginas oficiais ou documentação de software. **Fontes editáveis:** {len(tex_keys)} trabalhos têm arquivo original de fonte arXiv e diretório `editable-source/`, com {sum(r.get("tex_files",0) for r in archives)} arquivos `.tex`. Os PDFs restantes estão disponíveis mesmo quando o editor não publicou o LaTeX. Não foi criado um falso fonte editável a partir de PDF.', '',
           'Para trabalhos com publicação e preprint, a ficha abaixo identifica a versão realmente lida. Correspondência de título e autores não significa que as duas versões sejam idênticas. CodeTransBenchmark/2027 é uma publicação real, disponibilizada online em novembro de 2026 e atribuída ao volume de 2027.', '',
           'O arquivo [`MANIFEST.sha256`](MANIFEST.sha256) permite detectar alterações locais posteriores; não constitui assinatura do editor. A cópia congelada do texto auditado está em [`manuscript_snapshot/`](manuscript_snapshot/) e seus hashes em [`inventory.json`](inventory.json).', '',
           '## Matriz completa de ocorrência e fonte', '',
           'CONFIRMED = sustenta a afirmação, no escopo explicitado. PARTIAL = requer precisão de atribuição, versão, identidade ou alcance. REJECTED = afirmação contradita ou não sustentada. BLOCKED = conteúdo necessário não pôde ser consultado. Nenhuma ausência em um único índice foi usada como prova de fabricação.', '',
           '| Ocorrência | Fonte | Veredicto | Limite ou evidência |', '|---|---|---|---|']
    if online:
        lines[2:2]=['**Veredito da rodada automatizada online (literal):**', '', '```text', 'VERDICT-LINE: '+online['verdict_line'], '```', '',
                    'O resultado de existência e suporte abaixo é a auditoria das fontes primárias; os alertas e as limitações do programa são discriminados em [VALIDACAO_ONLINE.md](VALIDACAO_ONLINE.md).', '']
    order={o['id']:i for i,o in enumerate(inventory['occurrences'])}
    for pair in sorted(pairs,key=lambda p:(order[p['occurrence']],p['key'])):
        note=pair['note'].replace('|','\\|')
        lines.append(f'| {pair["occurrence"]} | `{pair["key"]}` | {pair["verdict"]} | {note} |')
    lines += ['', '## Catálogo dos 36 documentos de origem', '',
              '| Chave | Identificador ou link citado | Documento local | Fonte editável |', '|---|---|---|---|']
    for entry in inventory['entries']:
        key=entry['key']; fields=entry['fields']; folder=OUT/'sources'/key
        url=re.sub(r'\\url\{([^}]+)\}',r'\1',fields.get('url','')).strip()
        if not url and fields.get('doi'): url='https://doi.org/'+fields['doi']
        if not url and fields.get('eprint'): url='https://arxiv.org/abs/'+fields['eprint']
        chosen=next((folder/name for name in ['published.pdf','published-paper.pdf','paper.pdf','arxiv-paper.pdf','alternative.pdf','card.md','release.html','README.md','landing.html'] if (folder/name).exists()),None)
        assert chosen is not None,key
        document=f'[{chosen.name}]({chosen.relative_to(OUT)})'
        editable='[LaTeX original]('+str((folder/'editable-source').relative_to(OUT))+'/)' if key in tex_keys else 'Não disponibilizado nesta coleta; documento acima preservado'
        lines.append(f'| `{key}` | [fonte citada]({url}) | {document} | {editable} |')
    lines += ['', '## Fichas de evidência: literatura científica', '']
    paper_report=(OUT/'audit_papers.md').read_text()
    # Keep evidence once per source; all verbatim manuscript contexts are in appendix.
    paper_report=re.sub(r'\*\*Como aparece no artigo \(contexto literal de cada ocorrência\):\*\*[\s\S]*?(?=\n### |\Z)','',paper_report)
    lines.append(subreport(paper_report))
    lines += ['', '## Fichas de evidência: modelos', '', subreport((OUT/'audit_models.md').read_text()), '',
              '## Fichas de evidência: benchmarks, adaptação e ferramentas', '', subreport((OUT/'audit_methods.md').read_text()), '',
              '## Sínteses do autor que não são resultados diretamente publicados nas fontes', '',
              'A frase “Generated code is usually judged by executing it” afirma frequência no campo; exemplos selecionados não medem essa frequência. Formulação mais precisa: Execution-based benchmarks assess generated code against finite tests. A frase sobre execução ter se tornado “the reference” também é mais ampla que a evidência apresentada.', '',
              'A frase da introdução “What they do not establish jointly...” é uma síntese sobre o conjunto de trabalhos discutidos, não uma ausência universal comprovada por esta auditoria. Pode ser substituída por uma afirmação positiva sobre a contribuição: We examine these dimensions together on matched candidates with execution-derived labels, including matched specialization and paired static-diagnostic conditions.', '',
              'A frase sobre supervisão poder alterar limiar e categoria preferida é interpretação metodológica; não foi tratada como resultado causal de Hsieh no corpus deste estudo. Da mesma forma, referências de LoRA/QLoRA/Optuna não validam os trials, checkpoints e configurações efetivamente executados. Esses fatos exigem artefatos locais.', '',
              '## Revisão cética e decisões de consolidação', '',
              'A [revisão cética independente](REVISAO_CETICA.md) conferiu 15 afirmações de maior risco: 8 confirmadas, 4 parciais e 3 rejeitadas. Os critérios, populações e documentos consultados estão registrados separadamente. Houve também contestação independente das fichas de métodos. Aceitamos duas melhorias de rastreabilidade: extração alternativa de HumanEval para evitar mistura de colunas e declaração explícita da união de palavra quebrada em LoRA. Reclassificamos a frase “Optuna supports reproducible...” como capacidade confirmada sob condições, pois “supports” não promete reprodução automática.', '',
              'As citações agrupadas podem distribuir os componentes da afirmação entre as fontes: a marcação PARTIAL por fonte individual não exige que cada trabalho prove sozinho a frase inteira. O problema central de EvalPlus permanece porque o componente MBPP+ não está documentado pelo artigo de 2023.', '',
              '## Limites da validação automatizada e de retratações', '',
              *automated_section(online), '',
              '## Apêndice: todas as exemplificações literais do manuscrito', '',
              'A matriz acima associa um veredicto e uma fonte a cada ocorrência abaixo. Os contextos foram extraídos automaticamente do texto ativo e aparecem uma vez por comando, preservando a grafia do original.', '',
              subreport((OUT/'OCORRENCIAS.md').read_text())]
    (OUT/'AUDITORIA_REFERENCIAS.md').write_text('\n'.join(lines)+'\n')
    summary={'created_utc':datetime.now(timezone.utc).isoformat(),'references':len(inventory['entries']), 'occurrences':len(inventory['occurrences']),'pairs':len(pairs),'pair_verdicts':dict(counts),'missing_pairs':[], 'pdf_reference_count':len(pdf_keys),'editable_reference_count':len(tex_keys),'tex_files':sum(r.get('tex_files',0) for r in archives),'manuscript_unchanged':True,'online_checker_run':bool(online),'online_checker_verdict_line':online['verdict_line'] if online else None,'online_checker_summary':online['summary'] if online else None,'online_checker_limitation':online.get('skipped_checks',[]) if online else 'Online round not available; primary documents manually verified online.'}
    (OUT/'audit_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False))


if __name__=='__main__': main()
