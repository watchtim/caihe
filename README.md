# Cardiovascular AI papers by country, 2018–2025

An open list of **49,144 papers** on artificial intelligence in cardiovascular medicine, with the countries where their authors work, and an interactive page showing which countries work together.

## [▶ Open the interactive map](https://watchtim.github.io/caihe/)

Pick a country to see its partners, switch between the network and the world map, and filter by paper type and period. The picture below is a still image that opens the same page.

[![World map of country collaboration in cardiovascular AI papers](docs/preview.png)](https://watchtim.github.io/caihe/)

> **Preliminary.** Papers were found by keyword and have not been checked by hand, so some are off topic. A hand check of a sample is planned, and a later version will report the result.

## Files

| File | Rows | One row is |
|---|---|---|
| [`data/papers.csv`](data/papers.csv) | 49,144 | a paper |
| [`data/countries.csv`](data/countries.csv) | 169 | a country with at least one paper |
| [`data/country_pairs.csv`](data/country_pairs.csv) | 2,578 | two countries that share at least one paper |
| [`data/institutions.csv`](data/institutions.csv) | 4,653 | an institution with at least 5 papers |
| [`data/country_groups.csv`](data/country_groups.csv) | 227 | a country and its World Bank income group |

Every column is explained in [DATA_DICTIONARY.md](DATA_DICTIONARY.md). The search, the exclusions and the limits are in [METHODS.md](METHODS.md).

## Loading the data

```python
import pandas as pd

papers = pd.read_csv("data/papers.csv", keep_default_na=False)
countries = pd.read_csv("data/countries.csv", keep_default_na=False)
```

Keep `keep_default_na=False`. Without it, pandas reads `NA`, the code for Namibia, as a missing value.

In Excel, import `papers.csv` with **Data > From Text/CSV** and choose UTF-8, so that accented letters display correctly.

## What is in the data

| Author team | Papers |
|---|---|
| High-income countries only | 18,945 |
| Low- and middle-income countries (LMICs) only, including China | 21,369 |
| Both | 5,650 |
| Author country unknown | 3,180 |

There are 33,864 journal articles and 15,280 conference papers.

## What is not included

- **Abstracts and full texts**, because many publishers do not allow them to be shared again. Use the DOI or OpenAlex ID to find them.
- **Author names and ORCIDs**, because they are personal data and are not needed here. OpenAlex lists them under each paper's ID.

## Rebuilding the files

```bash
pip install -r requirements.txt
python scripts/01_search.py       # repeats the search for the added papers and compares it with papers.csv
python scripts/02_build_data.py   # downloads the records and builds the data files
python scripts/03_build_page.py   # builds index.html
python scripts/check_data.py      # checks that the files agree with each other
```

OpenAlex changes every day, so a new download gives slightly different numbers. The files here were built on 28 December 2026.

## Citation and licence

Use the **Cite this repository** button on GitHub, or [CITATION.cff](CITATION.cff). Please also cite OpenAlex:

> Priem, J., Piwowar, H., & Orr, R. (2022). *OpenAlex: A fully-open index of scholarly works, authors, venues, institutions, and concepts*. arXiv. https://doi.org/10.48550/arXiv.2205.01833

- **Data:** [CC BY 4.0](LICENSE-DATA.md). The records come from OpenAlex, which releases them under CC0.
- **Code:** [MIT](LICENSE).

## Author

Watcharapong Timklaypachara, Faculty of Medicine Ramathibodi Hospital, Mahidol University, Thailand

Found a mistake or an off-topic paper? Please open an issue with the paper's `id`.
