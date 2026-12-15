"""Build the French energy business manual from its versioned Markdown sources.

Usage: .venv/bin/python scripts/training/build_manual.py
The companion PDF is independently typeset from the same manuscript; it is not
an export of Word pagination. No project data or credentials are loaded.
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

os.environ.setdefault('MPLCONFIGDIR', '/tmp/energy-manual-matplotlib')

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, Image, KeepTogether, PageBreak, PageTemplate,
    Paragraph, Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/formation/metier_approvisionnement_energetique'
STEM = 'Manuel_formation_metier_EnergySupply_AI'
TEAL = '#126775'
NAVY = '#17364A'
FONT_DIR = Path('/usr/share/fonts/truetype/dejavu')


def make_figures():
    """Original figures use explicitly synthetic quantities only."""
    target = SOURCE / 'figures'
    target.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,
                         'axes.spines.top':False,'axes.spines.right':False})
    figures = {}
    def save(name, fig, caption, chapter):
        fig.tight_layout(pad=1.5)
        fig.savefig(target/f'{name}.png', dpi=180, facecolor='white')
        fig.savefig(target/f'{name}.svg', metadata={'Date':None})
        plt.close(fig)
        figures[chapter] = (name, caption)
    fig,ax=plt.subplots(figsize=(9,3.8)); ax.axis('off')
    for y,labels,color in [(0.7,['Production','Transport','Distribution','Consommation'],TEAL),
                            (0.25,['Contrats','Portefeuille','Programme','Règlement'],NAVY)]:
        for i,label in enumerate(labels):
            x=.12+i*.25
            ax.text(x,y,label,ha='center',va='center',color='white',
                    bbox={'boxstyle':'round,pad=.65','fc':color,'ec':'none'},transform=ax.transAxes)
            if i<3:ax.annotate('',xy=(x+.17,y),xytext=(x+.08,y),xycoords='axes fraction',arrowprops={'arrowstyle':'->','color':color,'lw':2})
    ax.text(.5,.96,'Deux chaînes à relier, des responsabilités à distinguer',ha='center',transform=ax.transAxes,fontweight='bold')
    save('01_chaines',fig,'Figure 2 — Chaînes physique et commerciale : schéma pédagogique, sans représentation d’une entreprise réelle.',2)
    fig,ax=plt.subplots(figsize=(9,3.8)); hour=np.arange(24); load=2+1.8*np.exp(-((hour-8)/2.3)**2)+2.5*np.exp(-((hour-19)/2.8)**2)
    ax.step(hour,load,where='post',color=TEAL,label='Puissance moyenne horaire'); ax.fill_between(hour,load,step='post',alpha=.2,color=TEAL)
    ax.set(xlabel='Heure du jour fictif',ylabel='Puissance (MW)',xlim=(0,23),ylim=(0,5.4));ax.legend(loc='upper left',frameon=False)
    save('02_courbe_charge',fig,'Figure 1 — Profil synthétique : l’intégrale de la puissance sur une durée donne l’énergie.',1)
    fig,ax=plt.subplots(figsize=(9,3.8)); ax.set_xlim(0,100); ax.set_ylim(-.5,2.5)
    for y,start,width,label,color in [(2,0,55,'Apprentissage',TEAL),(1,55,20,'Calibration', '#D18D24'),(0,75,25,'Test final',NAVY)]:
        ax.broken_barh([(start,width)],(y-.22,.44),facecolors=color); ax.text(start+width/2,y,label,ha='center',va='center',color='white')
    ax.set_yticks([]);ax.set_xlabel('Ordre chronologique ; disponibilité connue à chaque origine')
    ax.axvline(75,color='gray',linestyle='--');ax.text(76,2.1,'Aucun réglage sur le test',fontsize=9)
    save('03_validation_temporelle',fig,'Figure 3 — Séparation chronologique illustrative ; respecter aussi la date de publication des variables.',7)
    fig,ax=plt.subplots(figsize=(9,3.8));ax.bar(['H1','H2','H3','H4'],[1,3,-1,5],color=[TEAL,TEAL,'#D18D24',TEAL]);ax.axhline(0,color=NAVY,lw=1)
    ax.set(ylabel='Demande prévue − volume fixe (MWh)',title='Cas fictif : achats bruts 9 MWh, vente brute 1 MWh, net 8 MWh')
    save('04_positions',fig,'Figure 4 — Position résiduelle du cas du chapitre 15 ; conserver les volumes bruts et leurs prix.',9)
    fig,ax=plt.subplots(figsize=(9,3.8));loss=[0,10,20,100];ax.bar(range(4),loss,color=[TEAL,TEAL,TEAL,'#D18D24']);ax.axhline(20,color=NAVY,linestyle='--',label='VaR 75 % = 20')
    ax.set_xticks(range(4),['Scénario 1','Scénario 2','Scénario 3','Scénario 4']);ax.set(ylabel='Perte (unités monétaires)',title='Quatre scénarios équiprobables : ES 75 % = 100');ax.legend(frameon=False)
    save('05_distribution_risque',fig,'Figure 5 — Distribution discrète fictive ; l’ES est une moyenne de queue avec une convention explicite.',10)
    fig,ax=plt.subplots(figsize=(9,3.8));x=np.arange(4);ax.bar(x-.18,[2500]*4,.36,label='Ventes',color=NAVY);ax.bar(x+.18,[1000,1600,3700,3700],.36,label='GO disponibles',color=TEAL)
    ax.set_xticks(x,['T1','T2','T3','T4']);ax.set(ylabel='Énergie (MWh)',title='10 000 MWh de ventes et de GO ; couverture trimestrielle : 76 %');ax.legend(frameon=False)
    save('06_go',fig,'Figure 6 — Scénario entièrement fictif : 2 400 MWh manquent au bon trimestre malgré l’égalité annuelle.',12)
    return figures


def parse_sources(figures):
    blocks=[]
    for path in sorted(SOURCE.glob('[0-9][0-9]_*.md')):
        lines=path.read_text().splitlines();i=0; inserted=False
        chapter=int(path.name[:2])
        while i<len(lines):
            line=lines[i].strip()
            if not line:i+=1;continue
            if line.startswith('|'):
                rows=[]
                while i<len(lines) and lines[i].strip().startswith('|'):
                    row=[c.strip() for c in lines[i].strip().strip('|').split('|')]
                    if not all(re.fullmatch(r':?-+:?',c.replace(' ','')) for c in row):rows.append(row)
                    i+=1
                blocks.append(('table',rows));continue
            heading=re.match(r'^(#{1,4}) (.+)',line)
            if heading:
                level=len(heading[1]); title=heading[2]
                # Intro title is presented on the cover, not twice.
                if not (chapter==0 and i==0):blocks.append(('heading',(level,title)))
                i+=1
                if chapter in figures and level==2 and re.match(r'^\d+\.',title) and not inserted:
                    blocks.append(('figure',figures[chapter]));inserted=True
                continue
            if chapter==0 and (line.startswith('Électricité et gaz en Suisse') or line.startswith('Auteur :') or line.startswith('Édition pédagogique')):
                i+=1;continue
            paragraph=[line];i+=1
            while i<len(lines) and lines[i].strip() and not re.match(r'^(#|\||[-*] |\d+\. )',lines[i].strip()):
                paragraph.append(lines[i].strip());i+=1
            text=' '.join(paragraph)
            bullet=re.match(r'^[-*] (.+)',text)
            number=re.match(r'^\d+\. (.+)',text)
            blocks.append(('bullet' if bullet else 'number' if number else 'paragraph',bullet[1] if bullet else number[1] if number else text))
    return blocks


def add_link(paragraph,label,url=None,anchor=None):
    hyperlink=OxmlElement('w:hyperlink')
    if url:hyperlink.set(qn('r:id'),paragraph.part.relate_to(url,RT.HYPERLINK,is_external=True))
    else:hyperlink.set(qn('w:anchor'),anchor)
    run=OxmlElement('w:r');props=OxmlElement('w:rPr');color=OxmlElement('w:color');color.set(qn('w:val'),'126775');props.append(color);run.append(props)
    txt=OxmlElement('w:t');txt.text=label;run.append(txt);hyperlink.append(run);paragraph._p.append(hyperlink)


def inline_docx(paragraph,text):
    token=r'(\[[^\]]+\]\(https?://[^\s]+\)|\[(?:S|P)\d{2}\]|\*\*.+?\*\*|`[^`]+`)'
    for part in re.split(token,text):
        if not part:continue
        link=re.fullmatch(r'\[([^\]]+)\]\((https?://[^\s]+)\)',part)
        if link:add_link(paragraph,link[1],url=link[2])
        elif re.fullmatch(r'\[(S|P)\d{2}\]',part):add_link(paragraph,part,anchor='ref_'+part[1:-1])
        elif part.startswith('**') and part.endswith('**'):paragraph.add_run(part[2:-2]).bold=True
        elif part.startswith('`') and part.endswith('`'):paragraph.add_run(part[1:-1]).italic=True
        else:paragraph.add_run(part)


def bookmark(paragraph,name,idx):
    start=OxmlElement('w:bookmarkStart');start.set(qn('w:id'),str(idx));start.set(qn('w:name'),name)
    end=OxmlElement('w:bookmarkEnd');end.set(qn('w:id'),str(idx));paragraph._p.insert(0,start);paragraph._p.append(end)


def build_word(blocks):
    doc=Document();section=doc.sections[0];section.page_height=Cm(29.7);section.page_width=Cm(21)
    section.top_margin=Cm(2);section.bottom_margin=Cm(1.9);section.left_margin=Cm(2);section.right_margin=Cm(2)
    section.header_distance=Cm(.8);section.footer_distance=Cm(.8)
    styles=doc.styles
    for name in ['Normal','Body Text']:
        style=styles[name];style.font.name='Calibri';style.font.size=Pt(11)
        style.paragraph_format.space_after=Pt(7);style.paragraph_format.line_spacing=1.12
    for level,size in [(1,22),(2,15),(3,11.5)]:
        style=styles[f'Heading {level}'];style.font.name='Calibri';style.font.size=Pt(size);style.font.color.rgb=RGBColor.from_string(TEAL[1:]);style.paragraph_format.keep_with_next=True
        style.paragraph_format.space_before=Pt(14);style.paragraph_format.space_after=Pt(8)
    styles['Caption'].font.size=Pt(9);styles['Caption'].font.color.rgb=RGBColor.from_string('425766')
    section.header.paragraphs[0].text='ENERGYSUPPLY AI  |  FORMATION MÉTIER'
    section.header.paragraphs[0].style=styles['Caption']
    footer=section.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    footer.add_run('Hocine Drioueche • Édition 2026  |  ')
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    footer.style=styles['Caption']
    doc.core_properties.author='Hocine Drioueche';doc.core_properties.title='Manuel de formation métier — Approvisionnement énergétique'
    doc.core_properties.subject='Électricité et gaz en Suisse — Business Analysis — EnergySupply AI'
    doc.core_properties.keywords='énergie, formation, Business Analyst, Suisse, portefeuille, RAG'
    doc.add_paragraph('PARCOURS DE FORMATION',style='Subtitle');doc.add_paragraph('Approvisionnement\nénergétique',style='Title')
    p=doc.add_paragraph('Électricité et gaz en Suisse\nBusiness Analysis et application à EnergySupply AI',style='Subtitle')
    doc.add_paragraph('Hocine Drioueche\nÉdition du 15 décembre 2026')
    doc.add_paragraph('15 chapitres • 60 exercices corrigés\nGlossaire français–anglais • Formulaire • Étude de cas\nCorrespondance avec 8 modules et 69 exigences')
    doc.add_paragraph('Des fondements physiques à l’analyse des décisions, avec des exemples entièrement fictifs et des sources identifiées.')
    doc.add_page_break();doc.add_heading('Sommaire',level=1)
    doc.add_paragraph('Les liens ouvrent les sections correspondantes. Le volet Navigation de Word permet également de parcourir les titres.')
    h1=[(i,value[1]) for i,(kind,value) in enumerate(blocks) if kind=='heading' and value[0]==1]
    for idx,title in h1:
        p=doc.add_paragraph();add_link(p,title,anchor=f'section_{idx}');p.paragraph_format.space_after=Pt(4)
    for idx,(kind,value) in enumerate(blocks):
        if kind=='heading':
            level,title=value
            if level==1:doc.add_page_break()
            p=doc.add_heading(re.sub(r'^\[([SP]\d+)\] ',r'\1 — ',title),level=min(level,3));bookmark(p,f'section_{idx}',idx+1)
            ref=re.match(r'^\[([SP]\d{2})\]',title)
            if ref:bookmark(p,'ref_'+ref[1],10000+idx)
        elif kind=='table':
            cols=len(value[0]);table=doc.add_table(rows=0,cols=cols);table.style='Light Shading Accent 1';table.autofit=False
            ratios={3:[.23,.25,.52],4:[.12,.25,.13,.50]}.get(cols,[1/cols]*cols)
            # Four-column quantitative tables need balanced widths; long requirement limits need more room.
            if cols==4 and value[0][0]!='Exigence':ratios=[1/cols]*cols
            for col,ratio in zip(table.columns,ratios):col.width=Cm(17*ratio)
            for row_idx,row in enumerate(value):
                cells=table.add_row().cells
                for cell,ratio,text in zip(cells,ratios,row):
                    cell.width=Cm(17*ratio);p=cell.paragraphs[0];inline_docx(p,text)
                    p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(3)
                    p.paragraph_format.line_spacing=1.03
                    for run in p.runs:run.font.size=Pt(9)
                    if row_idx==0:
                        for run in p.runs:run.bold=True
                properties=table.rows[-1]._tr.get_or_add_trPr();properties.append(OxmlElement('w:cantSplit'))
                if row_idx==0:properties.append(OxmlElement('w:tblHeader'))
            doc.add_paragraph().paragraph_format.space_after=Pt(2)
        elif kind=='figure':
            name,caption=value;doc.add_picture(str(SOURCE/'figures'/f'{name}.png'),width=Cm(16.7));doc.add_paragraph(caption,style='Caption')
        else:
            p=doc.add_paragraph(style='List Bullet' if kind=='bullet' else 'List Number' if kind=='number' else 'Normal');inline_docx(p,value)
    doc.save(SOURCE/f'{STEM}.docx')


def pdf_inline(text):
    text=escape(text)
    text=re.sub(r'\[([^\]]+)\]\((https?://[^\s]+)\)',r'<link href="\2" color="#126775">\1</link>',text)
    text=re.sub(r'\[([SP]\d{2})\]',r'<link href="#ref_\1" color="#126775">[\1]</link>',text)
    text=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',text)
    text=re.sub(r'`([^`]+)`',r'<i>\1</i>',text)
    return text


class ManualPDF(BaseDocTemplate):
    def afterFlowable(self,flowable):
        if isinstance(flowable,Paragraph) and hasattr(flowable,'manual_heading'):
            level,key,title=flowable.manual_heading
            self.canv.bookmarkPage(key)
            if level<=2:self.canv.addOutlineEntry(title,key,level-1,closed=True)
            if level==1:self.notify('TOCEntry',(0,title,self.page,key))


def build_pdf(blocks):
    for name,file in [('DV','DejaVuSans.ttf'),('DV-Bold','DejaVuSans-Bold.ttf'),('DV-Italic','DejaVuSansMono-Oblique.ttf'),('DV-BoldItalic','DejaVuSansMono-BoldOblique.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(FONT_DIR/file)))
    pdfmetrics.registerFontFamily('DV',normal='DV',bold='DV-Bold',italic='DV-Italic',boldItalic='DV-BoldItalic')
    styles=getSampleStyleSheet()
    body=ParagraphStyle('ManualBody',fontName='DV',fontSize=10.2,leading=15,spaceAfter=8,textColor=colors.HexColor(NAVY),splitLongWords=True)
    headings={1:ParagraphStyle('ManualH1',parent=body,fontName='DV-Bold',fontSize=21,leading=27,spaceBefore=4,spaceAfter=18,keepWithNext=True,textColor=colors.HexColor(TEAL)),
              2:ParagraphStyle('ManualH2',parent=body,fontName='DV-Bold',fontSize=13.3,leading=18,spaceBefore=12,spaceAfter=8,keepWithNext=True,textColor=colors.HexColor(TEAL)),
              3:ParagraphStyle('ManualH3',parent=body,fontName='DV-Bold',fontSize=10.6,leading=15,spaceBefore=9,spaceAfter=5,keepWithNext=True)}
    cell=ParagraphStyle('ManualCell',parent=body,fontSize=8,leading=11,spaceAfter=1)
    cellhead=ParagraphStyle('ManualCellHead',parent=cell,fontName='DV-Bold',textColor=colors.white)
    caption=ParagraphStyle('ManualCaption',parent=body,fontSize=8.3,leading=12,textColor=colors.HexColor('#425766'))
    title=ParagraphStyle('ManualTitle',parent=headings[1],fontSize=32,leading=41,spaceAfter=26)
    pdf=ManualPDF(str(SOURCE/f'{STEM}.pdf'),pagesize=(21*cm,29.7*cm),leftMargin=2*cm,rightMargin=2*cm,topMargin=2*cm,bottomMargin=1.9*cm,
                  title='Manuel de formation métier — Approvisionnement énergétique',author='Hocine Drioueche')
    frame=Frame(pdf.leftMargin,pdf.bottomMargin,pdf.width,pdf.height,id='body',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
    def page(canvas,document):
        canvas.saveState();canvas.setFont('DV',8);canvas.setFillColor(colors.HexColor('#425766'))
        if document.page>1:canvas.drawString(2*cm,28.5*cm,'ENERGYSUPPLY AI  |  FORMATION MÉTIER')
        canvas.drawString(2*cm,1.05*cm,'Hocine Drioueche • Édition du 15 décembre 2026');canvas.drawRightString(19*cm,1.05*cm,str(document.page));canvas.restoreState()
    pdf.addPageTemplates(PageTemplate(id='manual',frames=[frame],onPage=page))
    story=[Spacer(1,1.6*cm),Paragraph('PARCOURS DE FORMATION',headings[2]),Spacer(1,1*cm),Paragraph('Approvisionnement<br/>énergétique',title),Paragraph('Électricité et gaz en Suisse<br/>Business Analysis et application à EnergySupply AI',headings[2]),Spacer(1,.8*cm),Paragraph('Hocine Drioueche<br/>Édition du 15 décembre 2026',body),Spacer(1,1*cm),Paragraph('15 chapitres • 60 exercices corrigés<br/>Glossaire français–anglais • Formulaire • Étude de cas<br/>Correspondance avec 8 modules et 69 exigences',body),Spacer(1,.8*cm),Paragraph('Des fondements physiques à l’analyse des décisions, avec des exemples entièrement fictifs et des sources identifiées.',body),PageBreak(),Paragraph('Sommaire',headings[1])]
    toc=TableOfContents();toc.levelStyles=[ParagraphStyle('ManualTOC',parent=body,fontSize=9.5,leading=12,leftIndent=0,rightIndent=20,spaceBefore=0,spaceAfter=0)]
    story.append(toc)
    for idx,(kind,value) in enumerate(blocks):
        if kind=='heading':
            level,text=value
            if level==1:story.append(PageBreak())
            ref=re.match(r'^\[([SP]\d{2})\]',text)
            prefix=f'<a name="ref_{ref[1]}"/>' if ref else ''
            clean=re.sub(r'^\[([SP]\d+)\] ',r'\1 — ',text)
            p=Paragraph(prefix+escape(clean),headings[min(level,3)])
            if idx+1<len(blocks) and blocks[idx+1][0]=='table':
                p.keepWithNext=False
            # Bibliography H3 is kept out of the PDF outline to avoid skipped hierarchy.
            if level<=2:p.manual_heading=(level,f'section_{idx}',clean)
            story.append(p)
        elif kind=='table':
            n=len(value[0]);ratios={3:[.23,.25,.52],4:[.12,.25,.13,.50]}.get(n,[1/n]*n)
            if n==4 and value[0][0]!='Exigence':ratios=[1/n]*n
            rows=[[Paragraph(pdf_inline(t),cellhead if j==0 else cell) for t in row] for j,row in enumerate(value)]
            table=Table(rows,colWidths=[pdf.width*r for r in ratios],repeatRows=1,hAlign='LEFT')
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(TEAL)),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#F0F5F6'),colors.white]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.5,colors.HexColor(TEAL))]))
            story.extend([table,Spacer(1,10)])
        elif kind=='figure':
            name,text=value
            story.append(KeepTogether([Image(str(SOURCE/'figures'/f'{name}.png'),width=pdf.width,height=pdf.width*3.8/9),Paragraph(escape(text),caption),Spacer(1,8)]))
        else:
            prefix='• ' if kind=='bullet' else ''
            story.append(Paragraph(prefix+pdf_inline(value),body))
    pdf.multiBuild(story)


def main():
    figures=make_figures();blocks=parse_sources(figures);build_word(blocks);build_pdf(blocks)
    manifest={'created_utc':datetime.now(timezone.utc).isoformat(),'builder':'scripts/training/build_manual.py','pdf_layout':'Independent typesetting from the same Markdown manuscript; Word pagination may differ.','sources':{},'artifacts':{},'dependencies':{name:importlib.metadata.version(name) for name in ['python-docx','reportlab','matplotlib','numpy','pypdf']}}
    for p in sorted(SOURCE.glob('[0-9][0-9]_*.md')):manifest['sources'][p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    for ext in ['docx','pdf']:
        p=SOURCE/f'{STEM}.{ext}';manifest['artifacts'][p.name]={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    (SOURCE/'build_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(manifest['artifacts'],indent=2))


if __name__=='__main__':main()
