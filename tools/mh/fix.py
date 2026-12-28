import csv,re,sys
J={r['id']:r['japones'] for r in csv.DictReader(open('/mnt/user-data/outputs/mushiking_guion_jp.csv',encoding='utf-8-sig'))}
code=re.compile(r'\*[csk]\d|\*y|\*n')
for f in sys.argv[1:]:
    out=[]
    for l in open(f).read().splitlines():
        k,v=l.split('|',1);j=J[k]
        if len(code.findall(v))>len(code.findall(j)): v=re.sub(r'\*c0\\n\*c[12]',r'\\n',v)
        a=j.split('\\n');b=v.split('\\n')
        while len(b)>len(a):
            i=min(range(len(b)-1),key=lambda i:len(b[i])+len(b[i+1]));b[i:i+2]=[b[i]+' '+b[i+1]]
        if len(b)<len(a):
            t=b[-1];c=[m.start() for m in re.finditer(' ',t)]
            if c:
                i=min(c,key=lambda i:abs(i-len(t)/2));b[-1:]=[t[:i],t[i+1:]]
        out.append(k+'|'+'\\n'.join(b))
    open(f,'w').write('\n'.join(out)+'\n')
