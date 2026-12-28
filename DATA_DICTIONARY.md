# Data dictionary

All files are CSV in UTF-8. Lists inside a cell are separated by `;`. Countries are two-letter ISO codes. An empty cell means that OpenAlex had no value.

**Country groups** (`group`, `group_a`, `group_b`): `high_income`, `china`, or `other_lmic` for every other low- or middle-income country.

## papers.csv

| Column | Meaning |
|---|---|
| `id` | OpenAlex ID, which also opens the paper's record in a browser |
| `doi` | DOI, without `https://doi.org/` |
| `pmid` | PubMed ID as recorded in OpenAlex. Empty does not prove that the paper is outside PubMed |
| `title` | Title. Three records held a whole abstract or list instead, and are cut at 500 characters |
| `year` | Publication year |
| `type` | `article` (journal article) or `conference-paper` |
| `venue` | Journal, proceedings or repository |
| `language` | Language code, detected by OpenAlex |
| `team` | `high_income_only`, `lmic_only` (includes China), `mixed`, or `unknown` |
| `author_countries` | All countries where the authors work |
| `first_author_countries`, `last_author_countries` | Countries of the first and last author. A single-author paper has no last author |
| `has_china_author` | At least one author works in China |
| `has_other_lmic_author` | At least one author works in an LMIC other than China |
| `n_authors` | Number of authors. OpenAlex stops at 100 in the records used here |
| `cited_by` | Citations in OpenAlex on 28 December 2026 |
| `n_references` | References that OpenAlex could match |
| `openalex_funder_record` | OpenAlex lists a funder. `False` does not mean the paper had no funding |
| `source_search` | The search that found the paper. See [METHODS.md](METHODS.md) |

## countries.csv

| Column | Meaning |
|---|---|
| `country`, `name` | ISO code and name |
| `income_group` | World Bank group: `HIC` high, `UMC` upper-middle, `LMC` lower-middle, `LIC` low |
| `group` | Country group, as above |
| `papers` | Papers with at least one author in the country. A paper counts once for each of its countries |
| `journal_articles`, `conference_papers` | The same count by type |
| `papers_2018_2021`, `papers_2022_2025` | The same count by period |
| `international_papers` | Those papers that also have an author in another country |
| `papers_fractional` | Papers when each paper counts as 1 in total, split equally among its authors with a known country |
| `share_of_papers` | `papers_fractional` divided by the total for all countries |

## country_pairs.csv

| Column | Meaning |
|---|---|
| `country_a`, `country_b`, `group_a`, `group_b` | The two countries, in alphabetical order of code, and their groups |
| `joint_papers` | Papers with at least one author in each country |
| `journal_2018_2021`, `journal_2022_2025`, `conference_2018_2021`, `conference_2022_2025` | The same count by type and period |

## institutions.csv

| Column | Meaning |
|---|---|
| `institution_id`, `name` | OpenAlex institution ID and name |
| `country`, `group` | Country and country group |
| `papers` | Papers with at least one author at the institution |

OpenAlex can list a hospital and its university separately, so one author may count for both.

## country_groups.csv

`country`, `name`, `income_group` and `group`, as in `countries.csv`, for all 227 countries and territories, including those without papers.
