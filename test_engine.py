import csv
from pathlib import Path
from engine import retrieve, notes, quiz, pdf_records
from pypdf import PdfReader
from io import BytesIO
from reportlab.pdfgen import canvas
with open(Path(__file__).with_name('dataset.csv')) as f: rows=list(csv.DictReader(f))
assert retrieve('What is supervised learning?',rows)[0][0]['topic']=='Supervised Learning'
assert not retrieve('zzzzzzzz',rows)
assert len(notes(rows))==12
assert len(quiz(rows))==5
assert all(q['answer'] in q['options'] and len(set(q['options']))==4 for q in quiz(rows))
b=BytesIO(); c=canvas.Canvas(b); c.drawString(50,750,'Photosynthesis converts light into chemical energy.'); c.save(); b.seek(0)
assert 'Photosynthesis' in pdf_records(PdfReader(b))[0]['definition']
print('Six core checks passed.')
