# AI-tool recommendation-seeking and visibility

**Do people ask chatbots which AI tool to use, which tools do the chatbots name, and does that follow what people search for on Google?**

This repository documents and reproduces the measurement approach and aggregate results of my MSc Marketing & Strategy dissertation (University of Warwick, Warwick Business School, 2026): *AI-Tool Recommendation-Seeking and Tool Visibility in Public Chatbot Conversations: A Longitudinal Comparison with Google Search Interest.*

It keeps two things apart that "AI recommendation" tends to blur: the **user-side request** for advice, and the **assistant-side visibility** of the tools it names in reply.

## Headline findings

Data: 2,039,141 eligible English exchanges from WildChat-4.8M (April 2023 to July 2025), with ShareChat as a separately analysed robustness source, compared with Google Trends for 19 tools.

| Question | Finding |
|---|---|
| How often do users seek tool recommendations? | 7.49 per 1,000 eligible exchanges: low and volatile. One two-month episode (May to June 2024) accounts for 34.6% of all identified requests. |
| Which tools get named? | Highly concentrated: the top 5 of 53 tools take 57.6% of 4,562 visibility events; OpenAI products 47.2%. |
| How often does a request produce a named tool? | Only 24.4% of recommendation-seeking exchanges. |
| Does visibility follow search interest? | Weakly and unevenly: median same-month correlation 0.19; one tool above 0.5. Stronger for niche products (Canva, FLUX, Llama), absent or negative for category-defining names (ChatGPT, Claude, Perplexity). |

## The results at a glance

![Monthly prevalence of recommendation-seeking](results/figures/fig1_prevalence.png)

![Tool visibility concentration](results/figures/fig2_concentration.png)

![Chatbot visibility vs Google search interest](results/figures/fig3_visibility_vs_search.png)

![Intent mix over time](results/figures/fig4_intent_mix.png)

## What this means for marketers

- **Search data alone will not tell a brand where it stands in chatbot answers.** Correspondence between the two is weak, and near zero for category-defining names such as ChatGPT, so monitoring one does not stand in for monitoring the other.
- **Chatbot visibility is concentrated.** A handful of established tools receive most of it, so for a newer provider the practical question is displacing incumbents, not entering an open field.
- **The question is shifting towards comparison.** As a share of requests, comparison and discovery grew in 2025, so how a product is positioned against named rivals matters more than whether it is mentioned at all.
- **Visibility is an opportunity to be encountered.** The data does not show that anyone noticed or adopted a tool, so spending justified by assumed adoption would go beyond this evidence.

**What this does not show.** Visibility means a tool was surfaced to a user. It is not awareness, adoption or demand, and no chatbot user is linked to any searcher. The comparison with search is aggregate and descriptive, not causal.

## What is in this repository

| Path | Contents |
|---|---|
| `data/` | The archived aggregate workbook (monthly prevalence, tool-month panel, intent and task counts, Google Trends series). No raw prompts or responses. |
| `src/tool_dictionary.py` | The 59-entry canonical tool dictionary and the six contextual gates, ported from the dissertation appendix. |
| `src/tool_matcher.py` | Alias matching with gates, counting each tool once per exchange. |
| `src/reproduce_headline_results.py` | Recomputes the headline results from the workbook and checks them against the dissertation. |
| `src/make_figures.py` | Regenerates the four figures above from the workbook. |
| `results/reproduction_check.md` | Output of that check: 26 of 26 reported figures reproduced. |
| `results/within_tool_correlations.csv` | Per-tool Pearson, Spearman and lead/lag coefficients. |
| `results/figures/` | The four README figures. |
| `docs/method.md` | Method summary, definitions and reimplementation notes. |
| `tests/` | Tests for the dictionary matcher. |

## Run it

```bash
pip install -r requirements.txt
python src/reproduce_headline_results.py data/dissertation_validated_production_results_v01.xlsx
python src/make_figures.py data/dissertation_validated_production_results_v01.xlsx
python tests/test_tool_matcher.py
```

## Honest status of the code

The original extraction scripts (Python 3.9, standard library) from the dissertation run are no longer available. So this repository is **a reimplementation from the documented specification, not the original code.**

- **Reproduced:** every headline statistic, recomputed from the archived aggregates (see `results/reproduction_check.md`).
- **Ported:** the tool dictionary and contextual gates, transcribed from Appendix A. A few interpretation choices were needed and are listed in `docs/method.md`.
- **Not yet rebuilt:** the recommendation-seeking classifier (`conservative_regex_v2`) and the "presented as suitable" judgement for tool mentions. The dissertation describes their logic but not their exact rules. A new classifier, validated on a larger hand-labelled sample, is the next planned step. The original had a measured precision of 0.25, which is why absolute prevalence levels should be read as indicative only.

## Known limitations

Low classifier precision (so true prevalence is probably below 7.49 per 1,000), single-coder validation, one archived Google Trends pull, and corpora that are self-selected and OpenAI-heavy (WildChat) or self-selected by sharing (ShareChat). English-language exchanges only, ending July 2025.

## Data sources and licences

- WildChat-4.8M, Allen Institute for AI (ODC-BY).
- ShareChat, Yan et al. (2026) (CC BY-NC 4.0, so ShareChat-derived figures are for non-commercial use).
- Google Trends relative search interest, collected from the public Explore interface on 3 August 2026.

Code in this repository is released under the MIT licence.

## AI-use disclosure

Claude and Grammarly were used during the dissertation for proofreading, condensing my own text, interpreting R output and planning how to read large files. This repository's code was rebuilt with Claude's assistance from the dissertation's documented method, and every reported figure is checked against my archived results.
