"""Small in-place editor for the methodology report: clones the report's own paragraph, caption,
step-card, data-table and figure XML so new content keeps the document's formatting."""
import copy, re, docx
from docx.oxml.ns import qn
from docx.shared import Emu
from PIL import Image
W=qn
def T(e): return ''.join(x.text or '' for x in e.iter(W('w:t')))
class Rep:
    def __init__(s,path):
        s.d=docx.Document(path); s.b=s.d.element.body
        E=s.els()
        s.tpl={}
        for i,e in enumerate(E):
            t=T(e)
            if 'h1' not in s.tpl and e.tag==W('w:p') and s._style(e)=='Heading1' and t.startswith('3. Step L1'): s.tpl['h1']=e
            if 'h2' not in s.tpl and e.tag==W('w:p') and s._style(e)=='Heading2' and t=='Results': s.tpl['h2']=e
            if 'body' not in s.tpl and e.tag==W('w:p') and t.startswith('The final leaf table has 2255'): s.tpl['body']=e
            if 'bullet' not in s.tpl and e.tag==W('w:p') and t.startswith('Field trial at ICAR'): s.tpl['bullet']=e
            if 'cap' not in s.tpl and t.startswith('Table 49.'): s.tpl['cap']=e; s.tpl['data']=E[i+1]
            if 'capfig' not in s.tpl and t.startswith('Figure 65.'): s.tpl['capfig']=e; s.tpl['fig']=E[i-1]
            if 'card' not in s.tpl and t.startswith('Table 48.'): s.tpl['card']=E[i+1]
        s.tpl={k:copy.deepcopy(v) for k,v in s.tpl.items()}
        assert len(s.tpl)==9, s.tpl.keys()
    def els(s): return list(s.b.iterchildren())
    @staticmethod
    def _style(p):
        st=p.find(W('w:pPr')+'/'+W('w:pStyle')); return st.get(W('w:val')) if st is not None else None
    def find(s,prefix,start=None,tag='p',contains=False):
        E=s.els(); i0=0 if start is None else E.index(start)
        for e in E[i0:]:
            if e.tag!=W('w:'+tag): continue
            t=T(e)
            if (prefix in t) if contains else t.startswith(prefix): return e
        raise KeyError(prefix)
    def findp(s,prefix):
        for p in s.b.iter(W('w:p')):
            if T(p).startswith(prefix): return p
        raise KeyError(prefix)
    def findall(s,sub):
        return [e for e in s.els() if sub in T(e)]
    # ---------------------------------------------------------------- text
    @staticmethod
    def set_text(p,text):
        rs=p.findall(W('w:r')); assert rs, T(p)[:60]
        for r in rs[1:]: p.remove(r)
        r=rs[0]
        for t in r.findall(W('w:t'))[1:]: r.remove(t)
        t=r.find(W('w:t'))
        if t is None: t=r.makeelement(W('w:t'),{}); r.append(t)
        t.text=text; t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
        for h in p.findall(W('w:hyperlink')): p.remove(h)
    @staticmethod
    def set_caption(p,label,text):
        rs=p.findall(W('w:r')); rs[0].find(W('w:t')).text=label+' '
        for r in rs[2:]: p.remove(r)
        rs[1].find(W('w:t')).text=text
    def replace(s,old,new,count_expected=None,scope=None):
        """replace text inside single paragraphs (text may span runs: the paragraph is rebuilt with the first run's format)"""
        n=0
        for p in (scope if scope is not None else s.b).iter(W('w:p')):
            t=T(p)
            if old in t:
                rs=p.findall(W('w:r'))
                done=False
                for r in rs:
                    for tt in r.findall(W('w:t')):
                        if tt.text and old in tt.text: tt.text=tt.text.replace(old,new); done=True
                if not done: s.set_text(p,t.replace(old,new))
                n+=1
        if count_expected is not None: assert n==count_expected,(old,n)
        return n
    # ---------------------------------------------------------------- new elements
    def P(s,text,kind='body'):
        e=copy.deepcopy(s.tpl[kind]); s.set_text(e,text); return e
    def H(s,text,level=1):
        e=copy.deepcopy(s.tpl['h1' if level==1 else 'h2'])
        for bm in list(e.iter(W('w:bookmarkStart')))+list(e.iter(W('w:bookmarkEnd'))): bm.getparent().remove(bm)
        s.set_text(e,text); return e
    def CAP(s,label,text,fig=False):
        e=copy.deepcopy(s.tpl['capfig' if fig else 'cap']); s.set_caption(e,label,text); return e
    def _cell_par(s,tc,texts,bold=False):
        ps=tc.findall(W('w:p')); tp=ps[0]
        for p in ps: tc.remove(p)
        for k,t in enumerate(texts):
            p=copy.deepcopy(tp); s.set_text(p,t); tc.append(p)
            rpr=p.find(W('w:r')).find(W('w:rPr'))
            if rpr is not None and not bold:
                for x in rpr.findall(W('w:b'))+rpr.findall(W('w:bCs')): rpr.remove(x)
    def CARD(s,title,rows):
        """rows: list of (label, [paragraph texts])"""
        tb=copy.deepcopy(s.tpl['card']); trs=tb.findall(W('w:tr')); head,body=trs[0],trs[1]
        for tr in trs[1:]: tb.remove(tr)
        s.set_text(head.findall(W('w:tc'))[1].find(W('w:p')),title)
        for lab,texts in rows:
            tr=copy.deepcopy(body); tcs=tr.findall(W('w:tc'))
            s.set_text(tcs[0].find(W('w:p')),lab); s._cell_par(tcs[1],texts if isinstance(texts,list) else [texts]); tb.append(tr)
        return tb
    def TBL(s,header,rows,widths=None,bold_first_col=False,bold_rows=()):
        tb=copy.deepcopy(s.tpl['data']); trs=tb.findall(W('w:tr')); htr,btr=trs[0],trs[1]
        for tr in trs: tb.remove(tr)
        n=len(header); tot=9638
        if widths is None: widths=[tot/n]*n
        sw=sum(widths); widths=[int(round(w*tot/sw)) for w in widths]
        grid=tb.find(W('w:tblGrid'))
        for g in list(grid): grid.remove(g)
        for w in widths: gc=grid.makeelement(W('w:gridCol'),{W('w:w'):str(w)}); grid.append(gc)
        def mk(tpl,vals,bold=False):
            tr=copy.deepcopy(tpl); tcs=tr.findall(W('w:tc')); t0=tcs[0]
            for tc in tcs: tr.remove(tc)
            for k,(v,w) in enumerate(zip(vals,widths)):
                tc=copy.deepcopy(t0); tc.find(W('w:tcPr')).find(W('w:tcW')).set(W('w:w'),str(w))
                p=tc.find(W('w:p')); s.set_text(p,'' if v is None else str(v))
                if bold or (bold_first_col and k==0):
                    rpr=p.find(W('w:r')).find(W('w:rPr'))
                    if rpr.find(W('w:b')) is None: rpr.insert(0,rpr.makeelement(W('w:b'),{}))
                tr.append(tc)
            return tr
        tb.append(mk(htr,header))
        for k,r in enumerate(rows): tb.append(mk(btr,r,bold=(k in bold_rows)))
        return tb
    def FIG(s,path,alt,width_in=6.46,max_h_in=8.2):
        """new figure paragraph (inline picture) cloned from the template paragraph"""
        e=copy.deepcopy(s.tpl['fig'])
        rid,_=s.d.part.get_or_add_image(path)
        im=Image.open(path); w,h=im.size
        cx=int(width_in*914400); cy=int(cx*h/w)
        if cy>max_h_in*914400: cy=int(max_h_in*914400); cx=int(cy*w/h)
        for ext in e.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'): ext.set('cx',str(cx)); ext.set('cy',str(cy))
        for ext in e.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}ext'): ext.set('cx',str(cx)); ext.set('cy',str(cy))
        for b in e.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}blip'): b.set(qn('r:embed'),rid)
        s._nid=getattr(s,'_nid',5000)+1
        for dp in list(e.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr'))+list(e.iter('{http://schemas.openxmlformats.org/drawingml/2006/picture}cNvPr')):
            dp.set('id',str(s._nid)); dp.set('name',path.split('/')[-1]); dp.set('descr',alt)
        return e
    def swap_image(s,fig_par,path,alt=None,width_in=None):
        """replace the picture of an existing figure paragraph (keeps its width unless width_in given)"""
        blip=next(fig_par.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}blip'))
        rid,_=s.d.part.get_or_add_image(path); blip.set(qn('r:embed'),rid)
        ext=next(fig_par.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'))
        im=Image.open(path); w,h=im.size; cx=int(width_in*914400) if width_in else int(ext.get('cx')); cy=int(cx*h/w)
        for x in list(fig_par.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'))+list(fig_par.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}ext')):
            x.set('cx',str(cx)); x.set('cy',str(cy))
        if alt:
            for dp in list(fig_par.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr'))+list(fig_par.iter('{http://schemas.openxmlformats.org/drawingml/2006/picture}cNvPr')):
                dp.set('descr',alt); dp.set('name',path.split('/')[-1])
    # ---------------------------------------------------------------- structure
    def after(s,anchor,elements):
        for e in elements: anchor.addnext(e); anchor=e
        return anchor
    def before(s,anchor,elements):
        for e in elements: anchor.addprevious(e)
    def delete_between(s,start,end,inclusive_end=False):
        """delete start .. (end excluded unless inclusive_end)"""
        E=s.els(); i,j=E.index(start),E.index(end)
        for e in E[i:j+(1 if inclusive_end else 0)]: s.b.remove(e)
    def renumber(s):
        nt=nf=0
        for p in s.b.iter(W('w:p')):
            rs=p.findall(W('w:r'))
            if not rs: continue
            t0=rs[0].find(W('w:t'))
            if t0 is None or not t0.text: continue
            m=re.match(r'^(Table|Figure) \d+[a-z]?\. $',t0.text)
            if m:
                if m.group(1)=='Table': nt+=1; t0.text=f'Table {nt}. '
                else: nf+=1; t0.text=f'Figure {nf}. '
        return nt,nf
    def save(s,path): s.d.save(path)
