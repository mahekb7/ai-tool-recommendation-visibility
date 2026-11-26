# Method summary and reimplementation notes

## Definitions
- **Recommendation-seeking exchange:** a user-authored request to identify, compare, evaluate, select or switch an AI tool for a task.
- **Tool visibility:** the assistant presents a named tool as suitable or conditionally suitable in such an exchange, counted at most once per exchange.
- **Relative search interest:** the Google Trends 0 to 100 index, collected per query with no shared anchor, so levels are never compared across tools.

## Pipeline (as documented in the dissertation)
1. Parse conversations into user-assistant exchanges; keep English exchanges dated April 2023 to July 2025 (the denominator for all prevalence measures).
2. High-recall candidate pool from six independent rules (589,107 candidates across both corpora).
3. Conservative classifier keeps only exchanges seeking advice about selecting an AI tool, excluding prompt templates, role-play instructions, plain task requests and factual questions.
4. Scan assistant replies with the canonical dictionary (59 tools, six contextual gates) and keep tools presented as suitable.
5. Aggregate to the tool-month panel, normalised per 1,000 eligible exchanges.
6. Compare each tool's monthly visibility with its own Google Trends series (same-month Pearson and Spearman, plus one-month leads in each direction on 27 pairs). No significance tests, no pooling across tools.

Three WildChat populations are kept apart: all-eligible (main), human-likely (excludes repeated prompt-template prefixes) and templated (exactly those exchanges).

## Reimplementation notes
1. **Dictionary patterns.** Transcribed from the printed appendix table. Literal dots (for example `gpt-3.5`, `copy.ai`, `flux.1`) are escaped; this is an interpretation of the table.
2. **Three tools had no id** (Make, Fireflies.ai, ResearchRabbit). They are given `make`, `fireflies_ai`, `researchrabbit`.
3. **Context window for gates.** The dissertation lists the required nearby context but not how near. The port uses 120 characters either side.
4. **GitHub Copilot.** The Microsoft Copilot pattern would also match "GitHub Copilot"; the port suppresses that overlap.
5. **Mentions, not visibility events.** `tool_matcher.py` finds mentions. Deciding whether a mention counts as "presented as suitable" (excluding background mentions, rejected options, tools already in use, advice against) is not yet implemented.

## Reproduction
`src/reproduce_headline_results.py` recomputes 26 reported figures from the workbook; all 26 match. The within-tool coefficients match Table 4.2 of the dissertation.
