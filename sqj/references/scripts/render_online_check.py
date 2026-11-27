"""Render the unchanged online checker result and a separate human triage."""
import json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    if (ROOT/'revised_evidence.json').exists():
        raise SystemExit('Historical renderer: use the final revised audit and bibliography_final_online.json.')
    result=json.loads((ROOT/'bibliography_online.json').read_text())
    decisions_path=ROOT/'online_triage.json'
    decisions=json.loads(decisions_path.read_text()) if decisions_path.exists() else {}
    lines=['# Validação bibliográfica automatizada online', '',
           '```text', 'VERDICT-LINE: '+result['verdict_line'], '```', '',
           'O contato solicitado foi fornecido pelo autor e usado nas consultas. Não se incluiu a credencial de nenhum serviço. Este relatório preserva o veredicto do programa, inclusive alertas e consultas não concluídas. A conferência de existência e suporte das fontes primárias é um resultado separado, em `AUDITORIA_REFERENCIAS.md`.', '',
           '## Resultado original', '',
           f'Modo: `{result["mode"]}`; consulta registrada pelo programa: `{result["checked_at"]}`.', '',
           'Contagens originais:', '', '```json',json.dumps(result['summary'],ensure_ascii=False,indent=2),'```','',
           'Os tipos Web sem DOI/arXiv não são resolvidos automaticamente por esse programa. Isso inclui cartões de modelos, páginas de lançamento e documentação; suas URLs e seu conteúdo foram conferidos separadamente nas fontes oficiais arquivadas.', '',
           '## Índices e verificações que não puderam ser concluídos', '',
           '```json',json.dumps(result.get('skipped_checks',[]),ensure_ascii=False,indent=2),'```','',
           'O texto literal informa `0 checks skipped`, mas o próprio programa lista acima a indisponibilidade parcial do Semantic Scholar. Esse contador registra entradas sem resolução marcada CHECK_SKIPPED; ele não conta todas as consultas auxiliares de comparação de instâncias e contagens de citações. Portanto, zero nesse campo não significa cobertura completa. As consultas bem-sucedidas do mesmo índice permanecem válidas; as falhas HTTP 429 também estão preservadas no log.', '',
           'Os “5 warnings” da linha literal são cinco entradas com WARN. A soma dos alertas por tipo é oito, porque uma mesma referência pode ter vários alertas. Nenhum desses contadores foi reescrito.', '',
           '## Triagem por referência', '',
           'Alertas são transcritos como produzidos pelo programa. A avaliação humana aparece separadamente: uma falha de acesso ou de cobertura do índice não demonstra que uma referência seja falsa.', '']
    for entry in result['entries']:
        lines += [f'### `{entry["key"]}` — {entry["status"]}', '']
        resolved=entry.get('resolved')
        if resolved:
            lines += [f'Resolução automática: [{resolved["source"]}]({resolved["url"]}); DOI retornado: `{resolved.get("doi")}`.', '']
        else: lines += ['Resolução automática: nenhum registro retornado nesta rodada.', '']
        for flag in entry['flags']:
            lines += [f'- **{flag["severity"]} {flag["code"]}**: {flag["message"]}']
        lines += ['']
        if entry['key'] in decisions:
            lines += ['**Triagem contra as fontes primárias arquivadas:** '+decisions[entry['key']], '']
        elif not entry['flags']:
            lines += ['Sem alerta automático. O suporte da afirmação continua limitado ao escopo descrito na ficha da fonte.', '']
        else:
            lines += ['**Triagem:** consultar a ficha da fonte em `AUDITORIA_REFERENCIAS.md`. Não foi feita correção automática no BibTeX.', '']
    lines += ['## Arquivos de reprodução', '',
              '- [JSON original do programa](bibliography_online.json).',
              '- [Log original da execução](bibliography_online.log).',
              '- [Respostas reais dos índices e comprovantes de origem](index_responses/manifest.json).',
              '- [Relatório de afirmações e documentos primários](AUDITORIA_REFERENCIAS.md).', '',
              'A verificação de avisos de retratação permaneceu habilitada no programa. Ausência de aviso não é prova de inexistência de retratação, sobretudo quando um índice esteve indisponível. Nenhum resultado parcial foi declarado como aprovação completa.', '']
    (ROOT/'VALIDACAO_ONLINE.md').write_text('\n'.join(lines))
    readme=ROOT/'README.md'
    text=readme.read_text()
    start=text.index('A rodada automatizada **online**') if 'A rodada automatizada **online**' in text else text.index('A validação estrutural automatizada')
    end=text.index('Os pareceres detalhados intermediários')
    replacement='A rodada automatizada **online** foi executada após o fornecimento do contato solicitado. Resultado literal:\n\n```text\nVERDICT-LINE: '+result['verdict_line']+'\n```\n\nA [validação online e triagem dos alertas](VALIDACAO_ONLINE.md) preserva as contagens originais e distingue limitações dos índices de divergências reais. A auditoria manual das fontes primárias e dos links Web é um resultado separado. Apesar de o contador literal registrar zero checks skipped, o programa reporta consultas auxiliares indisponíveis no Semantic Scholar; por isso a rodada é PARTIAL-PASS. A rodada estrutural offline anterior está preservada em `bibliography_offline.json` e `bibliography_offline.log`.\n\n'
    # Idempotent: later reruns locate the online paragraph instead.
    readme.write_text(text[:start]+replacement+text[end:])
    print(result['verdict_line'])


if __name__=='__main__': main()
