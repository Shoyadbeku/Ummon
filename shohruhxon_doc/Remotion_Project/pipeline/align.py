"""script.txt (to'g'ri imlo) + whisper so'z vaqtlari -> words.json. Fuzzy DP moslash."""
import json,re,sys,unicodedata
from difflib import SequenceMatcher
A=[(s,w) for s,l in enumerate(open('script.txt')) for w in l.split()]
B=[w for x in json.load(open(sys.argv[1])) for w in x['w'] if re.search(r'\w',w[2])]
def nz(w):
    w=unicodedata.normalize('NFKD',w.lower()).replace('ı','i').replace('ə','a')
    w=''.join(c for c in w if c.isalnum())
    return w.replace('sh','s').replace('ch','c').replace('kh','h').replace('x','h').replace('q','k').replace('o','a').replace('u','a').replace('e','i').replace('j','c').replace('w','v')
a=[nz(w) for _,w in A];b=[nz(w[2]) for w in B];n,m=len(a),len(b)
sim={}
def S(x,y):
    if (x,y) not in sim:sim[x,y]=SequenceMatcher(None,x,y).ratio()
    return sim[x,y]
D=[[0]*(m+1) for _ in range(n+1)]
G=-.25
for i in range(n+1):D[i][0]=i*G
for j in range(m+1):D[0][j]=j*G
for i in range(1,n+1):
    for j in range(1,m+1):
        D[i][j]=max(D[i-1][j-1]+(S(a[i-1],b[j-1])*2-.8 if abs(i/n-j/m)<.05 else -9),D[i-1][j]+G,D[i][j-1]+G)
i,j=n,m;M={};
while i and j:
    if abs(D[i][j]-(D[i-1][j-1]+(S(a[i-1],b[j-1])*2-.8 if abs(i/n-j/m)<.05 else -9)))<1e-9:M[i-1]=j-1;i-=1;j-=1
    elif abs(D[i][j]-(D[i-1][j]+G))<1e-9:i-=1
    else:j-=1
T=[[B[M[i]][0],B[M[i]][1]] if i in M else None for i in range(n)]
i=0;miss=0
while i<n:
    if T[i]:i+=1;continue
    k=i
    while k<n and not T[k]:k+=1
    lo=T[i-1][1] if i else 0;hi=T[k][0] if k<n else lo+1
    # no gap: split previous word's span
    p=i
    if hi-lo<.12*(k-i) and i:p=i-1;lo=T[p][0]
    L=[len(A[q][1])+1 for q in range(p,k)];t=lo
    for q,l in zip(range(p,k),L):T[q]=[t,t+(hi-lo)*l/sum(L)];t=T[q][1]
    miss+=k-i;i=k
W=[dict(s=s,w=w,d=w,a=round(t[0],2),b=round(t[1],2)) for (s,w),t in zip(A,T)]
json.dump(dict(w=W),open('words.json','w'),ensure_ascii=False)
print(n,'so\'z;',miss,'interpolyatsiya')
c=-1;ln=[]
for w in W:
    if w['s']!=c:c=w['s'];ln.append(f"{w['a']:.2f} ")
    ln[-1]+=w['w']+(f"({w['a']:.1f}) " if re.search(r"[,:;?]$",w['w']) or len(ln[-1])%60<9 else ' ')
print('\n'.join(ln))
