"""Render the reviewed Vietnamese Markdown manuscript to PDF and Word on Linux."""
from pathlib import Path
import re
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Table, TableStyle, Paragraph, Image
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1] / "docs"
BASE = ROOT/"TONG_HOP_THUC_NGHIEM"
W,H=A4
M=42
WIDTH=W-2*M
NAVY, TEAL, INK, PALE = "13344D","08776F","253E50","EAF3F5"
for font,style in [("NS",""),("NB","-Bold")]:
    pdfmetrics.registerFont(TTFont(font,f"/usr/share/fonts/truetype/dejavu/DejaVuSans{style}.ttf"))


def blocks(section):
    for raw in section.strip().split("\n\n"):
        if raw.startswith("|"):
            table = [[c.strip() for c in line[1:-1].split("|")] for line in raw.splitlines()]
            yield "table",[table[0]]+table[2:]
        elif raw.startswith("!["):
            yield "img",str(ROOT/re.search(r"\((.*)\)",raw)[1])
        elif raw.startswith("# "):
            yield "title",raw[2:]
        elif raw.startswith("## "):
            yield "sub",raw[3:]
        else:
            yield "source" if raw.startswith("Nguồn:") else "text",raw


def widths(rows):
    first = rows[0][0]
    ratios = {"Nguồn":[.23,.30,.47],"Mã":[.14,.86],"Luật":[.09,.205,.14,.148,.148,.12,.149],
              "Nội dung":[.20,.49,.31],"Khối bị bỏ":[.32,.28,.2,.2],
              "Mô hình":[.14,.13,.14,.15,.21,.23]}
    a=ratios.get(first,[1/len(rows[0])]*len(rows[0]))
    return [WIDTH*x for x in a]


def para(text,size,leading,bold=False,color=INK):
    return Paragraph(escape(text),ParagraphStyle("p",fontName="NB" if bold else "NS",
                     fontSize=size,leading=leading,textColor=colors.HexColor("#"+color)))


def layout(parts,scale):
    output=[]
    for kind,value in parts:
        space=7*scale
        if kind=="table":
            cells=[[para(c,8.35*scale,11.2*scale,i==0,"FFFFFF" if i==0 else INK)
                    for c in row] for i,row in enumerate(value)]
            item=Table(cells,colWidths=widths(value))
            item.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),"#"+NAVY),
                           ("ROWBACKGROUNDS",(0,1),(-1,-1),["#"+PALE,"#F7FAFC"]),
                           ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                           ("TOPPADDING",(0,0),(-1,-1),4*scale),
                           ("BOTTOMPADDING",(0,0),(-1,-1),4*scale),
                           ("LEFTPADDING",(0,0),(-1,-1),5),
                           ("RIGHTPADDING",(0,0),(-1,-1),5)]))
        elif kind=="img":
            item=Image(value,lazy=0)
            item.drawWidth=WIDTH*min(1,scale)
            item.drawHeight=item.drawWidth*item.imageHeight/item.imageWidth
        else:
            size,lead,bold,color={"title":(21,29,True,NAVY),"sub":(13,19,True,TEAL),
                                "text":(10.4,15.5,False,INK),"source":(8.4,12,False,"51667B")}[kind]
            item=para(value,size*scale,lead*scale,bold,color)
        _,height=item.wrap(WIDTH,1000)
        output.append((item,height,space))
    return output


def pdf(pages):
    canvas=Canvas(str(BASE.with_suffix(".pdf")),pagesize=A4)
    canvas.setTitle("Dự báo đỉnh tải • Tổng hợp thực nghiệm")
    for n,parts in enumerate(pages,1):
        canvas.setFont("NB",9)
        canvas.setFillColor(colors.HexColor("#"+TEAL))
        canvas.drawString(M,H-35,"TINY MLOPS     /     NGHIÊN CỨU THỰC NGHIỆM")
        canvas.drawRightString(W-M,H-35,"KASKASI   +   SOUTH FORK")
        canvas.setStrokeColor(colors.HexColor("#B2CFD0"))
        canvas.line(M,H-44,W-M,H-44)
        scale=1.0
        while True:
            items=layout(parts,scale)
            if sum(i[1]+i[2] for i in items)<H-108:
                break
            scale-=.01
            if scale<.74:
                raise ValueError(f"Page {n} too dense")
        y=H-55
        for item,height,space in items:
            y-=height
            item.drawOn(canvas,(W-item.drawWidth)/2 if isinstance(item,Image) else M,y)
            y-=space
        print(n,round(scale,2),round(y))
        canvas.line(M,41,W-M,41)
        canvas.setFont("NS",8.5)
        canvas.drawString(M,25,"Dữ liệu thời đoạn từ phụ lục  /  Kết quả mô hình trên Digital Twin")
        canvas.drawRightString(W-M,25,f"{n:02d}   /   {len(pages):02d}")
        canvas.showPage()
    canvas.save()


def word(pages):
    doc=Document()
    section=doc.sections[0]
    section.page_width,section.page_height=Pt(W),Pt(H)
    section.left_margin=section.right_margin=Pt(M)
    section.top_margin=section.bottom_margin=Pt(50)
    section.header_distance=section.footer_distance=Pt(22)
    section.header.paragraphs[0].text="TINY MLOPS     /     THỰC NGHIỆM      •      KASKASI VÀ SOUTH FORK"
    section.footer.paragraphs[0].text="Dữ liệu thời đoạn từ phụ lục    /    Kết quả mô hình trên Digital Twin"
    def style(p,txt,size,bold=False,color=INK,space=5):
        p.paragraph_format.space_before=Pt(0)
        p.paragraph_format.space_after=Pt(space)
        p.paragraph_format.line_spacing=1.08
        r=p.add_run(txt)
        r.font.name="Arial"
        r.font.size=Pt(size)
        r.bold=bold
        r.font.color.rgb=RGBColor.from_string(color)
    for n,parts in enumerate(pages):
        for kind,value in parts:
            if kind=="img":
                doc.add_picture(value,width=Pt(WIDTH*.95))
            elif kind=="table":
                table=doc.add_table(rows=0,cols=len(value[0]))
                table.autofit=False
                for col,width in zip(table.columns,widths(value)):
                    col.width=Pt(width)
                for i,row in enumerate(value):
                    cells=table.add_row().cells
                    for c,s,w in zip(cells,row,widths(value)):
                        c.width=Pt(w)
                        el=OxmlElement("w:shd")
                        el.set(qn("w:fill"), NAVY if not i else PALE if i%2 else "F7FAFC")
                        c._tc.get_or_add_tcPr().append(el)
                        style(c.paragraphs[0],s,8.5,i==0,"FFFFFF" if i==0 else INK,3)
            else:
                p=doc.add_paragraph()
                if kind=="title":
                    p.style="Heading 1"
                    p.paragraph_format.page_break_before=n>0
                    style(p,value,19,True,NAVY,8)
                elif kind=="sub":
                    p.style="Heading 2"
                    style(p,value,12,True,TEAL)
                elif kind=="source":
                    style(p,value,8,False,"51667B")
                else:
                    style(p,value,10)
    doc.save(BASE.with_suffix(".docx"))


if __name__=="__main__":
    pages=[list(blocks(page)) for page in BASE.with_suffix(".md").read_text(encoding="utf-8").split("\n---\n")]
    pdf(pages)
    word(pages)
