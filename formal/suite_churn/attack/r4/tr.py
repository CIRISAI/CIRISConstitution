import re,sys
t=open(sys.argv[1]).read()
states=re.split(r'\nState (\d+): ',t)
# states: [pre, n1, body1, n2, body2...]
for i in range(1,len(states),2):
    n,b=states[i],states[i+1]
    act=b.split('\n')[0][:40]
    m=re.search(r'/\\ made = (\{[^}]*\})',b)
    br=re.search(r'broken = (\w+)',b); ph=re.search(r'phase = (\d)',b)
    rc=re.search(r'receipts = (\[.*?\])\n/',b,re.S)
    def nz(name):
        mm=re.search(name+r' = (\[.*?\n)(?=/\\)',b,re.S)
        if not mm: return ''
        s=mm.group(1)
        out=[]
        for L in re.finditer(r'(L\d) \|->\s*\[(.*?)\]',s,re.S):
            ents=[f"{a}:{v}" for a,v in re.findall(r'(\w+) \|-> (\d+)',L.group(2)) if v!='99']
            out.append(L.group(1)+'['+','.join(ents)+']')
        return ' '.join(out)
    print(n,act,'| made',m.group(1) if m else '', '| broken',br.group(1) if br else '','ph',ph.group(1) if ph else '')
    print('   pos',nz('pos'),'\n   cp ',nz('cpPos'),'\n   rcpt',re.sub(r'\s+',' ',rc.group(1)) if rc else '')
