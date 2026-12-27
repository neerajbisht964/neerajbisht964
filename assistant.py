"""Pagewise | Local, extractive question answering. No network calls."""
import re, collections, math, json, os, sys
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
ROOT=Path(__file__).resolve().parent
STOP=set('a an the are is to of with on when that this be does do as its it have has what where can there which how if from for why then and by or may will happens get about python i my we you would was at could'.split())

def tokens(t):
    return re.findall('[a-z_]+',t.lower())

def terms(t):
    return [w[:-1] if w.endswith('s') and len(w)>4 and not w.endswith('ss') else w
            for w in tokens(t) if w not in STOP and len(w)>1]

def chunks(body):
    # Keep neighbouring paragraphs together. Break at a paragraph boundary where possible.
    body=re.sub(r'\n[*=-]{3,}\n','\n',body)
    pars=[re.sub(r'\s+',' ',p).strip() for p in body.split('\n\n') if p.strip()]
    for i,p in enumerate(pars):
        if len(p)<28 or p.startswith(('>>>','...')) or p.endswith("::="): continue
        block=p
        if i+1<len(pars) and len(block)+len(pars[i+1])<480:
            block+=' '+pars[i+1]
        if i and len(block)+len(pars[i-1])<530 and (len(pars[i-1])>30):
            block=pars[i-1]+' '+block
        yield block

class Assistant:
    def __init__(self):
        self.rows=[]
        self.df=collections.Counter()
        self.post=collections.defaultdict(set)
        self.counts=[]
        with np.load(ROOT/'model.npz',allow_pickle=False) as model:
            self.ids={w:i for i,w in enumerate(model['vocab'].tolist())}
            self.embed=model['embed']
            self.out=model['output']
            self.bias=model['bias']
        for page,(key,title,text) in enumerate(json.loads((ROOT/'pages.json').read_text('utf8')),1):
            for passage in chunks(text):
                freq=collections.Counter(terms(passage))
                title_terms=set(terms(title+' '+key))
                doc=set(freq)|title_terms
                self.df.update(doc)
                for word in doc: self.post[word].add(len(self.rows))
                ids=[self.ids[w] for w in tokens(passage) if w in self.ids]
                emb=self.embed[ids].mean(axis=0) if ids else np.zeros(self.embed.shape[1])
                self.rows.append((page,title,passage,emb))
                self.counts.append((freq,title_terms,sum(freq.values())))
        self.avg=sum(r[2] for r in self.counts)/len(self.rows)
        self.idf={k:math.log(1+(len(self.rows)-v+.5)/(v+.5)) for k,v in self.df.items()}

    def answer(self,q,method='bm25'):
        words=set(terms(q))
        if not words: return None
        candidates=set().union(*(self.post.get(w,()) for w in words))
        hits=[]
        for i in candidates:
            freq,title,n=self.counts[i]
            matched=[w for w in sorted(words) if w in freq or w in title]
            if len(matched)/len(words)<.42: continue
            if method=='overlap':
                score=float(len(matched))
            elif method=='bm25':
                score=0
                for w in matched:
                    tf=freq[w]+(1.4 if w in title else 0)
                    score+=self.idf[w]*tf*2.2/(tf+1.2*(.25+.75*n/self.avg))
            else: raise ValueError('Unknown retrieval method')
            hits.append((score,i))
        if not hits: return None
        hits=sorted(hits,key=lambda v:(-v[0],v[1]))[:12]
        # Score how likely each question keyword is after words in the candidate excerpt.
        # The mean context embedding gives the mean next-word logits before softmax.
        qids=[self.ids[w] for w in tokens(q) if w in self.ids and w not in STOP]
        if qids:
            contexts=np.stack([self.rows[i][3] for score,i in hits])
            logits=contexts@self.out+self.bias
            logits-=logits.max(axis=1,keepdims=True)
            logp=logits-np.log(np.exp(logits).sum(axis=1,keepdims=True))
            affinity=logp[:,qids].mean(axis=1)
            relative=(affinity-affinity.min())/(float(np.ptp(affinity))+1e-6)
            best=max(range(len(hits)),key=lambda j:.84*hits[j][0]/hits[0][0]+.16*float(relative[j]))
        else: best=0
        page,title,excerpt,_=self.rows[hits[best][1]]
        return {'page':page,'title':title,'excerpt':excerpt}

if __name__=='__main__':
    app=Assistant()
    def show(q):
        result=app.answer(q)
        if result: print(result['excerpt'],'\n[Page',result['page'],'•',result['title']+']')
        else: print('I could not verify that in this reference.')
    if len(sys.argv)>1: show(' '.join(sys.argv[1:]))
    else:
        while True:
            try: q=input('Question (Enter to quit) > ').strip()
            except EOFError: break
            if not q: break
            show(q)
