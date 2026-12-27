"""Test view generation and page anchors locally without UI automation."""
from app import view,ROOT,assistant
import csv,re,json
assert 'Ask the Python reference' in view()
assert '<script>' not in view('<script>alert(1)</script>')
assert 'No verified answer' in view('What is the hostel fee for first year students?')
assert 'anonymous functions' in view('What do lambda expressions create?')
html=(ROOT/'reference.html').read_text(encoding='utf-8')
assert len(re.findall('section id="p',html))==314
for row in csv.DictReader(open(ROOT/'evaluation.csv',encoding='utf-8-sig')):
    ans=assistant.answer(row['Question'])
    assert (ans['page'] if ans else 0)==int(row['bm25 page'])
    if ans:
        assert ans['excerpt']==row['bm25 answer']
        assert 'id="p'+str(ans['page'])+'"' in html
assert len(list(csv.DictReader(open(ROOT/'universities.csv',encoding='utf-8-sig'))))==25
print('OK: homepage, escaping, refusals, 314 pages, 25 answers, source anchors and 25 universities')
