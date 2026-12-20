import docx,copy
from docx.shared import Cm,Pt,RGBColor,Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import parse_xml
import os; D=os.path.dirname(os.path.abspath(__file__)); LG=os.path.join(D,'logo_radika.png')
AR=os.path.join(D,'arco_filigrana.png')
NAVY=RGBColor(28,36,112)
def letterhead(d):
    s=d.sections[0]; h=s.header; h.is_linked_to_previous=False
    s.top_margin=Cm(3.9); s.header_distance=Cm(1.0); s.bottom_margin=Cm(3.2); s.footer_distance=Cm(1.0)
    ps=h.paragraphs
    for p in ps[1:]: p._p.getparent().remove(p._p)
    p=ps[0]
    for r in list(p.runs): r._r.getparent().remove(r._r)
    p.alignment=AL.RIGHT; p.paragraph_format.space_after=Pt(0)
    p.add_run().add_picture(LG,width=Cm(3.0))
    # filigrana: arco molto chiaro, dietro il testo, in basso a destra
    rId,_=h.part.get_or_add_image(AR)
    wcm,hcm=9.0,9.0*575/409
    cx,cy=int(wcm*360000),int(hcm*360000)
    x=int((21.0-wcm+1.2)*360000); y=int((29.7-hcm+1.0)*360000)
    xml=f'''<w:r xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><w:drawing><wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="1" behindDoc="1" locked="0" layoutInCell="1" allowOverlap="1"><wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="page"><wp:posOffset>{x}</wp:posOffset></wp:positionH><wp:positionV relativeFrom="page"><wp:posOffset>{y}</wp:posOffset></wp:positionV><wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapNone/><wp:docPr id="9001" name="Filigrana"/><wp:cNvGraphicFramePr/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="9001" name="arco.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{rId}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:anchor></w:drawing></w:r>'''
    p._p.append(parse_xml(xml))
    _foot(d)

# --- regole condivise (aggiornate 20/12/2026): piè di pagina leggermente più chiaro
FOOT=RGBColor(84,94,158)
def _foot(d):
    for fp in d.sections[0].footer.paragraphs:
        for r in fp.runs: r.font.color.rgb=FOOT
import re
from docx.enum.text import WD_ALIGN_PARAGRAPH as _AL
from docx.shared import Cm as _Cm
def normalize_verbale(d,title_before=6):
    """Stessi criteri delle convocazioni: Calibri 12, titolo 14 grassetto, interlinea 1,15."""
    from docx.oxml.ns import qn
    body=d.element.body
    ps=d.paragraphs
    for i,p in enumerate(ps):
        for r in p.runs:
            r.font.name='Calibri'; r._r.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Calibri')
            r.font.size=Pt(14 if i==0 else 12)
        pf=p.paragraph_format; t=p.text.strip()
        if i==0:
            pf.space_before=Pt(title_before); pf.space_after=Pt(20); pf.line_spacing=1.15; p.alignment=_AL.CENTER
        elif i==1:
            pf.space_after=Pt(14); pf.line_spacing=1.15; p.alignment=_AL.LEFT
        elif t=='ORDINE DEL GIORNO:':
            pf.space_after=Pt(4); pf.line_spacing=1.0; p.alignment=_AL.LEFT
        elif re.match(r'^\d+\)(\s\s|\t)',p.text) and p.runs and all(r.bold for r in p.runs):
            m=re.match(r'^(\d+\))(\s\s)',p.runs[0].text)
            if m: p.runs[0].text=m.group(1)+'\t'+p.runs[0].text[m.end():]
            p.alignment=_AL.LEFT; pf.left_indent=_Cm(1.5); pf.first_line_indent=_Cm(-1.0)
            pf.space_before=Pt(0); pf.space_after=Pt(3); pf.line_spacing=1.0
            if t.startswith('11)'): pf.space_after=Pt(14)
        elif re.match(r'^\d+\)\s',p.text) and p.runs and all(r.bold for r in p.runs):
            p.alignment=_AL.JUSTIFY; pf.space_before=Pt(8); pf.space_after=Pt(3); pf.line_spacing=1.15; pf.keep_with_next=True
        elif t.startswith('Segretario'):
            p.alignment=_AL.LEFT; pf.space_before=Pt(26); pf.space_after=Pt(0); pf.line_spacing=1.15
        elif t=='' :
            pass
        else:
            p.alignment=_AL.JUSTIFY; pf.space_before=Pt(0); pf.space_after=Pt(8); pf.line_spacing=1.15
    items=[p for p in d.paragraphs if re.match(r'^\d+\)\t',p.text)]
    for p in items:
        nxt=p._p.getnext()
        if nxt is None or not re.match(r'^\d+\)\t',''.join(nxt.itertext())): p.paragraph_format.space_after=Pt(14)
    # elimina paragrafi vuoti
    for p in d.paragraphs:
        if p.text=='' and not p.runs: p._p.getparent().remove(p._p)

import copy
from docx.text.paragraph import Paragraph
def footer_pec(d):
    fp=d.sections[0].footer.paragraphs
    if any('pec.it' in p.text for p in fp): return
    p2=fp[1]; r0=p2.runs[0]
    for r in p2.runs[1:]: r._r.getparent().remove(r._r)
    r0.text='Via Libertà 221 - 90018 – Termini Imerese (PA)'
    n=copy.deepcopy(p2._p); p2._p.addnext(n)
    q=Paragraph(n,p2._parent); q.runs[0].text='PEC: associazioneradika@pec.it – E-mail: radika.terminiimerese@gmail.com'
def odg_dopo_verbalizza(d):
    ps=d.paragraphs
    if any(p.text.startswith('Il Presidente propone di discutere') for p in ps): return
    head=[p for p in ps if p.text.strip()=='ORDINE DEL GIORNO:'][0]
    items=[]; n=head._p.getnext()
    while n is not None and re.match(r'^\d+\)',''.join(n.itertext())) and '\t' in ''.join(n.itertext()) or (n is not None and re.match(r'^\d+\)\s\s',''.join(n.itertext()))):
        items.append(n); n=n.getnext()
    intro_src=[p for p in ps if p.text.startswith('Sono presenti')][0]
    i2=copy.deepcopy(intro_src._p)
    anchor=[p for p in ps if 'verbalizza' in p.text][0]._p
    anchor.addnext(i2); q=Paragraph(i2,intro_src._parent)
    q.runs[0].text='Il Presidente propone di discutere il seguente ordine del giorno:'
    for r in q.runs[1:]: r._r.getparent().remove(r._r)
    prev=i2
    for el in [head._p]+items: prev.addnext(el); prev=el
