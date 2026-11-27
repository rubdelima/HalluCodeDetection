# Referências e evidências de SQJ

Abra primeiro [AUDITORIA_REFERENCIAS.md](AUDITORIA_REFERENCIAS.md). Esse Markdown reúne os achados, a matriz das 52 associações de citação, fichas das 36 referências, trechos extraídos das fontes e todas as 35 ocorrências literais do manuscrito.

- [sources/](../../sources): uma pasta por chave bibliográfica; PDFs, páginas/cartões oficiais, textos extraídos e comprovantes de origem. O suplemento Qwen3.8 está separado das 36 entradas atuais.
- [manuscript_snapshot/](manuscript_snapshot/): cópia do texto e da bibliografia efetivamente auditados.
- [REVISAO_CETICA.md](REVISAO_CETICA.md): contestação independente das afirmações de maior risco.
- [audit_summary.json](audit_summary.json): cobertura e contagens consolidadas.
- [bundle_validation.json](bundle_validation.json): checagem de arquivos, caminhos e hashes.
- [MANIFEST.sha256](MANIFEST.sha256): integridade local do pacote.

Os arquivos `source.tar` ou `arxiv-source.tar` são os arquivos editáveis originais obtidos no arXiv. Seu conteúdo regular foi extraído em `editable-source/`, sem executar código. Há fonte editável para 21 trabalhos; os outros artigos têm PDF, mas o LaTeX não foi obtido. Páginas de modelos e documentação têm HTML/Markdown oficial, pois não são necessariamente artigos com PDF.

A rodada automatizada **online** foi executada após o fornecimento do contato solicitado. Resultado literal:

```text
VERDICT-LINE: PARTIAL-PASS: 27/36 verified, 0 errors, 5 warnings (0 checks skipped) — 3 MISSING_DOI, 2 ENTRY_TYPE_MISMATCH, 1 AUTHOR_LIST_DIFFERS, 1 CANONICAL_INSTANCE, 1 VENUE_MISMATCH
```

A [validação online e triagem dos alertas](VALIDACAO_ONLINE.md) preserva as contagens originais e distingue limitações dos índices de divergências reais. A auditoria manual das fontes primárias e dos links Web é um resultado separado. Apesar de o contador literal registrar zero checks skipped, o programa reporta consultas auxiliares indisponíveis no Semantic Scholar; por isso a rodada é PARTIAL-PASS. A rodada estrutural offline anterior está preservada em `bibliography_offline.json` e `bibliography_offline.log`.

Os pareceres detalhados intermediários são `audit_papers.md`, `audit_models.md` e `audit_methods.md`. A existência de uma obra não confirma automaticamente a atribuição feita no manuscrito. Citações agrupadas podem distribuir os componentes de uma frase entre trabalhos diferentes; os veredictos individuais explicitam essa distribuição.

## Reproduzir a consolidação e verificar o pacote

Execute a partir da raiz do projeto:

```bash
uv run python sqj/references/scripts/inventory.py
uv run python sqj/references/scripts/extract_sources.py
uv run python sqj/references/scripts/render_online_check.py
uv run python sqj/references/scripts/build_report.py
uv run python sqj/references/scripts/validate_bundle.py
uv run python sqj/references/scripts/write_manifest.py
```

`inventory.py` usa o parser da habilidade instalada `verify-citations`; a localização está declarada no script. `render_online_check.py` lê o JSON já obtido, sem refazer consultas. As rotinas de coleta registradas nesta pasta dependem de rede e podem obter revisões mais recentes; não são necessárias para ler ou validar os arquivos já recebidos. Não execute coletas novamente para reproduzir a evidência congelada. Para conferir seus hashes sem rede:

```bash
cd sqj/references
sha256sum --check MANIFEST.sha256
```
