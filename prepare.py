"""Build the reference edition and a small next-token neural language model."""
from pathlib import Path
import re, json, os, html, platform, collections, sys, shutil, textwrap
os.environ['OPENBLAS_NUM_THREADS'] = '1'
import numpy as np
from pydoc_data import topics
from pathlib import Path
import csv
if sys.version_info[:2] != (3,12):
    raise SystemExit('Rebuilding the original edition requires Python 3.12. Use the included edition for other versions.')
shutil.copy(Path(sys.prefix)/'lib/python3.12/LICENSE.txt','PYTHON-LICENSE.txt')
pages=[]
for key,body in sorted(topics.topics.items()):
    lines=[]
    for old in body.splitlines():
        lines.extend(textwrap.wrap(old,width=86,replace_whitespace=False,drop_whitespace=True) or [''])
    while lines:
        end=min(len(lines),49)
        if len(lines)>49:
            end=next((i for i in range(49,31,-1) if not lines[i-1].strip()),49)
        pages.append([key,body.splitlines()[0],'\n'.join(lines[:end]).strip()])
        lines=lines[end:]
pages=[p for p in pages if p[2]]
Path('pages.json').write_text(json.dumps(pages,ensure_ascii=False),encoding='utf-8')
with open('reference.html','w',encoding='utf-8') as f:
    f.write('<!doctype html><meta charset="utf-8"><title>Python help reference</title><style>@page{size:A4;margin:16mm}body{background:#edf4f6;color:#172e44;font:14px sans-serif}section{max-width:670px;min-height:900px;padding:25px;margin:1em auto;background:white;break-after:page}pre{font:12px/1.42 monospace}strong{color:#047365}@media print{body,section{padding:0;margin:0;min-height:0}pre{font-size:10pt}}</style>')
    for i,(key,title,body) in enumerate(pages,1):
        f.write(f'<section id="p{i}"><strong>PYTHON {platform.python_version()} &nbsp; / &nbsp; {key} &nbsp; / &nbsp; p. {i}</strong><pre>{html.escape(body)}</pre><small>Python Software Foundation • Reflowed pydoc topics • See PYTHON-LICENSE.txt</small></section>')
# A one-token context neural LM. Full softmax cross entropy on the 1535 most common words + UNK.
words=[re.findall('[a-z_]+',body.lower()) for key,title,body in pages]
vocab=['<unk>']+[w for w,_ in collections.Counter(w for p in words for w in p).most_common(1535)]
ids={w:i for i,w in enumerate(vocab)}
pairs=np.array([(ids.get(a,0),ids.get(b,0)) for p in words for a,b in zip(p,p[1:])])
rng=np.random.default_rng(17)
V,D=len(vocab),32
embed=rng.normal(0,.1,(V,D)).astype('f')
output=rng.normal(0,.1,(D,V)).astype('f')
bias=np.zeros((1,V),'f')
for epoch in range(6):
    rng.shuffle(pairs)
    loss=0
    for start in range(0,len(pairs),128):
        a,b=pairs[start:start+128].T
        x=embed[a]
        logits=x@output+bias
        prob=np.exp(logits-logits.max(axis=1,keepdims=True))
        prob/=prob.sum(axis=1,keepdims=True)
        rows=np.arange(len(a))
        loss-=np.log(prob[rows,b]).sum()
        prob[rows,b]-=1
        prob*=.065
        np.add.at(embed,a,-(prob@output.T))
        output-=x.T@prob
        bias-=prob.sum(axis=0)
    print('Epoch',epoch+1,'training loss',round(float(loss/len(pairs)),3))
np.savez_compressed('model.npz',embed=embed,output=output,bias=bias,vocab=vocab)
print(len(pages),'pages',len(pairs),'next-word pairs',embed.size+output.size+bias.size,'parameters')
