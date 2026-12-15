"""Check training content coverage, worked arithmetic, links and generated files.

This validates document artifacts only and does not qualify operational energy
models, contracts or regulatory compliance.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from fontTools.ttLib import TTFont
from lxml import etree
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'docs/formation/metier_approvisionnement_energetique'
STEM='Manuel_formation_metier_EnergySupply_AI'


def verify(report_dir:Path):
    report_dir.mkdir(exist_ok=True,parents=True)
    files=sorted(SOURCE.glob('[0-9][0-9]_*.md'))
    content='\n'.join(p.read_text() for p in files)
    chapters=[p for p in files if 1<=int(p.name[:2])<=15]
    expected={f'C{chapter:02}.{exercise}' for chapter in range(1,16) for exercise in range(1,5)}
    questions=Counter(re.findall(r'^C\d{2}\.\d', '\n'.join(p.read_text() for p in chapters),re.M))
    answers=Counter(re.findall(r'^C\d{2}\.\d',(SOURCE/'16_corriges.md').read_text(),re.M))
    assert len(chapters)==15 and set(questions)==expected and set(answers)==expected
    assert set(questions.values())=={1} and set(answers.values())=={1}
    references=set(re.findall(r'^### \[([SP]\d{2})\]',content,re.M))
    citations=set(re.findall(r'\[([SP]\d{2})\]',content))
    assert citations<=references, citations-references
    external=json.loads((SOURCE/'sources.json').read_text())
    assert {s['id'] for s in external}=={s for s in references if s.startswith('S')}
    requirements=json.loads((ROOT/'config/requirements_traceability.json').read_text())['requirements']
    crosswalk=(SOURCE/'19_correspondance.md').read_text()
    covered=re.findall(r'^\| ((?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}) \|',crosswalk,re.M)
    assert len(covered)==69 and set(covered)=={r['id'] for r in requirements}
    glossary=sum(line.startswith('|') for line in (SOURCE/'17_glossaire.md').read_text().splitlines())-2
    assert glossary>=100
    assert len(re.findall(r'^\| SRC-\d{2}',crosswalk,re.M))==15
    # Original illustrative arithmetic. Decimal preserves the invoice rounding convention.
    D=Decimal
    amounts={
        'energy_quarter_hours_MWh':sum([2,4,3,1])*.25,
        'gas_MWh':float(D(12000)*D('.98')*D('11.2')/1000),
        'weighted_price':(40+3*100-20)/5,
        'expected_shortfall_60pct':(100+.6*20)/1.6,
        'invoice_HT':D(10000)*D('.20')+120+36,
        'go_allocated_MWh':sum(min(2500,x) for x in [1000,1600,3700,3700]),
        'case_spot_CHF':sum((q-9)*p for q,p in zip([10,12,8,14],[100,120,60,80])),
        'case_imbalance_CHF':sum((q-f)*p for q,f,p in zip([11,11,8,15],[10,12,8,14],[200,50,80,150])),
    }
    assert amounts['energy_quarter_hours_MWh']==2.5
    assert abs(amounts['gas_MWh']-131.712)<1e-10
    assert amounts['weighted_price']==64
    assert amounts['expected_shortfall_60pct']==70
    assert amounts['invoice_HT']==2156 and amounts['go_allocated_MWh']==7600
    assert amounts['case_spot_CHF']==800 and amounts['case_imbalance_CHF']==300
    vat=(amounts['invoice_HT']*D('.081')).quantize(D('.01'),rounding=ROUND_HALF_UP)
    assert vat==D('174.64') and amounts['invoice_HT']+vat==D('2330.64')
    assert 36*70+amounts['case_spot_CHF']+amounts['case_imbalance_CHF']==3620
    # All printed characters must exist in the embedded PDF body font.
    font=TTFont('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    supported=set().union(*(set(table.cmap) for table in font['cmap'].tables))
    unsupported={c for c in content if not c.isspace() and ord(c) not in supported}
    assert not unsupported, unsupported
    doc=Document(SOURCE/f'{STEM}.docx')
    assert len(doc.inline_shapes)==6 and len(doc.tables)>=15
    assert doc.core_properties.author=='Hocine Drioueche'
    with ZipFile(SOURCE/f'{STEM}.docx') as archive:
        xml=etree.fromstring(archive.read('word/document.xml'))
        namespaces={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        bookmarks={x.get('{'+namespaces['w']+'}name') for x in xml.findall('.//w:bookmarkStart',namespaces)}
        anchors={x.get('{'+namespaces['w']+'}anchor') for x in xml.findall('.//w:hyperlink',namespaces)}-{None}
        assert anchors<=bookmarks, anchors-bookmarks
        assert all('word/embeddings/' not in name for name in archive.namelist())
    reader=PdfReader(SOURCE/f'{STEM}.pdf')
    text='\n'.join(page.extract_text() for page in reader.pages)
    assert '\ufffd' not in text and 'PLACEHOLDER' not in text
    assert len(reader.pages)>50
    assert expected<=set(re.findall(r'C\d{2}\.\d',text))
    assert set(covered)<=set(re.findall(r'(?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}',text))
    assert all(f'{key} —' in text for key in references)
    readme_hash=hashlib.sha256((ROOT/'README.md').read_bytes()).hexdigest()
    baseline=json.loads((report_dir/'baseline.json').read_text())
    assert readme_hash==baseline['readme_sha256'],'README changed during training document work'
    summary={'result':'passed','scope':'Training document artifacts and illustrative calculations only',
             'chapters':15,'exercises':len(questions),'solutions':len(answers),'glossary_entries':glossary,
             'requirements':len(covered),'modules':len({r['module'] for r in requirements}),
             'source_families':15,'external_references':len(external),'project_references':len(references)-len(external),
             'manuscript_words':len(content.split()),'pdf_pages':len(reader.pages),'word_tables':len(doc.tables),
             'original_figures':len(doc.inline_shapes),'readme_sha256':readme_hash,'readme_unchanged':True,
             'illustrative_calculations':{k:str(v) for k,v in amounts.items()},
             'word_layout_check':'XML structure and links verified; no Word rendering engine available.',
             'pdf_layout_check':'Independent typesetting; visual samples recorded separately.'}
    (report_dir/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--report-dir',required=True,type=Path)
    verify(parser.parse_args().report_dir)
