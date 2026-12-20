"""Vue Streamlit locale dédiée au copilot ; aucune question persistée automatiquement."""
# ruff: noqa: E402
import asyncio
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from scripts.copilot.engine import Copilot, STATUS_TEXT
from scripts.dashboard.current import DashboardRepository
from scripts.dashboard.catalog import EvidenceError
from scripts.dashboard.freshness import render as render_freshness


def main():
    st.set_page_config(page_title='EnergySupply AI · Copilot', page_icon='⚡', layout='wide')
    st.title('Copilot énergétique')
    st.caption('PROTOTYPE INDÉPENDANT · DONNÉES PUBLIQUES ET SIMULATIONS · AUCUNE ACTION MÉTIER EXÉCUTÉE')
    st.write('Interroger les tables historiques et leurs compléments météo, monitoring et marchés actualisés. Les chiffres proviennent des outils déterministes ; les passages documentaires sont cités.')
    try:
        render_freshness(DashboardRepository())
    except EvidenceError:
        st.warning('Fraîcheur indisponible : le complément local est absent ou invalide. Les appels concernés restent suspendus.')
    with st.expander('Exemples et paramètres'):
        st.write('Couverture GO du scénario décalage saisonnier en 2027')
        st.write('Positions de la stratégie équilibrée du 2025-03-01 au 2025-03-07')
        st.write('Prévisions Suisse horizon 1 modèle persistence en 2025')
        st.write('Pourquoi les modèles de prévision ne sont-ils pas promus ?')
        st.write('Monitoring Neuchâtel horizon 1 en 2026')
        st.write('Prévisions météo NEU')
        st.write('Observations météo NEU du 2026-12-01 au 2026-12-08')
        st.write('Fraîcheur des données')
        st.write('Prix spot en 2026')
        st.write('Les demandes non couvertes ou ambiguës donnent lieu à une clarification. Les corpus et rapports restent locaux.')
    use_openai = st.checkbox('Planification OpenAI : transmettre la question et des méthodes générales originales', value=False, key='use_openai')
    st.caption('Mode local par défaut. OpenAI : deux appels au maximum, sans transmission des tables, des cotations ou des rapports métier. Ne saisir aucun secret.')
    question = st.text_area('Votre question', max_chars=1500, key='question')
    if st.button('Interroger', key='ask', type='primary'):
        try:
            with st.spinner('Recherche des preuves et appel des outils…'):
                result = asyncio.run(Copilot().ask({'question': question, 'mode': 'openai' if use_openai else 'local'}))
            st.session_state['last_report'] = result
        except Exception:
            st.session_state.pop('last_report', None)
            st.error('Copilot indisponible. Vérifier les preuves et le journal locaux ; aucune entrée brute affichée.')
    result = st.session_state.get('last_report')
    if result:
        if result['status'] != 'answered':
            st.info(STATUS_TEXT[result['status']])
        st.markdown(result['markdown'])
        st.caption(f"Appel : {result['request_id']} · {result['agent']}")
        st.download_button('Télécharger le rapport local', result['markdown'].encode('utf-8'),
                           file_name='energy_report_local.md', mime='text/markdown', key='download_report')
        with st.expander('Citations et traçabilité'):
            st.json(result['citations'])


if __name__ == '__main__':
    main()
