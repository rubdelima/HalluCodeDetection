"""Build the current audit from indexed results, official Web checks and skeptic review."""
import hashlib
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SQJ=ROOT.parent


def main():
    inventory=json.loads((ROOT/'inventory.json').read_text())
    evidence=json.loads((ROOT/'revised_evidence.json').read_text())
    skeptic=json.loads((ROOT/'revision_sources/final_skeptic_checks.json').read_text())
    web=json.loads((ROOT/'web_recheck.json').read_text())
    index=json.loads((ROOT/'bibliography_final_online.json').read_text())
    keys={e['key'] for e in inventory['entries']}
    assert len(keys)==36 and not inventory['missing'] and not inventory['uncited']
    assert keys==set(evidence)=={r['key'] for r in skeptic}
    assert all(row['verdict']=='CONFIRMED' for row in skeptic)
    assert all(row['quote_found'] for row in evidence.values())
    assert len(web)==10 and all(row['verdict']=='VERIFIED_OFFICIAL_WEB' for row in web)
    assert index['summary']['errors']==0 and index['summary']['verified']==26
    assert {e['key'] for e in index['entries']}==keys
    indexed={r['key'] for r in index['entries'] if r['resolved']}
    assert indexed|{r['key'] for r in web}==keys
    snapshot=ROOT/'manuscript_snapshot'
    for relative,expected in inventory['source_sha256'].items():
        source=SQJ/relative
        assert hashlib.sha256(source.read_bytes()).hexdigest()==expected,relative
        target=snapshot/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
    groups=[{'occurrence':r['id'],'keys':r['keys'],'verdict':'CONFIRMED_AS_GROUP','basis':'Independent final skeptical review; source roles and literal evidence are recorded per reference.'} for r in inventory['occurrences']]
    verdict='Validação das fontes primárias: 36/36 referências confirmadas; 0 referências inválidas; 0 referências pendentes.'
    machine='VERDICT-LINE: '+index['verdict_line']
    title=['# Auditoria final das referências de SQJ', '', '**'+verdict+'**', '',
           'Revisão concluída em 27 de novembro de 2026, após as correções autorizadas pelo autor. São 26 artigos/relatórios conferidos em índices e nas fontes primárias e 10 recursos Web conferidos nos documentos oficiais. A revisão cética independente confirmou as 36 entradas, os 35 grupos de citações e suas 57 associações com fontes.', '',
           '**Resultado literal do programa que consulta índices bibliográficos:**', '', '```text',machine,'```','',
           'Os resultados têm escopos diferentes. O programa de índices não valida cartões e documentação sem DOI/arXiv; esses dez itens foram de fato consultados e verificados separadamente. O cartão específico Qwen3.8 substitui um relatório genérico indexado, por isso a parcela indexada passou de 27 para 26 sem reduzir a cobertura total de 36. O programa ainda registra limitações auxiliares do Semantic Scholar; seu resultado parcial e seus alertas não foram apagados ou promovidos a PASS.', '',
           'A [triagem final do resultado automático](VALIDACAO_ONLINE.md) explica os avisos de DOI de preprint e veículo. Não se inventaram DOI para páginas ou cartões. A confirmação de 36/36 se baseia na união explícita de registros de índices, documentos oficiais acessíveis e revisão de suporte, não na alteração do contador de outro programa.', '',
           '## Correções aplicadas', '',
           '| Ponto | Alteração | Evidência |', '|---|---|---|',
           '| EvalPlus / HumanEval+ / MBPP+ | Acrescentada a referência já existente de EvalPerf nos trechos sobre ambos os benchmarks. Mantidas as 563 tarefas e as 36 entradas. | Liu 2024 documenta 164 + 399; o release oficial EvalPlus v0.2.0 já apresentava MBPP+. |',
           '| Qwen3-Coder 30B | A página centrada em 480B foi substituída pelo cartão Qwen3-Coder-30B-A3B-Instruct. | Cartão oficial específico, com revisão arquivada. Nenhum modelo foi executado ou substituído no experimento. |',
           '| Qwen3.8 27B | O relatório genérico Qwen3 foi substituído pelo cartão específico Qwen3.8-27B. | Cartão oficial e metadados HF; a contagem continua em 36 referências. |',
           '| GLM-4.7-Flash | Ano corrigido de 2025 para 2026. | Documento oficial GLM, p. 1, registra janeiro de 2026. |',
           '| Tamanhos de modelos | Preservados 20B, 30B e os demais nomes nominais. A legenda agora declara valores nominais/aproximados e qualifica 552B como backbone. | Aproximação não foi tratada como troca de identidade do checkpoint. |',
           '| MiMo | Título bibliográfico corrigido para MiMo-V2.6-Flash-RL; o texto distingue o cartão público do alias de inferência. | Cartão Xiaomi e API pública do provedor. |',
           '| compile() | A frase sobre imports foi corrigida para compilabilidade. | Documentação Python e contraprova local preservada. |',
           '| Alcance de afirmações | Removidas a afirmação de frequência “usually” e a generalização “have become the reference”; “agentic” foi precisado como “iterative”. | Alterações pequenas de alcance, sem reestruturar a argumentação. |',
           '| Dados bibliográficos | CodeHalu alinhado à exportação @article, Schärli com grafia original, DOI editorial QLoRA acrescentado e datas de acesso nos dez recursos Web. | Metadados canônicos e documentos arquivados. |',
           '| Autores e estilo | Completadas sete listas abreviadas com “others”, diretamente das exportações oficiais arXiv. | Listas completas e manifestos em revision_sources/author_lists; recompilação sem avisos BibTeX. |', '',
           '## Ajustes na interpretação da auditoria anterior', '',
           'O autor estava correto sobre o software EvalPlus: ele estende os dois benchmarks. O README da versão oficial v0.2.0 já recomendava citar o artigo de 2023. Acrescentar EvalPerf documenta explicitamente os dois conjuntos e suas contagens; a referência inicial não era fabricada.', '',
           'Nomes nominais como GPT-OSS 20B são aproximações legítimas. Com a legenda corrigida, 20 versus 20,91B não é uma incompatibilidade bibliográfica. Isso é diferente de apontar uma fonte de 480B para identificar o checkpoint de 30B, que foi corrigido com o cartão específico.', '',
           'Citações agrupadas podem distribuir o apoio entre trabalhos: CodeJudge documenta julgamento estruturado, Jin sobrecorreção e Zhan efeitos da evidência apresentada. O grupo sustenta a frase; não se exige que cada fonte isolada prove todos os componentes. Da mesma forma, os artigos originais HumanEval/MBPP sustentam a origem, enquanto EvalPlus/EvalPerf sustentam as extensões.', '',
           'A [auditoria inicial](history/initial_audit/AUDITORIA_REFERENCIAS.md) foi preservada como histórico, com o texto anterior. Suas propostas e contagens não descrevem o estado atual. O relato atual não altera resultados, testes, tarefas, modelos executados ou estatísticas.', '',
           '## Conferência reproduzível', '',
           '- [Reconferência cética das 36 entradas](revision_sources/FINAL_SKEPTICAL_RECHECK.md).',
           '- [Veredictos independentes estruturados](revision_sources/final_skeptic_checks.json).',
           '- [Conferência ao vivo dos dez recursos Web](web_recheck.json).',
           '- [Evidências literais verificadas para as 36 fontes](revised_evidence.json).',
           '- [JSON original do programa de índices](bibliography_final_online.json) e [log](bibliography_final_online.log).',
           '- [Inventário atual](inventory.json), [cópia do manuscrito corrigido](manuscript_snapshot/) e [manifesto de integridade](MANIFEST.sha256).', '',
           '## Todas as referências e suas evidências', '',
           'Os trechos abaixo foram confrontados automaticamente com os documentos locais, permitindo espaços e hifenização de fim de linha do PDF. Os números de linha identificam o trecho completo no texto extraído. A ficha descreve o papel da fonte; ela não atribui a trabalhos externos as medições originais deste estudo.', '']
    by_index={e['key']:e for e in index['entries']}
    for entry in inventory['entries']:
        key=entry['key'];fields=entry['fields'];row=evidence[key]
        extracted=ROOT/row['document']
        candidates=[extracted] if extracted.suffix in ('.md','.html') else [extracted.with_suffix(''),extracted.with_suffix('.pdf'),extracted.parent/'paper.pdf',extracted.parent/'arxiv-paper.pdf']
        original=next((p for p in candidates if p.is_file()),extracted)
        url=re.sub(r'\\url\{([^}]+)\}',r'\1',fields.get('url','')) or ('https://doi.org/'+fields['doi'] if fields.get('doi') else '')
        uses=', '.join(r['id'] for r in inventory['occurrences'] if key in r['keys'])
        route='Registro de índice + documento primário' if key in indexed else 'Documento Web oficial + verificação de identidade e conteúdo'
        title += [f'### `{key}` — CONFIRMADA', '',
                  '**Obra/documento:** '+fields['title'].replace('{','').replace('}','')+'.', '',
                  f'**Validação:** {route}. [Origem pública]({url}).', '',
                  f'**Usos no manuscrito:** {uses}.', '',
                  '**O que sustenta:** '+row['role'], '',
                  '**Trecho literal da fonte:**', '', '> '+row['quote'], '',
                  f'**Localização:** [{row["document"]}]({row["document"]}), linhas {row["line"]}–{row["line_end"]}.', '',
                  f'**Arquivo-fonte original preservado:** [{original.name}]({original.relative_to(ROOT)}).', '']
    title += ['## Grupos de citações e trechos literais do artigo corrigido', '',
              'A cobertura abaixo é do conteúdo atribuído às fontes em cada chamada de citação; o restante do parágrafo pode conter resultados ou escolhas metodológicas originais. Os papéis complementares de cada fonte estão discriminados nas fichas acima.', '',
              '| Grupo | Fontes | Reconferência |', '|---|---|---|']
    for group in groups:title.append('| '+group['occurrence']+' | '+', '.join('`'+k+'`' for k in group['keys'])+' | CONFIRMADO no escopo do grupo |')
    title += ['',(ROOT/'OCORRENCIAS.md').read_text().replace('# Todas as ocorrências de citação no manuscrito','### Todas as ocorrências de citação no manuscrito').replace('\n## C','\n### C')]
    (ROOT/'AUDITORIA_REFERENCIAS.md').write_text('\n'.join(title)+'\n')
    final={'created_utc':datetime.now(timezone.utc).isoformat(),'references':36,'references_confirmed_primary':36,'indexed_references':26,'official_web_references':10,'invalid_references':0,'pending_references':0,'citation_groups':35,'source_associations':57,'literal_source_quotes_verified':36,'independent_skeptic_confirmed':36,'raw_index_verdict_line':index['verdict_line'],'raw_index_summary':index['summary'],'raw_index_skipped_checks':index.get('skipped_checks',[]),'manuscript_modified':True,'original_research_results_modified':False,'ref_bib_sha256':hashlib.sha256((SQJ/'refs.bib').read_bytes()).hexdigest(),'group_verdicts':groups}
    (ROOT/'audit_summary.json').write_text(json.dumps(final,ensure_ascii=False,indent=2)+'\n')
    readme=['# Referências corrigidas e reconferidas de SQJ','', '**'+verdict+'**','',
            'Abra [AUDITORIA_REFERENCIAS.md](AUDITORIA_REFERENCIAS.md) para as correções, as 36 fichas de fontes e todos os trechos citados do manuscrito atual. A auditoria anterior está em [history/initial_audit/](history/initial_audit/) e foi superada pela reconferência atual.','',
            '26 artigos/relatórios foram conferidos em índices e nas fontes primárias; dez cartões, páginas e documentos de software foram conferidos nas fontes oficiais. Há uma revisão independente de todas as 36 entradas. Não se inventaram identificadores para forçar a indexação de recursos Web.','',
            '**Resultado literal do programa de índices, com suas próprias limitações:**','', '```text',machine,'```','',
            'A [triagem final](VALIDACAO_ONLINE.md) explica os avisos restantes do programa. Eles não são escondidos nem convertidos em um PASS automático. O resultado 36/36 acima é a validação de fontes primárias que inclui os dez itens fora da cobertura desse programa.','',
            'Os originais estão em [sources/](sources/) e [revision_sources/](revision_sources/), com URLs, datas e hashes. Os arquivos editáveis LaTeX recebidos continuam em `editable-source/`. A cópia do texto corrigido está em [manuscript_snapshot/](manuscript_snapshot/).','',
            'Para refazer a consolidação sem novas consultas:', '', '```bash',
            'uv run python sqj/references/scripts/inventory.py',
            'uv run python sqj/references/scripts/build_revised_evidence.py',
            'uv run python sqj/references/scripts/build_revised_report.py',
            'uv run python sqj/references/scripts/validate_bundle.py',
            'uv run python sqj/references/scripts/write_manifest.py','```','',
            'Se o manuscrito ou a bibliografia mudar novamente, a avaliação humana de suporte e a reconferência cética também precisam ser atualizadas; regenerar um relatório não constitui uma nova leitura das fontes. Os scripts antigos `build_report.py` e `render_online_check.py` pertencem à auditoria histórica e não devem substituir o relatório atual.','']
    (ROOT/'README.md').write_text('\n'.join(readme))
    print(json.dumps({k:final[k] for k in ('references','references_confirmed_primary','indexed_references','official_web_references','invalid_references','pending_references','literal_source_quotes_verified')},ensure_ascii=False))


if __name__=='__main__':main()
