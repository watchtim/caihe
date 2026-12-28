"""Build docs/index.html, the interactive page, from the data files. It is one file and loads nothing from other sites.

Usage: python scripts/03_build_page.py
"""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
REPO = 'https://github.com/watchtim/cardiovascular-ai-papers'
MIN_INTERNATIONAL = 20
CELLS = [('article', 0), ('article', 1), ('conference-paper', 0), ('conference-paper', 1)]  # order used by the page
LETTER = {'high_income': 'h', 'china': 'c', 'other_lmic': 'l'}


def read(name):
    return pd.read_csv(ROOT / 'data' / name, keep_default_na=False)


def main():
    papers, countries, pairs = read('papers.csv'), read('countries.csv'), read('country_pairs.csv')
    shapes = json.loads((ROOT / 'scripts/map_shapes.json').read_text())
    papers['late'] = (papers.year >= 2022).astype(int)
    papers['codes'] = papers.author_countries.str.split(';')
    papers['abroad'] = papers.codes.str.len() > 1
    long = papers[papers.author_countries != ''].explode('codes')
    n = long.groupby(['codes', 'type', 'late']).size()
    abroad = long[long.abroad].groupby(['codes', 'type', 'late']).size()
    count = lambda s, c: [int(s.get((c, t, p), 0)) for t, p in CELLS]

    shown = set(countries.country[countries.international_papers >= MIN_INTERNATIONAL])
    C = [dict(id=r.country, name=r.name, g=LETTER[r.group], n=count(n, r.country), i=count(abroad, r.country),
              **({'at': shapes['centers'][r.country]} if r.country in shown else {})) for r in countries.itertuples(index=False)]
    P = [[r.country_a, r.country_b, [r.journal_2018_2021, r.journal_2022_2025, r.conference_2018_2021, r.conference_2022_2025]]
         for r in pairs.itertuples() if r.country_a in shown and r.country_b in shown]

    kind = papers.team.where(papers.team != 'lmic_only', papers.has_other_lmic_author.map({True: 'other', False: 'china'}))
    order = ['high_income_only', 'other', 'china', 'mixed', 'unknown']
    Y = pd.crosstab(papers.year, kind).reindex(columns=order, fill_value=0)
    years = [[int(y), *map(int, row)] for y, row in zip(Y.index, Y.values)]

    data = json.dumps(dict(countries=C, pairs=P, years=years, land=shapes['land']), ensure_ascii=False, separators=(',', ':'))
    page = (ROOT / 'scripts/page_template.html').read_text(encoding='utf-8')
    for key, value in dict(DATA=data.replace('</', '<\\/'), TOTAL=f'{len(papers):,}', NODES=str(len(shown)), REPO=REPO,
                           UNKNOWN=f"{(papers.team == 'unknown').sum():,}").items():
        page = page.replace(f'__{key}__', value)
    (ROOT / 'docs').mkdir(exist_ok=True)
    (ROOT / 'docs/index.html').write_text(page, encoding='utf-8')
    print(f'docs/index.html: {len(page) / 1e6:.1f} MB, {len(shown)} countries, {len(P):,} links')


if __name__ == '__main__':
    main()
