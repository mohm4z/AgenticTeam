import sys,os
d=os.path.dirname(os.path.abspath(__file__))
r=lambda f:open(os.path.join(d,f),encoding='utf-8').read()
bundle=open(sys.argv[1],encoding='utf-8').read()
s=r('shell.html')
for tag,body in (('<!--BUNDLE-->',bundle),('<!--DATA-->',r('data.js')),('<!--APP-->',r('app.js'))):
    assert s.count(tag)==1,tag
    s=s.replace(tag,'<script>\n'+body+'\n</script>')
open(os.path.join(d,'..','Agentic-Factory-Live-3D.html'),'w',encoding='utf-8').write(s);print('built',len(s))
