import docx,copy
from docx.shared import Cm,Pt,RGBColor,Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import parse_xml
import os; D=os.path.dirname(os.path.abspath(__file__)); LG=os.path.join(D,'logo_radika.png')
AR=os.path.join(D,'arco_filigrana.png')
NAVY=RGBColor(28,36,112)
def letterhead(d):
    s=d.sections[0]; h=s.header; h.is_linked_to_previous=False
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
    for fp in s.footer.paragraphs:
        for r in fp.runs: r.font.color.rgb=NAVY
