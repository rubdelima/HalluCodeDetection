# W07 unified outline

**Final RQ3 shape:** four subsubsections, one cumulative argument.

1. **What static tools observe** (`sec:rq3-standalone`).
   Compilation tracks the recorded raw compile signal on the 17 composite
   Syntax candidates with no false positive; the label is 15 grammar, 1
   no-usable-code and 1 contract-recoverable. Pyright finds 7/79 Runtime
   (7/62 exceptions, 0/17 timeouts) with 20 false alerts. A fixed union adds
   one recall point and 6.3 false alerts per detector; conjunction loses
   coverage. Table 11.

2. **What feedback changes** (`sec:rq3-feedback`).
   Paired 24,835 valid pairs: 1,631 corrected, 1,896 regressed, mean -1.07 pp;
   alert recall +5.15 pp, 565 new/212 lost alerts and 1,639/831 false alarms.
   Heterogeneity -25.3 to +6.4 pp; qwen examples. Figure 4.

3. **When feedback helps or harms** (`sec:rq3-conditional`).
   The sign follows the alignment between static evidence and the reference:
   170/1 compile-Syntax; 49/8 Pyright-Runtime; 1/136 false Pyright; 9/83
   missing warning. Class-level match, not exception identification. Cases S1,
   S4, S2.

4. **Iterative revision and its limits** (`sec:rq3-iterative`).
   Direct/agentic/hosted cohorts, 542 tasks, +3.64/+6.51/+5.81 pp, model
   regressions, R1 and R3, no iteration-only control. Table 12. Bounded answer.
