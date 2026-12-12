import sys, urllib.parse, urllib.request, xml.etree.ElementTree as ET, time, json
ns={'a':'http://www.w3.org/2005/Atom'}
out=open(sys.argv[1],'a')
for q in sys.argv[2:]:
    url='https://export.arxiv.org/api/query?'+urllib.parse.urlencode({'search_query':q,'max_results':'25','sortBy':'relevance'})
    x=ET.fromstring(urllib.request.urlopen(url,timeout=60).read())
    print('===',q)
    for e in x.findall('a:entry',ns):
        t=' '.join(e.find('a:title',ns).text.split()); i=e.find('a:id',ns).text; d=e.find('a:published',ns).text[:10]
        s=' '.join(e.find('a:summary',ns).text.split())
        out.write(json.dumps({'id':i,'title':t,'date':d,'abstract':s,'query':q},ensure_ascii=False)+'\n')
        print(d,'|',t[:120],'|',i.rsplit('/',1)[-1])
    time.sleep(3)
