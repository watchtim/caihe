"""Search OpenAlex for the papers added to the original dataset, and apply the exclusion rules.

Writes raw/added_ids.csv (paper ID and which search found it) and prints how it compares with data/papers.csv.
The 25,557 papers of the original dataset came from an earlier search and are taken from data/papers.csv.

Usage: python scripts/01_search.py
Set OPENALEX_API_KEY in your environment if OpenAlex asks for a key. Never write the key in a file here.
"""
import csv, html, os, re, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
HEART = ['heart', 'cardiac', 'cardiovascular', 'cardiology', 'coronary', 'atrial', 'ventricular', 'arrhythmia',
         'arrhythmias', 'myocardial', 'myocarditis', 'cardiomyopathy', 'aortic', 'aorta', 'mitral', 'carotid',
         'echocardiography', 'echocardiogram', 'echocardiographic', 'electrocardiogram', 'electrocardiography',
         'electrocardiographic', 'ECG', 'EKG', 'photoplethysmography', 'hypertension', '"blood pressure"',
         'atherosclerosis', 'atherosclerotic', 'heartbeat', 'angiography', 'stent']
AI = ['"artificial intelligence"', '"machine learning"', '"deep learning"', '"neural network"', '"neural networks"',
      'convolutional', '"random forest"', '"support vector"', 'LSTM', 'XGBoost', '"gradient boosting"', 'autoencoder',
      'radiomics', 'radiomic', '"large language model"', '"large language models"']
WIDER = f"title.search:({' OR '.join(HEART)}),title_and_abstract.search:({' OR '.join(AI)})"
ORIGINAL = ('title_and_abstract.search:("artificial intelligence" OR "machine learning" OR "deep learning" OR "neural network")'
            ' AND (cardiovascular OR cardiac OR "heart failure" OR "coronary artery" OR "atrial fibrillation"'
            ' OR echocardiography OR echocardiogram OR electrocardiogram OR ECG)')
# The original search is repeated only for conference papers, which the original dataset left out.
SEARCHES = [('wider search', WIDER, 'article'), ('wider search', WIDER, 'conference-paper'),
            ('original search, conference papers', ORIGINAL, 'conference-paper')]

NOT_PRIMARY = re.compile(r"\breview\b|meta-analys|\bprotocol\b|guideline|scoping|bibliometric|\bsurvey of\b|a survey|overview"
                         r"|editorial|erratum|corrigend|retract|\bmice\b|\bmouse\b|\brats?\b|\bmurine\b|porcine|canine|zebrafish", re.I)
STROKE = re.compile(r"stroke", re.I)
HEART_WORD = re.compile(r"cardi|heart|coronar|atrial|ventric|arrhythm|ecg|ekg|aort|vascular|myocard|valv|mitral|carotid|athero"
                        r"|hypertens|blood pressure|photopleth|angio|stent", re.I)


def title_key(title):
    return re.sub(r'\W', '', html.unescape(title or '').lower())


def get(params):
    if os.environ.get('OPENALEX_API_KEY'):
        params = {**params, 'api_key': os.environ['OPENALEX_API_KEY']}
    for attempt in range(8):
        try:
            r = requests.get('https://api.openalex.org/works', params=params, timeout=90)
            if r.status_code == 200:
                return r.json()
        except requests.RequestException:
            pass
        time.sleep(2 ** attempt)
    raise SystemExit('OpenAlex did not answer. Try again later, or set OPENALEX_API_KEY.')


def search(job):
    label, query, kind, year = job
    found, page = [], 1
    while True:
        j = get({'filter': f'{query},publication_year:{year},type:{kind}', 'per_page': 100, 'page': page,
                 'sort': 'publication_date', 'select': 'id,title,authorships'})
        found += [(w['id'], w['title'] or '', bool(w['authorships']), label) for w in j['results']]
        if page * 100 >= j['meta']['count']:
            return found
        page += 1


def main():
    papers = pd.read_csv(ROOT / 'data/papers.csv', keep_default_na=False)
    original = papers[papers.source_search == 'original dataset']
    original_ids, titles = set(original.id), set(original.title.map(title_key))
    jobs = [(label, q, kind, y) for label, q, kind in SEARCHES for y in range(2018, 2026)]
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(search, jobs))

    kept, seen, removed = [], set(), {}
    for w, title, has_authors, label in (row for found in results for row in found):
        if w in original_ids or w in seen:
            continue
        seen.add(w)
        reason = ('no title' if not title else
                  'review, protocol, animal study or similar' if NOT_PRIMARY.search(title) else
                  'stroke only' if STROKE.search(title) and not HEART_WORD.search(title) else
                  'no authors' if not has_authors else
                  'repeated title' if title_key(title) in titles else None)
        if reason:
            removed[reason] = removed.get(reason, 0) + 1
            continue
        titles.add(title_key(title))
        kept.append((w, label))

    (ROOT / 'raw').mkdir(exist_ok=True)
    with open(ROOT / 'raw/added_ids.csv', 'w', newline='', encoding='utf-8') as f:
        csv.writer(f, lineterminator='\n').writerows([('id', 'source_search'), *kept])
    now, before = {i for i, _ in kept}, set(papers.id) - original_ids
    print('removed:', removed)
    print(f'kept {len(now):,}; in data/papers.csv {len(before):,}; in both {len(now & before):,}')


if __name__ == '__main__':
    main()
