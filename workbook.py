"""Read cached Excel values without modifying the source workbook."""
import zipfile, posixpath, xml.etree.ElementTree as ET
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
class Workbook:
    def __init__(self,path):
        self.path=path; self.sheets={}; self.errors=[]; self.missing=[]; self.formulas=0
        with zipfile.ZipFile(path) as z:
            root=ET.fromstring(z.read('xl/workbook.xml')); rel={x.get('Id'):x.get('Target') for x in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
            strings=[]
            if 'xl/sharedStrings.xml' in z.namelist():
                strings=[''.join(t.text or '' for t in si.findall('.//m:t',NS)) for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
            for s in root.find('m:sheets',NS):
                name=s.get('name'); t=rel[s.get('{'+NS['r']+'}id')]; t=t.lstrip('/') if t.startswith('/') else posixpath.normpath('xl/'+t)
                cells={}
                for c in ET.fromstring(z.read(t)).findall('.//m:c',NS):
                    address=c.get('r'); typ=c.get('t','n'); v=c.find('m:v',NS); value=v.text if v is not None else None; f=c.find('m:f',NS)
                    if f is not None:
                        self.formulas+=1
                        if value is None and typ not in ('str','inlineStr'): self.missing.append((name,address))
                    if typ=='e': self.errors.append((name,address,value))
                    if typ=='s' and value is not None: value=strings[int(value)]
                    elif typ=='inlineStr': value=''.join(x.text or '' for x in c.findall('.//m:t',NS))
                    elif typ=='n' and value is not None: value=float(value)
                    elif typ=='b' and value is not None: value=bool(int(value))
                    cells[address]=value
                self.sheets[name]=cells
    def get(self,s,c): return self.sheets[s].get(c)
    def num(self,s,c):
        x=self.get(s,c)
        if isinstance(x,bool) or not isinstance(x,(int,float)): raise ValueError(f'Missing numeric cached value: {s}!{c}: {x!r}')
        return x
