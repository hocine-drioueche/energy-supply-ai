"""Recherche lexicale locale reproductible sur une liste de documents épinglés."""
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from scripts.dashboard.catalog import ROOT, EvidenceError, contained_path


class Corpus:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.refresh()

    def refresh(self):
        try:
            raw = contained_path(self.root, 'config/copilot_corpus.json').read_bytes()
            config = json.loads(raw)
            if config['schema_version'] != 1 or config['distribution'] != 'local_only':
                raise EvidenceError('Corpus documentaire hors contrat.')
            self.config_sha256 = sha256(raw).hexdigest()
            chunks, hashes = [], {}
            for entry in config['documents']:
                name = entry['path']
                if (not name.startswith('docs/') or not name.endswith('.md') or 'investing' in name.lower()
                        or 'business_questions' in name or not entry['index_allowed']
                        or (entry['remote_allowed'] and name != 'docs/knowledge/copilot_methods.md')):
                    raise EvidenceError('Document non autorisé dans le corpus.')
                source = contained_path(self.root, name).read_bytes()
                if sha256(source).hexdigest() != entry['sha256']:
                    raise EvidenceError('Document du corpus altéré.')
                text = source.decode('utf-8')
                if re.search(r'rag_indexing_allowed:\s*false', text, re.I):
                    raise EvidenceError('Document exclu de l’indexation.')
                hashes[name] = entry['sha256']
                lines = text.splitlines()
                # Exclure les métadonnées YAML des passages, garder les numéros source.
                start = lines.index('---', 1) + 1 if lines and lines[0] == '---' else 0
                for first in range(start, len(lines), 10):
                    last = min(first + 16, len(lines))
                    passage = '\n'.join(lines[first:last])
                    if len(passage.strip()) < 50:
                        continue
                    chunk_id = sha256(f'{name}:{first + 1}:{last}:{entry["sha256"]}'.encode()).hexdigest()[:20]
                    chunks.append(dict(chunk_id=chunk_id, path=name, line_start=first + 1, line_end=last,
                        source_sha256=entry['sha256'], text=passage, domains=entry['domains'], scope=entry['scope'],
                        remote_allowed=entry['remote_allowed'],
                        distribution='local_only', evidence_type='project_document_not_regulatory_certification'))
            if not chunks or len(hashes) != len(config['documents']):
                raise EvidenceError('Corpus vide ou dupliqué.')
            self.chunks, self.hashes = chunks, hashes
            self.vectorizer = TfidfVectorizer(strip_accents='unicode', lowercase=True,
                                              ngram_range=(1, 2), sublinear_tf=True)
            self.matrix = self.vectorizer.fit_transform([chunk['text'] for chunk in chunks])
        except (OSError, KeyError, ValueError, UnicodeError) as error:
            if isinstance(error, EvidenceError):
                raise
            raise EvidenceError('Corpus local absent ou invalide.') from None

    def verify(self):
        config = contained_path(self.root, 'config/copilot_corpus.json').read_bytes()
        if sha256(config).hexdigest() != self.config_sha256:
            raise EvidenceError('Configuration de corpus modifiée.')
        for name, checksum in self.hashes.items():
            if sha256(contained_path(self.root, name).read_bytes()).hexdigest() != checksum:
                raise EvidenceError('Document du corpus altéré.')

    def search(self, question, domain, limit=3, *, remote_only=False):
        self.verify()
        scores = (self.matrix @ self.vectorizer.transform([question]).T).toarray().ravel()
        candidates = [i for i, chunk in enumerate(self.chunks) if domain in chunk['domains'] and scores[i] >= .025
                      and (not remote_only or chunk['remote_allowed'])]
        ranked = sorted(candidates, key=lambda i: (-float(scores[i]), self.chunks[i]['chunk_id']))[:limit]
        return [dict(self.chunks[i], score=round(float(scores[i]), 8)) for i in ranked]

    def citation_valid(self, chunk):
        self.verify()
        return any(all(chunk.get(key) == item[key] for key in ('chunk_id', 'path', 'line_start', 'line_end',
                                                              'source_sha256', 'text')) for item in self.chunks)
