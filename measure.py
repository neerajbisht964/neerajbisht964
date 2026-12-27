import csv,sys,time,resource,json,statistics,platform,subprocess
from assistant import Assistant,ROOT
def run(method):
    app=Assistant()
    results=[]
    with open(ROOT/'questions.tsv',encoding='utf8') as f:
        for row in csv.DictReader(f,delimiter='\t'):
            start=time.perf_counter()
            r=app.answer(row['Question'],method)
            elapsed=round((time.perf_counter()-start)*1000,3)
            p=r['page'] if r else 0
            excerpt=r['excerpt'] if r else ''
            correct=(int(row['Page'])==p and (not p or row['Evidence cue'] in excerpt.lower()))
            results.append([p,excerpt or 'No verified answer',int(correct),elapsed,int(bool(r) and not correct)])
    rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return [results,round(rss/(1024**2 if sys.platform=='darwin' else 1024),2)]
if __name__=='__main__':
    if len(sys.argv)>1: print(json.dumps(run(sys.argv[1]))); sys.exit()
    data=list(csv.DictReader(open(ROOT/'questions.tsv',encoding='utf8'),delimiter='\t'))
    assert len(data)==25
    modes=['overlap','bm25']
    runs=[json.loads(subprocess.check_output([sys.executable,__file__,m])) for m in modes]
    stats={}
    for m,(rows,mem) in zip(modes,runs):
        stats[m]=dict(correct=sum(r[2] for r in rows),avg_ms=round(statistics.mean(r[3] for r in rows),3),
                      peak_MiB=mem,unsupported=sum(r[4] for r in rows),refused=sum(not r[0] for r in rows))
    stats['runtime']=[platform.system(),platform.machine(),platform.python_version()]
    print(stats)
    (ROOT/'stats.json').write_text(json.dumps(stats,indent=2))
    with open(ROOT/'evaluation.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(list(data[0])+[m+' '+k for m in modes for k in ['page','answer','score','ms','unsupported']])
        for n,(item,a,b) in enumerate(zip(data,runs[0][0],runs[1][0]),1):
            w.writerow(list(item.values())+a+b)
            print(n,item['Page'],a[0],b[0],('OK' if b[2] else b[1][:72]))
