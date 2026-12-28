# Methods

## Search

The source is [OpenAlex](https://openalex.org), for papers published in 2018–2025. The papers come from three searches, named in the `source_search` column. A paper found by more than one is listed under the first.

| `source_search` | Looked for | Papers |
|---|---|---|
| `original dataset` | Journal articles with an AI term and a heart term in the title or abstract | 25,557 |
| `wider search` | Journal articles and conference papers with a heart term in the title, and an AI term in the title or abstract, using longer lists of terms | 20,412 |
| `original search, conference papers` | The original terms, for conference papers | 3,175 |

The original terms were:

```text
("artificial intelligence" OR "machine learning" OR "deep learning" OR "neural network")
AND
(cardiovascular OR cardiac OR "heart failure" OR "coronary artery" OR "atrial fibrillation"
 OR echocardiography OR echocardiogram OR electrocardiogram OR ECG)
```

The longer lists are at the top of [`scripts/01_search.py`](scripts/01_search.py).

## Exclusions

Papers were removed when the title suggested a review, protocol, editorial, correction or animal study, when they were only about stroke, when no authors were listed, or when the title repeated one already kept. These rules read titles only, so some reviews and off-topic papers remain.

## Coverage

The dataset was tested against 3,310 cardiovascular AI papers cited by 228 published reviews. It contains 98% of them. If papers that use only vague terms such as "algorithm" are also counted, coverage is 94%.

## Countries and income groups

- A paper's countries are where its authors work, as matched by OpenAlex.
- Income groups are the World Bank's current ones, applied to all years.
- China is an LMIC, but is shown separately because its size can hide the pattern in other LMICs.

## Cleaning

- Extra spaces and web codes in venue names were removed, and three titles that held other text were shortened.
- Every ID and DOI was checked to be unique, and OpenAlex marked none of the papers as retracted on 28 December 2026.
- No paper was removed for being off topic, because that needs a hand check.

## Limits

- **Relevance is not checked by hand.** Do not treat every row as a cardiovascular AI study.
- **3,180 papers have no known author country**, and OpenAlex affiliations can be wrong or missing.
- **Author country is not nationality**, and it does not show where the patients came from.
- **Citations favour older papers.** Compare papers from the same year.

## Sources

| Source | Used for | Terms |
|---|---|---|
| [OpenAlex](https://openalex.org) | Papers, affiliations, citations | CC0 |
| [World Bank country and lending groups](https://datahelpdesk.worldbank.org/knowledgebase/articles/906519) | Income groups | CC BY 4.0 |
| [Natural Earth](https://www.naturalearthdata.com), through [world-atlas](https://github.com/topojson/world-atlas) | Map on the interactive page | Public domain |
