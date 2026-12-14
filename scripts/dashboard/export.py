"""Exports locaux déterministes, provenance et protection des tableurs."""
from datetime import datetime
from io import BytesIO
import json
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
import pandas as pd

NUMERIC = re.compile(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\Z')


def safe_csv_text(value):
    text = '' if pd.isna(value) else str(value)
    stripped = text.lstrip()
    if text.startswith(('\t', '\r', '\n')) or (stripped.startswith(('=', '+', '-', '@')) and not NUMERIC.fullmatch(stripped)):
        return "'" + text
    return text


def export_csv(frame, metadata, filters):
    data = frame.copy()
    context = dict(__dataset=metadata['dataset'], __scope=metadata['scope'], __unit=metadata['unit'],
                   __limitation=metadata['limitation'], __source_run=metadata['run'],
                   __source_artifact=metadata['artifact'], __source_sha256=metadata['table_sha256'],
                   __manifest_sha256=metadata['manifest_sha256'],
                   __filters=json.dumps(filters, ensure_ascii=False, sort_keys=True, default=str))
    for key, value in context.items():
        data[key] = value
    data = data.map(safe_csv_text)
    return data.to_csv(index=False, lineterminator='\n').encode('utf-8-sig')


def export_workbook(frame, metadata, filters):
    book = Workbook()
    data_sheet = book.active
    data_sheet.title = 'Selection'
    data_sheet.append(list(frame.columns))
    for row in frame.itertuples(index=False, name=None):
        data_sheet.append(['' if pd.isna(value) else str(value) for value in row])
    context = dict(metadata, filters=json.dumps(filters, ensure_ascii=False, sort_keys=True, default=str),
                   exported_records=len(frame), missing_values='empty string; never imputed',
                   cell_types='text; explicit numeric conversion required')
    evidence = book.create_sheet('Contexte')
    evidence.append(['parameter', 'value'])
    for key, value in sorted(context.items()):
        evidence.append([key, str(value)])
    for sheet in book:
        sheet.freeze_panes = 'A2'
        sheet.auto_filter.ref = sheet.dimensions
        for column in sheet.columns:
            sheet.column_dimensions[column[0].column_letter].width = min(max(len(str(column[0].value)) + 2, 16), 48)
            for cell in column:
                # Force le type texte, même pour les chaînes commençant par « = ».
                cell.data_type = 's'
        for cell in sheet[1]:
            cell.font = Font(color='FFFFFF', bold=True)
            cell.fill = PatternFill('solid', fgColor='007F75')
    book.properties.creator = 'EnergySupply AI'
    book.properties.title = 'Selection locale avec provenance et limites'
    book.properties.created = book.properties.modified = datetime(2000, 1, 1)
    stream = BytesIO()
    book.save(stream)
    target = BytesIO()
    with ZipFile(BytesIO(stream.getvalue())) as source, ZipFile(target, 'w', compression=ZIP_DEFLATED) as archive:
        for name in sorted(source.namelist()):
            content = source.read(name)
            if name == 'docProps/core.xml':
                content = re.sub(rb'(<dcterms:(?:created|modified)\b[^>]*>)[^<]*(</dcterms:(?:created|modified)>)',
                                 rb'\g<1>2000-01-01T00:00:00Z\g<2>', content)
            info = ZipInfo(name, date_time=(2000, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o600 << 16
            archive.writestr(info, content, compress_type=ZIP_DEFLATED, compresslevel=9)
    return target.getvalue()
