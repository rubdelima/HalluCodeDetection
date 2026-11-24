# A5 — Alinhamento do manuscrito ao Software Quality Journal

**Data:** 22 nov 2026 · **Alvo:** Software Quality Journal (Springer Nature, `sn-jnl`), special collection *Artificial Intelligence and Agentic-Based Automation for Software Testing* (deadline 15 jan 2027).
**Escopo desta auditoria:** leitura integral do código LaTeX de `article/`, verificação dos artefatos empíricos em `data/results/` e `artifacts/`, e execução dos gates determinísticos disponíveis. **Nenhum arquivo de `article/` ou `src/` foi modificado.**
**Restrição de escopo decidida pelo usuário:** remover treinamento de detector (fine-tuning/QLoRA/Optuna) do escopo central; concentrar em **detecção por tipo de alucinação** e **correção**; reduzir de 7 para ~4 RQs.

**Documentos de orientação lidos:** `AGENTS.md`, `sqj/AUDITORIA_METODOLOGICA.md`, `sqj/PROTOCOL_REEXECUCAO.md`, `sqj/current-manuscript-diagnostic(1).md`, `sqj/structural-report(1).md`, `sqj/SKILL(1).md`, além de `sqj/sqj-submission-writer.zip` (extraído em `/tmp`, usado para rodar o checker oficial).

---

## 0. Veredito executivo

O manuscrito **não é submetível ao SQJ no estado atual**. O checker oficial do próprio projeto (`sqj_check.py`) retorna **NOT READY — PASS 12 · FAIL 4 · WARN 1 · UNVERIFIED 7** sobre `article/main.tex`. Duas das quatro falhas são cosméticas e reversíveis em um dia (classe, abstract); as outras duas são de conformidade editorial (declarações obrigatórias ausentes). O problema mais grave, porém, não é formal: **o resultado central de RQ2 é indistinguível de um preditor constante**, e **as duas RQs mais alinhadas ao tema da special collection (RQ5 e RQ6) são as que têm menos artefato reproduzível local**. A reestruturação para 4 RQs é viável e, na prática, resolve os dois problemas ao mesmo tempo: força a comparação por tipo de alucinação com prevalência explícita e concentra o texto onde os artefatos existem.

---

## 1. Inventário: `article/main.tex` e `article/sections/*.tex`

### 1.1 `main.tex` (82 linhas)

| Item | Valor | Linha |
|---|---|---|
| Classe | `\documentclass{sbc2019}` | L7 |
| Path hack para a classe | `\def\input@path{{template/}}` | L3-5 |
| Metadados JSERD | `\jid{JSERD}`, `\jtitle{...JSERD}`, `\copyrightstatement{CC-BY 4.0}` | L32-34 |
| Título | "HalluCodeDetection: Detecting Hallucinations in Code Generation" | L38 |
| Autor | Rubens Nascimento de Lima, sem ORCID/afiliação/e-mail (`% TODO before submission` acima) | L40-44 |
| Abstract | ambiente `abstract`, **2 parágrafos**, sem `\cite` | L49-55 |
| Keywords | `\begin{keywords}` com **4 termos** | L57-59 |
| Corpo | 13 `\input` (intro, related, method, setup, RQ1–RQ7, threats, conclusion) | L62-77 |
| Bibliografia | `\bibliographystyle{apalike}` + `\bibliography{refs}` | L79-80 |
| Figuras referenciadas | `code_generation_results.pdf`, `rq5_runtime_venn.pdf` | via seções |

Observações: **não existe seção de Discussion** (o fluxo salta de RQ7 para Threats); **não existe nenhuma declaração** de Data Availability, Competing Interests, Funding, Author Contributions ou Ethics; `hyperref` é carregado manualmente (L14), o que colide com o `sn-jnl` (que já o carrega).

### 1.2 Seções

Legenda de evidência: caminho do artefato em `data/results/` ou `artifacts/` que sustenta os números.

| Arquivo | Linhas | Título / RQ | Floats | Evidência empírica | Palavras de prosa |
|---|---|---|---|---|---|
| `1_introduction.tex` | 29 | Introduction (nenhuma RQ) | — | nenhuma (8 chaves de citação) | 767 |
| `2_related_work.tex` | 9 | Related Work | — | nenhuma (4 parágrafos, 4 chaves) | 447 |
| `3_methodology.tex` | 116 | Methodology; subseções L22 Benchmark, L27 Ground Truth, L91 Metrics, L103 Statistical Analysis, L111 Specialized Error Detectors | **Algorithm 1** (L41, rotulagem por execução); **Tabela `tab:error_types`** (L68-89) | definições operacionais; nenhum número | 1.608 |
| `4_experimental_setup.tex` | 230 | Experimental Setup; L3 Models, L42 Code Generation, L48 Error Detection/Self-Eval, L54 Specialized Detector Training, L120 Static Analysis, L152 Tool-Assisted | **`tab:models`** (L7-40), **`tab:dataset_split`** (L67-96), **`tab:training_params`** (L98-118), **`tab:pyright_runtime_groups`** (L126-150), **`fig:cycle_verification`** (L161-187, TikZ), **`fig:cycle_generation`** (L198-229, TikZ) | `data/results/evalplus/dataset_base.json` (6.193 linhas), `judge/dataset_judge.jsonl` (18.579), configs de treino | 1.563 |
| `5_1_rq1.tex` | 266 | RQ1: geração de código | **`fig:rq1_generation`** (L19-24), **`table* tab:rq2_detection`** (L32-261) | `dataset_base.json` (11 modelos × 563), `phase1_opencode_baselines/` (2 × 563) | **207** |
| `5_2_rq2.tex` | 125 | RQ2: detecção de erros | **`tab:self_detection`** (L24+) | `evaluation_results.jsonl` (74.626 linhas, 20 condições); `artifacts/statistics/rq2_detection_metrics_ci.csv`, `rq2_self_detection_wilson.csv` | 465 |
| `5_3_rq3.tex` | 46 | RQ3: detectores especializados (treino) | **`tab:rq3_specialization`** (L9-42) | `evaluation_results.jsonl` (4 modelos `trained/*`); `rq3_specialization_comparisons.csv` (32 linhas) | 321 |
| `5_4_rq4.tex` | 22 | RQ4: ferramentas estáticas vs SLMs | **`tab:rq4_tools`** (L6-18) | `phase5/static_analysis_results.jsonl` (37.158 = 6 ferramentas × 6.193); `rq4_static_tool_estimates.csv` (12 linhas) | **181** |
| `5_5_rq5.tex` | 60 | RQ5: feedback estático na detecção | **`table* tab:rq5_detection_delta`** (L3-47), **`fig:runtime_venn`** (L49-54) | `phase7/classification_with_tools.jsonl` (**2.486 linhas = 2 detectores × 1.243**); `rq4_phase7_detection_comparisons.csv` (**16 linhas**) | 364 |
| `5_6_rq6.tex` | 130 | RQ6: ciclo iterativo na geração (correção) | **`tab:rq6_generation_delta`** (L3-120) | `phase6/generation_with_tools.jsonl` (**1.126 linhas = 2 modelos × 563**); `rq4_phase6_generation_comparisons.csv` (**2 linhas**) | 369 |
| `5_7_rq7.tex` | 11 | RQ7: SLMs vs modelos grandes | **nenhum** | derivado de RQ1/RQ2/RQ5/RQ6; `rq1_pairwise_mcnemar.csv` (78 pares, 13 modelos) | 328 |
| `6_threats.tex` | 29 | Threats to Validity (L4 Construct, L13 Internal, L25 External) | — | — | 975 |
| `7_conclusion.tex` | 22 | Conclusion (L15 Future Work) | — | — | 710 |

**Total:** 1.087 linhas de seção, 8.539 palavras de prosa (excluindo corpos de float), 15 floats (1 algoritmo, 9 tabelas, 5 figuras).

### 1.3 Três anomalias estruturais

1. **A tabela de RQ2 mora dentro do arquivo de RQ1.** `tab:rq2_detection` está em `5_1_rq1.tex:32-261`; o arquivo de RQ2 (`5_2_rq2.tex`) não contém a tabela principal da própria RQ. A prosa de RQ1 tem só 207 palavras porque 230 das 266 linhas do arquivo são a tabela de outra RQ.
2. **RQ7 não tem nenhum float** e é uma síntese textual de quatro experimentos anteriores (`5_7_rq7.tex:1-11`). Não é uma RQ empírica independente; é discussão disfarçada.
3. **`article/figures/confusion_matrices.pdf` é órfão no working tree** mas está vivo em `article/overleaf/sections/5_3_rq3.tex:49`. As duas cópias divergiram.

---

## 2. Diagnóstico de formato SQJ

### 2.1 Resultado do checker oficial

Executado sobre a árvore atual (`/tmp/sqjskill/sqj-submission-writer/scripts/sqj_check.py --tex article/main.tex`):

```
NOT READY | {'PASS': 12, 'FAIL': 4, 'WARN': 1, 'UNVERIFIED': 7}
```

| ID | Status | Achado |
|---|---|---|
| J05 | **FAIL** | Classe não é `sn-jnl` |
| J07length | **FAIL** | Abstract detectado com ~343 palavras (limite 150–250) |
| J12 | **FAIL** | Sem Data Availability Statement |
| J13 | **FAIL** | Sem Competing Interests declaration |
| P_RQ | **WARN** | 7 cabeçalhos de RQ detectados (alvo do projeto: 4) |
| J04/J06/J10style/J11/FIT/METHOD/ETHICS | UNVERIFIED | exigem decisão humana ou portal |
| J14inputs / J07citations / J08 / SEC_introduction | PASS | 14 fontes expandidas; sem citações no abstract; 4 keywords; introdução com conteúdo esperado |

### 2.2 Tabela de conformidade detalhada

| Requisito SQJ | Estado atual | Evidência |
|---|---|---|
| Classe `sn-jnl` | **AUSENTE** | `main.tex:7` usa `sbc2019`. Não existe **nenhum** `sn-jnl.cls` nem `sn-mathphys*.bst` na máquina: `find` em `/home`, `/mnt/ssd`, `/usr/share` e `/opt` retorna vazio, e não há `kpsewhich`/`tlmgr` (sem TeX Live instalado). |
| Pacote de template em `~/HalluCodeDetection_metodologia/sqj_template/` | **NÃO EXISTE nesta máquina** | `ls` → *No such file or directory*; o diretório `~/HalluCodeDetection_metodologia/` inteiro não existe. O `AGENTS.md` (seção "Methodological audit status") está **desatualizado** para este host. |
| Abstract 150–250 palavras | **360 palavras** (contagem minha, excluindo o rótulo "Abstract") / **343** (checker). ~44% acima do teto. | `main.tex:49-55` |
| Sem citações no abstract | ✅ conforme | nenhum `\cite` em `main.tex:49-55` |
| Keywords 4–6 | ✅ 4 termos, mas **"Specialized Fine-tuning" ficará inválido** após o corte do treino | `main.tex:57-59` |
| Data Availability | **AUSENTE** | busca por `artifacts|jsonl|csv|github|zenodo|replicat` em todos os `.tex` → **nenhuma** declaração |
| Competing Interests | **AUSENTE** | idem |
| Funding | **AUSENTE** | busca por `Funding` → 0 ocorrências |
| Author Contributions | **AUSENTE** | busca por `Author Contribution` → 0 |
| Ethics / consentimento | **AUSENTE** | busca por `Ethics` → 0 |
| Estilo bibliográfico Springer | **INCOMPATÍVEL** | `main.tex:79` `apalike`; `sn-jnl` espera `sn-*` (p.ex. `sn-mathphys-ay` para autor-ano) |
| Metadados de periódico correto | **ERRADO** | `\jid{JSERD}`, `\jtitle{...JSERD}`, `\copyrightstatement{CC-BY}` (`main.tex:32-34`) — comandos inexistentes em `sn-jnl` |
| Title page completo | **INCOMPLETO** | `main.tex:40-44`: sem afiliação institucional, sem e-mail, sem ORCID |
| Discussion | **AUSENTE** | `main.tex:62-77` |

### 2.3 Migração `sbc2019` → `sn-jnl` (checklist mecânico)

1. `\documentclass[sn-basic]{sn-jnl}` (ou `sn-mathphys-ay` para autor-ano).
2. Remover `\makeatletter…\input@path{{template/}}…` (`main.tex:3-5`) e apagar a dependência de `article/template/`.
3. Remover `\usepackage{hyperref}` (`main.tex:14`) — `sn-jnl` já carrega; duplicar gera *Option clash*.
4. Remover `\jid`, `\jtitle`, `\copyrightstatement` (`main.tex:32-34`).
5. Trocar `\author[de Lima]{\affil{...}}` por `\author*[1]{\fnm{Rubens}\sur{Nascimento de Lima}\email{...}}\affil*[1]{\orgname{...}\orgaddress{...}}`.
6. Trocar `\begin{abstract}…\end{abstract}` por `\abstract{...}` e `\begin{keywords}…\end{keywords}` por `\keywords{a,b,c,d}`.
7. Substituir `\bibliographystyle{apalike}` por `sn-mathphys-ay` (ou `sn-apa`), mantendo autor-ano.
8. Converter os dois `\begin{table*}` (`5_1_rq1.tex:32`, `5_5_rq5.tex:3`) para `table` — `sn-jnl` é coluna única, `table*` só empurra o float.
9. Acrescentar o *back matter* obrigatório (`\bmhead{Data Availability}`, `\bmhead{Competing Interests}`, `\bmhead{Funding}`, `\bmhead{Author Contributions}`).
10. Copiar `sn-jnl.cls`, `sn-*.bst` e `sn-jnl-sample.tex` para `article/template/` **e** para `article/overleaf/template/`; as duas cópias precisam voltar a bater.

---

## 3. Plano de reestruturação em 4 RQs (detecção por tipo + correção)

### 3.1 Princípio organizador

As RQs atuais respondem a três perguntas diferentes que se sobrepõem: *o modelo gera código correto?* (RQ1), *o modelo classifica o erro?* (RQ2/RQ5), *o modelo conserta o código?* (RQ6), e ainda *modelos grandes são melhores?* (RQ7). A nova estrutura separa **três objetos de medição** — detecção, evidência externa, correção — e transforma a comparação com modelos grandes em **eixo transversal**, não em RQ.

O `PROTOCOL_REEXECUCAO.md` (L7-9) já define o estimando correto e ele deve ser adotado como contrato: alvo binário primário "ao menos uma falha observada nos testes" versus "nenhuma falha", reportando **F1, Precision, Recall, FPR, balanced accuracy e prevalência**; classes `RUNTIME_EXCEPTION`, `TIMEOUT`, `FUNCTIONAL_MISMATCH`, `PASSED_TESTS` como alvos secundários multilabel.

### 3.2 As quatro RQs

| Nova RQ | Pergunta | Seções atuais que a alimentam | Floats que sobrevivem | Dados necessários | O que precisa ser recomputado |
|---|---|---|---|---|---|
| **RQ1 — Detecção por tipo** | Com que confiabilidade os SLMs identificam **cada tipo** de alucinação, e o perfil por tipo difere do perfil de geração? | `5_2_rq2.tex` (núcleo) + `5_1_rq1.tex:32-261` (tabela) + `3_methodology.tex:27-101` | `tab:rq2_detection` (mover para cá, **adicionar linha de prevalência e baseline**), `tab:self_detection`, `tab:error_types`, Algorithm 1, `fig:rq1_generation` **só como painel de prevalência** | `evaluation_results.jsonl` (20 condições × 3.729), `artifacts/statistics/rq2_detection_metrics_ci.csv`, `rq2_self_detection_wilson.csv` | Precision e F1 **por classe** com IC (o CSV atual só tem recall por classe); linha de prevalência (72,41 / 21,88 / 6,35 / 1,37%); delta vs. baseline constante; contagem separada de `INVALID_DETECTOR_OUTPUT` (hoje colapsada em predição vazia, `4_experimental_setup.tex:52`); re-derivar self-detection sobre denominadores 51/237/816/2700 |
| **RQ2 — Ferramentas como detectores** | Ferramentas determinísticas detectam os mesmos tipos com que confiabilidade, e onde elas e os modelos se sobrepõem? | `5_4_rq4.tex` (crescer de 181 para ~700 palavras) + `4_experimental_setup.tex:120-150` | `tab:rq4_tools` (**reformulada com TP/FP/FN/TN**), `tab:pyright_runtime_groups` | `phase5/static_analysis_results.jsonl` (37.158), `rq4_static_tool_estimates.csv` | **Unificar denominadores** (ver §7, risco 5); Precision/FP a partir de `predicted_runtime`/`predicted_syntax`; Wilson CI por classe; custo (já existe `mean_seconds`); matriz de sobreposição modelo×ferramenta |
| **RQ3 — Feedback de ferramenta na detecção** | O feedback estático melhora a detecção por tipo ou apenas desloca o erro para outra classe? | `5_5_rq5.tex` (reescrever) + `4_experimental_setup.tex:152-187` | `tab:rq5_detection_delta` (**reduzida aos modelos verificados**), `fig:runtime_venn` (recomputar), `fig:cycle_verification` | `phase7/classification_with_tools.jsonl` (**2.486 = 2 detectores × 1.243**), `rq4_phase7_detection_comparisons.csv` (**16 linhas**) | Reduzir de "18 configurações / 4.266 julgados" para as 2 condições efetivamente persistidas **ou** reexecutar Phase 7 para os SLMs; Holm na família de 8 métricas × 2 modelos; reportar a **regressão significativa de Runtime Recall** |
| **RQ4 — Correção pelo ciclo iterativo** | Quais tipos de alucinação o ciclo com ferramentas efetivamente corrige, a que custo em ciclos, e o ganho é atribuível à ferramenta? | `5_6_rq6.tex` (remover linhas SLM sem artefato) + `4_experimental_setup.tex:198-229` | `tab:rq6_generation_delta` (**reduzida a 2 modelos**), `fig:cycle_generation` | `phase6/generation_with_tools.jsonl` (**1.126 = 2 modelos × 563**, campo `rounds` para Avg Cyc), `rq4_phase6_generation_comparisons.csv` (**2 linhas**) | Recomputar transições **por tipo** (correct→-functional→-runtime→syntax) a partir de `levels` fase 1 vs `levels` fase 6; adicionar **controle iteration-only** ou rebaixar a afirmação causal (exigência `official-requirements.md`, item 3) |

### 3.3 O que acontece com o eixo "modelos grandes" (ex-RQ7)

Deixa de ser RQ e vira **coluna de grupo** em todas as tabelas (`Small language models` / `Large models used for comparison`, como já ocorre em `tab:models` L15/L28). A tabela de 78 pares (`rq1_pairwise_mcnemar.csv`) entra como **tabela de apêndice** única, com a família de Holm declarada explicitamente.

### 3.4 O que acontece com a ex-RQ3 (treino) e a ex-RQ1 (geração)

- **Ex-RQ1 (geração)** → não é mais resultado; vira **§ "Outcome prevalence"** dentro da RQ1 nova (2 parágrafos + `fig:rq1_generation` reetiquetada como distribuição de prevalência). É ela que fornece os 72,41% / 21,88% / 6,35% / 1,37% que dão sentido a todos os recalls.
- **Ex-RQ3 (treino)** → Apêndice "Specialized detectors (exploratory)", explicitamente rotulado como fora do escopo central e sem reivindicação de contribuição.

### 3.5 Estrutura-alvo de seções

```
1 Introduction
2 Related Work                (~1.200-1.500 palavras; hoje 447)
3 Methodology
  3.1 Benchmark and unit of analysis
  3.2 Outcome taxonomy (operational definitions)
  3.3 Outcome prevalence
  3.4 Metrics and statistical analysis
4 Experimental Setup
  4.1 Models and inference configuration
  4.2 Detection protocol (no tools)
  4.3 Static-analysis configuration
  4.4 Tool-augmented detection protocol
  4.5 Iterative correction protocol
5 Results
  5.1 RQ1 Detection by hallucination type
  5.2 RQ2 Static tools as detectors
  5.3 RQ3 Effect of tool feedback on detection
  5.4 RQ4 Correction under the iterative cycle
6 Discussion                  <-- NOVO, obrigatório
7 Threats to Validity
8 Conclusion
Back matter: Data Availability / Competing Interests / Funding / Author Contributions
Appendix A Generation profile        Appendix B Specialized detectors (exploratory)
```

---

## 4. Cortes: o que sai do corpo principal

### 4.1 Remover do corpo (treinamento / fine-tuning)

| Item | Localização | Destino |
|---|---|---|
| Subseção inteira "Specialized Detector Training" (Knowledge Distillation, Dataset Partition, hipertunagem) | `4_experimental_setup.tex:54-118` | Apêndice B (resumido a ~250 palavras) |
| `tab:training_params` (hiperparâmetros Optuna) | `4_experimental_setup.tex:98-118` | Apêndice B ou remover |
| `tab:dataset_split` (partição 65/15/20 do dataset de rationales) | `4_experimental_setup.tex:67-96` | Apêndice B; a partição ainda precisa ser mencionada em 1 frase na Metodologia porque define o conjunto de teste usado por RQ1/RQ2 |
| Subseção "Specialized Error Detectors" | `3_methodology.tex:111-116` | Apêndice B |
| RQ3 inteira (`tab:rq3_specialization` + 321 palavras) | `5_3_rq3.tex:1-46` | Apêndice B |
| Frase de motivação de rationale com `hsieh-etal-2023-distilling` | `3_methodology.tex:114` | Apêndice B (a ablação `label-only` **não foi executada** — nenhum ganho de rationale pode ser reivindicado) |
| Parágrafo de justificativa de quantização 4-bit | `4_experimental_setup.tex:36` | 1 frase em §4.1 |

**Consequência obrigatória:** o abstract atual vende "specialized training substantially improves hallucination detection ... gains 32.0 percentage points" (`main.tex:52`) como achado principal. Com o corte, essa frase sai do abstract e das conclusões; sobra no Apêndice B como resultado exploratório.

### 4.2 Relocar (não apagar)

| Item | De | Para |
|---|---|---|
| `fig:rq1_generation` + 207 palavras de RQ1 | `5_1_rq1.tex:19-30, 264-266` | §3.3 Outcome prevalence (2 parágrafos) |
| `tab:rq2_detection` | `5_1_rq1.tex:32-261` | `5_2` → nova RQ1 |
| RQ7 inteira (328 palavras, 0 floats) | `5_7_rq7.tex:1-11` | Dissolvida: §6 Discussion + coluna de grupo nas tabelas |
| 78 pares de McNemar | `rq1_pairwise_mcnemar.csv` | Tabela de apêndice |
| `tab:models` com 10 famílias SLM + 2 LLM | `4_experimental_setup.tex:7-40` | Mantém, mas converter os `\shortstack` de `\citep` em notas de rodapé (hoje a tabela é ilegível e cita dentro de célula) |

### 4.3 Crescer (hoje subdimensionado para periódico)

| Seção | Palavras | Alvo | Motivo |
|---|---|---|---|
| Related Work | 447 | 1.200–1.500 | 5% do texto; um periódico espera posicionamento, não 4 parágrafos |
| RQ4 (ferramentas) | 181 | ~700 | é a RQ que dá a baseline determinística de toda a comparação |
| Discussion | **0** | ~900 | seção inexistente; sem ela o artigo não tem interpretação, só narração de tabelas |

### 4.4 Correções pontuais obrigatórias (bloqueantes de submissão)

| Defeito | Local | Efeito |
|---|---|---|
| Citação vazia: `"compared to the study by , because"` | `5_7_rq7.tex:5` | frase quebrada, visível ao revisor |
| `emph{Correct}` e `emph{Syntax Error}` sem backslash | `5_3_rq3.tex:44` e `:46` | imprime "emphCorrect" literalmente |
| Frase truncada: termina em `"...As the"` e a linha seguinte começa outra ideia | `4_experimental_setup.tex:60-61` | parágrafo corrompido |
| Comentário em português no fonte | `3_methodology.tex:104` (`% Preciso melhorar...`) | vaza em revisão de fonte |
| `"Table ~\ref{}"` / `"Figure ~\ref{}"` com espaço antes do `~` | `5_1:26`, `5_2:22`, `5_4:3`, `5_5:43`, `4_setup:5`, `:124`, `:196` | espaçamento errado + quebra de linha |
| "template" usado onde se quer dizer *oracle*: "serving as an exact verification template", "it is not a real template" | `4_experimental_setup.tex:122, 124` | erro de tradução, confunde o leitor |
| `Runtime Error` vs `Execution Error` para a mesma classe | `3_methodology.tex:76-80` (Runtime) vs `2_related_work.tex:5` e `6_threats.tex:7` (Execution) | terminologia instável |
| `hu2022lora` e `dettmers2023qlora` **no .bib mas não citados**, embora QLoRA/LoRA seja descrito em `4_experimental_setup.tex:94` | — | método sem citação (só relevante se o Apêndice B ficar) |

---

## 5. Checagem de citações

`uv run scripts/check_article_references.py` → **exit 0**

```
Checked 14 TeX files, 62 citation uses, and 38 BibTeX entries:
0 missing citation(s), 7 unused entry/entries, 0 error(s), 7 warning(s).
```

- **Chaves citadas sem entrada no .bib: nenhuma.** ✅
- **Entradas não citadas (7):** `ludan-etal-2023-explanation` (refs.bib:25), `le2022coderl` (:121), `madaan2023selfrefine` (:134), `shinn2023reflexion` (:147), `chen2024selfdebug` (:160), `hu2022lora` (:316), `dettmers2023qlora` (:324).

Leitura crítica: as cinco primeiras (`selfrefine`, `reflexion`, `selfdebug`, `coderl`, `explanation`) são exatamente a literatura de **autocorreção/feedback** — que é o tema da special collection e o objeto da nova RQ4. O `refs.bib` já tem a base bibliográfica da correção, ela simplesmente não é usada no texto. Isso é uma oportunidade, não só um warning: a nova RQ4 deve citá-las.

Distribuição das 31 chaves únicas: **100% concentradas em intro/related/methodology/setup**. As sete seções de RQ, Threats e Conclusion têm **zero citações** — nenhuma comparação com a literatura nos resultados, o que um revisor de periódico cobra explicitamente.

---

## 6. Gates de qualidade

### 6.1 Compilação — **NÃO EXECUTÁVEL nesta máquina**

```
latexmk: NOT FOUND    chktex: NOT FOUND    lacheck: NOT FOUND
biber:   NOT FOUND    bibtex: NOT FOUND    xelatex: NOT FOUND    pdflatex: NOT FOUND
```

Não há TeX Live nem MacTeX instalados (`dpkg -l | grep -c texlive` → 0). **O projeto não pode ser compilado neste host.** Consequências:

- `article/main.pdf` (289,7 KB, 15 set) e `main.bbl`/`main.blg` (15 set) são artefatos de uma máquina anterior; não é possível revalidá-los aqui.
- `latexmkrc` exige XeLaTeX (`$pdf_mode = 5`) e BibTeX (`$bibtex_use = 1`, `$halt_on_error = 1`). Migrar para `sn-jnl` **exige** uma máquina com TeX Live ≥ 2023 (o `sn-jnl.cls` usa `expl3`/`xparse` modernos).
- `chktex`/`lacheck` não rodaram: a varredura de defeitos em §4.4 foi feita por regex sobre os `.tex`, não por linter de LaTeX.
- **Recomendação:** instalar TeX Live na máquina com SSD/GPU antes de qualquer reescrita, senão a migração de classe fica às cegas.

### 6.2 Checker estrutural oficial — **executado**

`sqj_check.py --tex article/main.tex` → `NOT READY | PASS 12 · FAIL 4 · WARN 1 · UNVERIFIED 7` (§2.1). Este é o gate mais informativo disponível hoje e não depende de LaTeX.

### 6.3 Checagem de referências — **executada e limpa**

§5. 0 chaves órfãs, 7 entradas não citadas.

### 6.4 Integridade de artefatos — **executada**

| Artefato | Linhas | Cobertura | Estado |
|---|---|---|---|
| `dataset_base.json` | 6.193 | 11 modelos × 563 tarefas | ✅ completo |
| `phase1_opencode_baselines/` | 1.126 | 2 modelos × 563 | ✅ completo |
| `evaluation_results.jsonl` | 74.626 | 20 condições de detecção × ~3.729 | ✅ completo |
| `phase5/static_analysis_results.jsonl` | 37.158 | 6 ferramentas × 6.193 | ✅ completo |
| `phase6/generation_with_tools.jsonl` | **1.126** | **2 modelos × 563** (DeepSeek, MiMo) | ⚠️ **só 2 de 13** |
| `phase7/classification_with_tools.jsonl` | **2.486** | **2 detectores × 1.243 amostras / 113 tarefas** | ⚠️ **só 2 detectores** |
| `artifacts/statistics/rq4_phase6_generation_comparisons.csv` | **2** | 2 modelos | ⚠️ confirma o limite |
| `artifacts/statistics/rq4_phase7_detection_comparisons.csv` | **16** | 2 modelos × 8 métricas | ⚠️ confirma o limite |

**A assimetria é o achado operacional mais importante desta auditoria:** as RQs 5 e 6 atuais afirmam, respectivamente, "18 configurações SLM (4.266 julgados)" (`5_5_rq5.tex:52`) e 11 SLMs + 2 LLMs com média de +3,79% (`5_6_rq6.tex:122`), mas os artefatos locais cobrem **2 condições cada**. O `statistical_audit.md` já registrava "missing raw local Phase-6/Phase-7 artifacts are explicitly blocked"; a checagem de arquivos mostra que os arquivos existem, mas **foram gerados apenas para os 2 modelos hospedados**.

---

## 7. Riscos de reprovação (top 10, ordenados por probabilidade)

**1. Formato não conformante + impossibilidade de compilar (desk-reject técnico).**
`main.tex:7` usa `sbc2019`; o checker oficial retorna FAIL em J05; não existe `sn-jnl.cls` em lugar nenhum da máquina; não existe toolchain LaTeX para validar a migração. Um manuscrito que chega em classe de outro periódico, com `\jid{JSERD}` (`main.tex:32`) impresso na primeira página, é rejeitado administrativamente antes de qualquer leitura científica.

**2. Abstract 44% acima do teto e ausência das quatro declarações obrigatórias.**
360 palavras contra 150–250 (`main.tex:49-55`); J07length, J12 e J13 todos FAIL. Faltam Data Availability, Competing Interests, Funding, Author Contributions e Ethics — nenhuma ocorrência em nenhum `.tex`. Springer bloqueia a submissão no portal, e o editor-assistente registra não conformidade.

**3. O resultado central de detecção é indistinguível de um preditor constante.**
No conjunto de teste (3.729 linhas julgadas por detector): `correct` 2.700 (72,41%), `functional` 816 (21,88%), `runtime` 237 (6,35%), `syntax` 51 (1,37%). Um detector que responde sempre "Correct" obtém **72,41% de exact-set accuracy**. A tabela `tab:rq2_detection` reporta Acc 73,1 (Muse Glimmer) e 72,4 (Gemma 4 31B) — ou seja, **+0,7 p.p. e 0,0 p.p.** sobre o preditor trivial. O texto (`5_2_rq2.tex:4-6`) apresenta esses números como desempenho, sem Prevalence, sem balanced accuracy, sem FPR e sem Precision por classe. Qualquer revisor de periódico com formação em medição levanta isso na primeira leitura. **Este é o risco que exige correção científica, não editorial.**

**4. RQ6 (correção) reporta 11 SLMs que não têm artefato.**
`tab:rq6_generation_delta` (`5_6_rq6.tex:3-120`) lista SLMs e LLMs com `Avg Cyc` e deltas; a prosa fala em "6 modelos superiores e 5 inferiores" e média de +3,79% (`:122`). O artefato `phase6/generation_with_tools.jsonl` tem 1.126 linhas = **apenas DeepSeek e MiMo**, e `rq4_phase6_generation_comparisons.csv` tem **2 linhas**. Metade do texto de RQ6 não pode ser reproduzida a partir do repositório. É exatamente o tipo de achado que, numa revisão de periódico com pedido de dados, vira rejeição por integridade.

**5. RQ5 (feedback na detecção) tem três problemas simultâneos: cobertura, denominador e direção do efeito.**
(a) O texto afirma "18 configurações SLM, 4.266 julgados" (`5_5_rq5.tex:52`); o artefato tem 2.486 linhas de 2 detectores. (b) O denominador de ferramenta não bate com o de modelo: `tab:rq4_tools` usa **7/79** casos de Runtime no teste (`5_4_rq4.tex:14-16`), enquanto os detectores são avaliados sobre **237** casos de Runtime na mesma partição — as duas colunas de "Runtime Recall" do artigo não são comparáveis. (c) O efeito verificado **contradiz** a narrativa otimista: com feedback, DeepSeek vai de 15,2% para 10,1% de Runtime Recall (−5,1 p.p., IC95 [−11,3; −1,0]) e MiMo de 20,3% para 8,9% (−11,4 p.p., IC95 [−23,1; −2,7]); a acurácia do MiMo **cai** −4,6 p.p. (IC95 [−8,0; −1,3]). O ganho de Macro-F1 (+13,4 e +8,0) vem de Precision e de Syntax, não de Runtime. A frase de `5_5_rq5.tex:56` ("progression occurred in only 2 cases") subestima o problema: a regressão de Runtime é estatisticamente significativa nos dois modelos.

**6. A alegação "SLMs detectam mais erros que o Pyright" não se sustenta com precisão.**
`5_4_rq4.tex:22` afirma "the models' analyses were superior to those of static tools"; `5_7_rq7.tex:7` repete ("even if their detection may be superior to that of static tools"). No conjunto comparável, o Pyright emite 7 verdadeiros e **20 falsos positivos** de Runtime, e **nenhum SLM é significativamente melhor que ele após correção de Holm**. A comparação é feita só por Recall — o que premia o detector que mais alerta. Como a RQ4 atual é a que carrega a comparação com engenharia de software, e essa comparação está invertida, o revisor tem um alvo fácil.

**7. Estatística de RQ7 sem família de multiplicidade declarada.**
`5_7_rq7.tex:5` reporta McNemar bicaudal com "significance threshold of p<0.05" e conclui que "only four models showed statistically inferior performance". O artefato `rq1_pairwise_mcnemar.csv` contém **78 pares** (13 modelos) com coluna `family` e correção de Holm. Sob a família estrita de 88 testes, **apenas Muse Glimmer** mantém superioridade sobre as duas baselines hospedadas. Reportar p bruto como se fosse confirmatório é erro estatístico reincidente em três parágrafos de RQ7.

**8. Defeitos de texto que sinalizam manuscrito não revisado.**
Citação vazia em `5_7_rq7.tex:5` ("the study by , because"); `emph{...}` sem backslash em `5_3_rq3.tex:44,46`; frase truncada em `4_experimental_setup.tex:60`; comentário em português em `3_methodology.tex:104`; "template" onde se quer dizer *oracle* em `4_experimental_setup.tex:122,124`; `Runtime Error` vs `Execution Error` para a mesma classe (`3_methodology.tex:76` vs `2_related_work.tex:5`). Isoladamente são triviais; em conjunto produzem a impressão de rascunho e reduzem a confiança do revisor em todos os números.

**9. Ausência total de proveniência e disponibilidade de dados/código.**
Nenhuma menção a repositório, `artifacts/`, `data/results/`, hash de commit, versão do EvalPlus, `pyrightconfig.json` ou sanitizador em nenhum dos 14 `.tex`. Como toda a contribuição depende de rótulos derivados de execução, "execution-based labels" sem artefato auditável é indemonstrável. `PROTOCOL_REEXECUCAO.md:76-83` lista 8 critérios de aceitação que a submissão precisa declarar; nenhum está no texto. O `artifacts/manifest.md` existe no repositório e não é citado.

**10. Desequilíbrio estrutural de periódico.**
Related Work com 447 palavras (5% do texto) e **Discussion inexistente** (`main.tex:62-77` salta de RQ7 para Threats); Results somam 26% da prosa; 7 RQs (WARN P_RQ) para um artigo que tem evidência para 4. Um manuscrito de conferência adaptado às pressas é reconhecível por esse perfil, e o parecer tende a ser "não é um artigo de periódico".

**Riscos secundários (fora do top 10, mas registrar):** `tab:models` cita dentro de células com `\shortstack` (`4_experimental_setup.tex:17-30`); `article/overleaf/` divergiu do working tree (figura `confusion_matrices.pdf` viva só lá); a contagem de modelos nunca é declarada de forma consistente (10 SLMs + 2 LLMs em `4_experimental_setup.tex:5`, 18 configurações em `5_5_rq5.tex:52`, 13 condições em `rq1_model_estimates.csv`); o `AGENTS.md` afirma que o template `sn-jnl` está em `~/HalluCodeDetection_metodologia/sqj_template/`, o que **não é verdade neste host**.

---

## 8. Sequência de execução sugerida

| # | Ação | Bloqueia | Depende de |
|---|---|---|---|
| 1 | Instalar TeX Live (XeLaTeX + BibTeX) e obter `sn-jnl.cls` + `sn-*.bst` de Springer | tudo | — |
| 2 | Migrar a classe (§2.3) e compilar em branco com o corpo atual, só para provar que compila | 3–8 | 1 |
| 3 | Recomputar as métricas de RQ1 nova (Precision/F1 por classe, prevalência, baseline, `INVALID_DETECTOR_OUTPUT`) | RQ1 | — |
| 4 | Unificar denominadores de RQ2 nova (79 vs 237) e calcular TP/FP/FN/TN das ferramentas | RQ2 | 3 |
| 5 | Reexecutar Phase 7 para os SLMs **ou** reduzir RQ3 nova às 2 condições persistidas | RQ3 | — |
| 6 | Adicionar controle *iteration-only* em Phase 6 **ou** rebaixar RQ4 nova a descritiva | RQ4 | — |
| 7 | Escrever Related Work (1.200–1.500 palavras, usando `selfrefine`/`reflexion`/`selfdebug` já no .bib) e Discussion | 8 | 3–6 |
| 8 | Reescrever o abstract para 150–250 palavras com os números novos | submissão | 3–7 |
| 9 | Adicionar as quatro declarações + ORCID/afiliação/e-mail | submissão | 8 |
| 10 | Rodar `sqj_check.py` até `FAIL 0` e compilar o PDF final | submissão | 1–9 |

**Nota de escopo:** o passo 5 é o único que exige GPU + SSD (`/mnt/ssd` está montado nesta máquina, mas o Phase 7 dos SLMs não foi persistido). Se não houver orçamento para reexecutar, a alternativa honesta é reduzir RQ3 nova a dois modelos e declarar a limitação — nunca manter as 18 configurações sem artefato.

---

## Anexo — números verificados usados neste relatório

**Prevalência no conjunto de teste** (`evaluation_results.jsonl`, partição de 113 tarefas, 3.729 linhas por detector):

| Rótulo | n | % |
|---|---|---|
| correct (apenas) | 2.700 | 72,41 |
| functional (apenas) | 741 | 19,87 |
| runtime (apenas) | 162 | 4,34 |
| functional + runtime | 75 | 2,01 |
| syntax | 51 | 1,37 |
| **Functional (total)** | 816 | 21,88 |
| **Runtime (total)** | 237 | 6,35 |

**Phase 7 — efeito do feedback (2 detectores, 1.243 amostras, 113 tarefas):**

| Modelo | Métrica | sem tools | com tools | Δ | IC95 |
|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | accuracy | 75,54 | 76,43 | +0,88 | [−0,56; +2,33] |
| DeepSeek V4.1 Flash | macro-F1 | 51,01 | 64,37 | **+13,36** | [+7,97; +19,25] |
| DeepSeek V4.1 Flash | runtime recall | 15,19 | 10,13 | **−5,06** | [−11,29; −1,01] |
| DeepSeek V4.1 Flash | syntax recall | 35,29 | 100,00 | +64,71 | [+42,11; +86,67] |
| MiMo V2.5 | accuracy | 51,81 | 47,22 | **−4,59** | [−8,05; −1,29] |
| MiMo V2.5 | macro-F1 | 39,38 | 47,35 | +7,97 | [+3,31; +12,69] |
| MiMo V2.5 | runtime recall | 20,25 | 8,86 | **−11,39** | [−23,08; −2,70] |
| MiMo V2.5 | correct recall | 47,67 | 37,44 | **−10,22** | [−13,86; −6,87] |

**Phase 6 — correção pelo ciclo (2 modelos, 563 tarefas):**

| Modelo | Correct fase 1 | Correct fase 6 | Δ (p.p.) | IC95 | tasks só fase 1 | tasks só fase 6 |
|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash | 73,36 | 80,64 | +7,28 | [+4,62; +10,12] | 13 | 54 |
| MiMo V2.5 | 73,36 | 79,93 | +6,57 | [+3,91; +9,24] | 11 | 48 |

**Ferramentas estáticas** (`tab:rq4_tools`, `5_4_rq4.tex:14-16`): `compile` 17/17 (100%) no teste e 90/90 (100%) global para Syntax; `Pyright` **7/79 (8,9%)** no teste e 45/408 (11,0%) global para Runtime. Denominadores de Runtime divergem dos 237 usados pelos detectores — correção obrigatória na RQ2 nova.
