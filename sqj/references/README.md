# Referências corrigidas e reconferidas de SQJ

> A auditoria acompanha o manuscrito arquivado em `manuscript_snapshot/`.
> Posteriormente, o autor solicitou títulos curtos nas tabelas e a restauração
> de frases anteriores de Related Work; a bibliografia não foi alterada.

**Validação das fontes primárias: 36/36 referências confirmadas; 0 referências inválidas; 0 referências pendentes.**

Abra [AUDITORIA_REFERENCIAS.md](AUDITORIA_REFERENCIAS.md) para as correções, as 36 fichas de fontes e todos os trechos citados do manuscrito atual. A auditoria anterior está em [history/initial_audit/](history/initial_audit/) e foi superada pela reconferência atual.

26 artigos/relatórios foram conferidos em índices e nas fontes primárias; dez cartões, páginas e documentos de software foram conferidos nas fontes oficiais. Há uma revisão independente de todas as 36 entradas. Não se inventaram identificadores para forçar a indexação de recursos Web.

**Resultado literal do programa de índices, com suas próprias limitações:**

```text
VERDICT-LINE: PARTIAL-PASS: 26/36 verified, 0 errors, 6 warnings (0 checks skipped) — 3 MISSING_DOI, 2 CANONICAL_INSTANCE, 1 AUTHOR_LIST_DIFFERS, 1 ENTRY_TYPE_MISMATCH, 1 VENUE_MISMATCH
```

A [triagem final](VALIDACAO_ONLINE.md) explica os avisos restantes do programa. Eles não são escondidos nem convertidos em um PASS automático. O resultado 36/36 acima é a validação de fontes primárias que inclui os dez itens fora da cobertura desse programa.

Os originais estão em [sources/](sources/) e [revision_sources/](revision_sources/), com URLs, datas e hashes. Os arquivos editáveis LaTeX recebidos continuam em `editable-source/`. A cópia do texto corrigido está em [manuscript_snapshot/](manuscript_snapshot/).

Para refazer a consolidação sem novas consultas:

```bash
uv run python sqj/references/scripts/inventory.py
uv run python sqj/references/scripts/build_revised_evidence.py
uv run python sqj/references/scripts/build_revised_report.py
uv run python sqj/references/scripts/validate_bundle.py
uv run python sqj/references/scripts/write_manifest.py
```

Se o manuscrito ou a bibliografia mudar novamente, a avaliação humana de suporte e a reconferência cética também precisam ser atualizadas; regenerar um relatório não constitui uma nova leitura das fontes. Os scripts antigos `build_report.py` e `render_online_check.py` pertencem à auditoria histórica e não devem substituir o relatório atual.
