"""Check that the data files are complete and agree with each other. Stops with an error at the first problem.

Usage: python scripts/check_data.py
"""
from itertools import combinations
from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / 'data'
read = lambda name: pd.read_csv(DATA / name, keep_default_na=False)


def check(name, ok):
    if not ok:
        raise SystemExit(f'FAILED: {name}')
    print('ok:', name)


papers, countries, pairs = read('papers.csv'), read('countries.csv'), read('country_pairs.csv')
institutions, groups = read('institutions.csv'), read('country_groups.csv').set_index('country')
dois, codes = papers.doi[papers.doi != ''].str.lower(), papers.author_countries.str.split(';')
known = papers.author_countries != ''

check('paper IDs are unique and well formed', papers.id.is_unique and papers.id.str.fullmatch(r'https://openalex\.org/W\d+').all())
check('DOIs are unique and well formed', dois.is_unique and dois.str.startswith('10.').all())
check('years are 2018 to 2025', papers.year.between(2018, 2025).all())
check('every paper has a title', (papers.title.str.strip() != '').all())
check('only the expected types and teams', set(papers.type) == {'article', 'conference-paper'}
      and set(papers.team) == {'high_income_only', 'lmic_only', 'mixed', 'unknown'})
check('team is unknown exactly when no country is known', ((papers.team == 'unknown') == ~known).all())


def team(cs):
    rich = {groups.income_group[c] == 'HIC' for c in cs}
    return 'mixed' if len(rich) == 2 else 'high_income_only' if rich == {True} else 'lmic_only'


check('team matches the author countries', (codes[known].map(team) == papers.team[known]).all())
count = codes[known].explode().value_counts()
check('country totals match the papers', count.to_dict() == dict(zip(countries.country, countries.papers)))
check('country totals split correctly', (countries.journal_articles + countries.conference_papers == countries.papers).all()
      and (countries.papers_2018_2021 + countries.papers_2022_2025 == countries.papers).all())
check('shares add up to 1', abs(countries.share_of_papers.sum() - 1) < 1e-3)
joint = pd.Series([p for cs in codes[known] for p in combinations(cs, 2)]).value_counts()
check('joint papers match the papers', joint.to_dict() == {(a, b): n for a, b, n in zip(pairs.country_a, pairs.country_b, pairs.joint_papers)})
check('institutions are unique', institutions.institution_id.is_unique and set(institutions.country) <= set(groups.index))
print(f'All checks passed: {len(papers):,} papers, {len(countries)} countries.')
