"""Preserve the final index verdict and adjudicate coverage warnings separately."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
NOTES={
 'liu2024evalperf':'O programa resolveu um registro do preprint, que chama o veículo de arXiv e recomenda seu DOI. A primeira linha do PDF arquivado identifica COLM 2024, coerente com a entrada publicada e a citação canônica dos autores no README do EvalPlus. Não se substitui uma conferência real por arXiv nem se apresenta o DOI de preprint como DOI editorial para satisfazer esse fallback. Os avisos são de instância/cobertura do índice, não de obra falsa ou veículo inventado.',
 'chen2024selfdebug':'A publicação ICLR 2024 está nos anais oficiais arquivados. O DOI sugerido pelo programa é do preprint, não um DOI editorial obrigatório. A grafia Schärli foi corrigida para a forma do PDF; não permanece uma divergência real de autor. Não se inventa um DOI de conferência.',
 'hu2022lora':'A referência de ICLR 2022 é confirmada pelo OpenReview e pela página dos próprios autores na Microsoft Research. O registro recuperado pelo programa aponta para o preprint de 2021 e sugere o DOI desse preprint. A conferência foi mantida; ausência de DOI editorial não invalida a entrada nem exige trocar a instância citada.'
 ,'huang2024effibench':'A versão publicada e seu DOI são confirmados pelos anais oficiais NeurIPS 2024. O preprint alternativo do mesmo trabalho pode ter uma contagem maior no Semantic Scholar, o que não o torna outra publicação de periódico nem invalida o DOI editorial. A preferência pela instância publicada foi mantida explicitamente; nenhum aviso automático de popularidade é ocultado ou usado para trocar a obra.'
 ,'hsieh2023distilling':'A entrada cita a publicação oficial Findings of ACL 2023, DOI 10.18653/v1/2023.findings-acl.507. O outro DOI mostrado pelo índice identifica o preprint arXiv do mesmo trabalho. A contagem de citações no índice não torna incorreta a versão publicada nos anais, que foi mantida deliberadamente.'
 ,'openai2025gptoss':'A lista de 126 nomes foi transcrita da exportação BibTeX oficial do arXiv arquivada em revision_sources/author_lists/openai2025gptoss.bib. O feed Atom do arXiv lista 127 elementos author, mas um deles contém apenas dois-pontos (:) após OpenAI, sem nome de pessoa. Assim, o alerta de contagem inclui esse elemento espúrio; nenhum autor foi removido da exportação BibTeX. O feed original está preservado na pasta index_responses.'
}


def main():
    result=json.loads((ROOT/'bibliography_final_online.json').read_text())
    evidence=json.loads((ROOT/'revised_evidence.json').read_text())
    rows=['# Validação final nos índices bibliográficos', '',
          '```text','VERDICT-LINE: '+result['verdict_line'],'```','',
          'Esta é a saída original do verificador de índices. A [auditoria final de fontes primárias](AUDITORIA_REFERENCIAS.md) confirma 36/36 referências mediante 26 registros indexados e dez documentos oficiais Web consultados, com revisão cética independente. São métodos com coberturas diferentes, descritos explicitamente.', '',
          'O programa não consulta URLs de itens Web sem DOI/arXiv. Portanto, sua parcela 26/36 não significa que dez fontes sejam inválidas ou não tenham sido abertas. As dez foram obtidas ao vivo e confrontadas com identidade e conteúdo em [web_recheck.json](web_recheck.json). A substituição do relatório Qwen3 genérico pelo cartão Qwen3.8 específico explica a mudança da parcela indexada, anteriormente 27/36.', '',
          '## Contagens originais e limitações', '', '```json',json.dumps(result['summary'],ensure_ascii=False,indent=2),'```','',
          'Limitações registradas pelo próprio programa:', '', '```json',json.dumps(result.get('skipped_checks',[]),ensure_ascii=False,indent=2),'```','',
          'Apesar do contador literal “0 checks skipped”, o programa registra acima falhas HTTP 429 em consultas auxiliares ao Semantic Scholar. O contador contabiliza entradas sem resolução marcada CHECK_SKIPPED, não todas as consultas auxiliares sobre instâncias ou contagens de citações. A limitação foi mantida, sem transformar PARTIAL-PASS em PASS.', '',
          'Os avisos de índices abaixo foram confrontados com a instância efetivamente citada. Não se acrescentaram DOI de outra instância apenas para silenciar um aviso. A consulta de avisos de retratação permaneceu habilitada; nenhum aviso positivo de retratação foi retornado nesta rodada. Ausência de aviso é uma verificação de melhor esforço, não uma garantia universal.', '',
          '## Triagem de cada entrada', '']
    for entry in result['entries']:
        key=entry['key'];rows += [f'### `{key}` — programa: {entry["status"]}', '']
        if entry['resolved']:
            source=entry['resolved'];rows += [f'Registro retornado: [{source["source"]}]({source["url"]}).', '']
        for flag in entry['flags']:rows += [f'- **{flag["severity"]} {flag["code"]}**: {flag["message"]}']
        if entry['flags']:rows += ['']
        if key in NOTES: note=NOTES[key]
        elif not entry['resolved']:note='Documento oficial Web conferido ao vivo e confirmado independentemente. '+evidence[key]['role']
        else:note='Registro real e identidade conferida. '+evidence[key]['role']
        rows += ['**Conclusão da conferência da fonte primária:** '+note,'']
    rows += ['## Arquivos originais', '',
             '- [JSON da rodada final](bibliography_final_online.json).',
             '- [Log da rodada final](bibliography_final_online.log).',
             '- [Respostas reais dos índices](index_responses/manifest.json).',
             '- [Documentos adicionais e metadados canônicos](revision_sources/).',
             '- [Checagem independente das 36 referências](revision_sources/FINAL_SKEPTICAL_RECHECK.md).','']
    (ROOT/'VALIDACAO_ONLINE.md').write_text('\n'.join(rows))
    print(result['verdict_line'])


if __name__=='__main__':main()
