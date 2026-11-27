# Phase and cohort map

| Phase | What it actually does | Unit | Cohort sizes | Consumed by |
|---|---|---|---|---|
| Phase 1 local | one-shot generation, no review | task × model | 6,193 | RQ1/RQ2 corpora, RQ3 corpus identity |
| Phase 1 hosted | one-shot generation, API | task × model | 1,126 | hosted baseline; not the reported RQ1 table (that uses Phase 4) |
| Phase 2 | teacher rationale with labels | candidate × judge | 18,579 | Phase 3 training only |
| Phase 3 | QLoRA training, validation selection | trial | 21 trials | 4 specialized detectors |
| Phase 4 | single judgment, raw code, no tools | detector × candidate (3 calls) | 74,580 rows / 1,243 candidates | RQ1, RQ2, RQ3 before-arm |
| Phase 5 | compile/Pyright/etc. on candidate | tool × candidate | 37,158 rows / 6,193 | RQ3 static |
| Phase 6 direct | one generation + up to 5 check/review rounds, single agent | model × task | 6,193 attempted / 5,962 paired | RQ3 revision |
| Phase 6 agentic | developer/analyzer split, up to 5 rounds | model × task | 6,193 / 5,957 | RQ3 revision |
| Phase 6 hosted | direct code path on API models | model × task | 1,126 / 1,084 | RQ3 revision |
| Phase 7 | single judgment with tools, raw code | detector × candidate | 24,860 | RQ3 feedback after-arm |

## Key identity relations

- Phase 4 before-arm candidate = dataset_base code (T=1.0 corpus), raw, 1,243 candidates.
- Phase 7 after-arm candidate = same code, same 1,243, tool text added.
- Phase 5 static candidate = pre-fix normalized candidate (not raw).
- Phase 6 initial = `rounds[0].code` of the same run (fresh generation); final = `final_code` = last
  round code (100% of rows). Initial labels not stored; derived by E07.
- Phase 6 final labels = stored historical oracle. Initial labels = current oracle re-execution.
- The 21 tasks absent from the current cache were present at Phase 7 run time (Mbpp/249 rows exist).

## Interpretation boundaries

- Phase 6 direct is not Phase 1 one-shot.
- Phase 6 hosted is not a distinct protocol.
- `cycles` = number of stored tool-check rounds.
- Phase 4/7 are judgments, not independent programs; repeated calls are not replications.
