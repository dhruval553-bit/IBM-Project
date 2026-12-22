import re
import random
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def retrieve(question, records, limit=3):
    if not question.strip() or not records:
        return []
    texts = [r['topic'] + ' ' + r['definition'] for r in records]
    try:
        matrix = TfidfVectorizer(stop_words='english', ngram_range=(1,2)).fit_transform(texts + [question])
    except ValueError:
        return []
    scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    return [(records[i], float(scores[i])) for i in scores.argsort()[::-1][:limit] if scores[i] > 0.05]

def pdf_records(reader):
    result = []
    for i, page in enumerate(reader.pages):
        text = ' '.join((page.extract_text() or '').split())
        words = text.split()
        for j in range(0, len(words), 100):
            result.append({'topic': f'PDF page {i+1}, passage {j//100+1}', 'definition': ' '.join(words[j:j+100])})
    return result

def notes(records):
    return [(r['topic'], re.split(r'(?<=[.!?])\s+', r['definition'])[0]) for r in records]

def quiz(records, count=5, seed=42):
    rng = random.Random(seed)
    questions = []
    for r in rng.sample(records, min(count,len(records))):
        others = list(dict.fromkeys(x['topic'] for x in records if x['topic'] != r['topic']))
        if len(others)<3: continue
        options = rng.sample(others,3)+[r['topic']]
        rng.shuffle(options)
        questions.append({'prompt': r['definition'], 'options':options, 'answer':r['topic']})
    return questions
