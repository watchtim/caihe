"""Build the data files from OpenAlex records of the papers listed in data/papers.csv.

Downloads the records to raw/works.jsonl if that file does not exist, then writes data/papers.csv,
data/countries.csv, data/country_pairs.csv and data/institutions.csv. Author names, ORCIDs and abstracts are never saved.
Citation counts and corrected affiliations change in OpenAlex over time, so a new download gives slightly different files.

Usage: python scripts/02_build_data.py
"""
import html, itertools, json, os, re, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
DATA, RAW = ROOT / 'data', ROOT / 'raw/works.jsonl'
MIN_INSTITUTION_PAPERS = 5
MAX_TITLE = 500  # a few OpenAlex titles hold a whole abstract or reference list
# keep_default_na=False matters: "NA" is the code for Namibia, not a missing value.
GROUPS = pd.read_csv(DATA / 'country_groups.csv', keep_default_na=False).set_index('country')
GROUP = GROUPS.group.to_dict()
FIELDS = ('id,doi,title,publication_year,type,ids,primary_location,authorships,language,'
          'cited_by_count,referenced_works,funders')


def fetch(ids):
    params = {'filter': 'ids.openalex:' + '|'.join(ids), 'per_page': 100, 'select': FIELDS}
    if os.environ.get('OPENALEX_API_KEY'):
        params['api_key'] = os.environ['OPENALEX_API_KEY']
    for attempt in range(8):
        try:
            r = requests.get('https://api.openalex.org/works', params=params, timeout=90)
            if r.status_code == 200:
                return [slim(w) for w in r.json()['results']]
        except requests.RequestException:
            pass
        time.sleep(2 ** attempt)
    raise SystemExit('OpenAlex did not answer. Try again later, or set OPENALEX_API_KEY.')


def slim(w):
    """Keep only what the data files need, so that no author name is stored."""
    loc = w['primary_location'] or {}
    return dict(id=w['id'], doi=w['doi'], pmid=(w['ids'] or {}).get('pmid'), title=w['title'], year=w['publication_year'],
                type=w['type'], venue=(loc.get('source') or {}).get('display_name') or loc.get('raw_source_name'),
                language=w['language'], cited_by=w['cited_by_count'], n_references=len(w['referenced_works']),
                funder=bool(w['funders']),
                authors=[dict(position=a['author_position'], countries=a.get('countries') or [],
                              institutions=[(i['id'], i['display_name'], i.get('country_code')) for i in a.get('institutions') or []])
                         for a in w['authorships']])


def tidy(text):
    """Turn HTML codes such as &amp; into characters and remove extra spaces."""
    return re.sub(r'\s+', ' ', html.unescape(html.unescape(text or ''))).strip()


def short(title):
    return title if len(title) <= MAX_TITLE else title[:MAX_TITLE].rstrip() + ' …'


def codes(authors):
    return sorted({c for a in authors for c in a['countries'] if c in GROUP})


def team(countries):
    groups = {GROUP[c] for c in countries}
    if not groups:
        return 'unknown'
    if groups == {'high_income'}:
        return 'high_income_only'
    return 'mixed' if 'high_income' in groups else 'lmic_only'


def save(df, name):
    df.to_csv(DATA / name, index=False, encoding='utf-8', lineterminator='\n')
    print(f'{name}: {len(df):,} rows')


def main():
    listed = pd.read_csv(DATA / 'papers.csv', keep_default_na=False)
    if not RAW.exists():
        RAW.parent.mkdir(exist_ok=True)
        ids = [i.split('/')[-1] for i in listed.id]
        with ThreadPoolExecutor(4) as pool, open(RAW, 'w', encoding='utf-8') as f:
            for batch in pool.map(fetch, [ids[i:i + 100] for i in range(0, len(ids), 100)]):
                f.writelines(json.dumps(w) + '\n' for w in batch)
    works = {w['id']: w for w in map(json.loads, open(RAW, encoding='utf-8'))}
    missing = [i for i in listed.id if i not in works]
    if missing:
        print(f'{len(missing)} papers are no longer in OpenAlex and are left out')

    papers, pairs, weight, stats, inst = [], {}, {}, {}, {}
    for pid, source in zip(listed.id, listed.source_search):
        if pid not in works:
            continue
        w = works[pid]
        a, cs = w['authors'], codes(w['authors'])
        by = {p: codes([x for x in a if x['position'] == p]) for p in ('first', 'last')}
        papers.append(dict(
            id=pid, doi=(w['doi'] or '').replace('https://doi.org/', ''), pmid=(w['pmid'] or '').rstrip('/').split('/')[-1],
            title=short(tidy(w['title'])), year=w['year'], type=w['type'], venue=tidy(w['venue']), language=w['language'] or '',
            team=team(cs), author_countries=';'.join(cs), first_author_countries=';'.join(by['first']),
            last_author_countries=';'.join(by['last']), has_china_author='CN' in cs,
            has_other_lmic_author=any(GROUP[c] == 'other_lmic' for c in cs), n_authors=len(a), cited_by=w['cited_by'],
            n_references=w['n_references'], openalex_funder_record=w['funder'], source_search=source))
        conf, late = w['type'] == 'conference-paper', w['year'] >= 2022
        for c in cs:
            s = stats.setdefault(c, dict(papers=0, journal_articles=0, conference_papers=0, papers_2018_2021=0,
                                         papers_2022_2025=0, international_papers=0))
            s['papers'] += 1
            s['conference_papers' if conf else 'journal_articles'] += 1
            s['papers_2022_2025' if late else 'papers_2018_2021'] += 1
            s['international_papers'] += len(cs) > 1
        placed = [[c for c in x['countries'] if c in GROUP] for x in a]
        placed = [set(x) for x in placed if x]
        for x in placed:
            for c in x:
                weight[c] = weight.get(c, 0) + 1 / len(placed) / len(x)
        for p in itertools.combinations(cs, 2):
            r = pairs.setdefault(p, dict(joint_papers=0, journal_2018_2021=0, journal_2022_2025=0,
                                         conference_2018_2021=0, conference_2022_2025=0))
            r['joint_papers'] += 1
            r[('conference' if conf else 'journal') + ('_2022_2025' if late else '_2018_2021')] += 1
        for i, name, c in {tuple(i) for x in a for i in x['institutions']}:
            if c in GROUP:
                r = inst.setdefault(i, dict(name=tidy(name), country=c, group=GROUP[c], papers=0))
                r['papers'] += 1

    save(pd.DataFrame(papers), 'papers.csv')
    total = sum(weight.values())
    C = pd.DataFrame([dict(country=c, name=GROUPS['name'][c], income_group=GROUPS.income_group[c], group=GROUP[c], **s,
                           papers_fractional=round(weight[c], 3), share_of_papers=round(weight[c] / total, 6))
                      for c, s in stats.items()])
    save(C.sort_values(['papers', 'country'], ascending=[False, True]), 'countries.csv')
    P = pd.DataFrame([dict(country_a=a, country_b=b, group_a=GROUP[a], group_b=GROUP[b], **r) for (a, b), r in pairs.items()])
    save(P.sort_values(['joint_papers', 'country_a', 'country_b'], ascending=[False, True, True]), 'country_pairs.csv')
    J = pd.DataFrame([dict(institution_id=i, **r) for i, r in inst.items()])
    save(J[J.papers >= MIN_INSTITUTION_PAPERS].sort_values(['papers', 'institution_id'], ascending=[False, True]), 'institutions.csv')


if __name__ == '__main__':
    main()
