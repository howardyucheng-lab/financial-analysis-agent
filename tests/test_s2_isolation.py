import numpy as np
import pytest

from financial_analysis_agent.agent import evidence as formal
from financial_analysis_agent.agent.experiments import s2_evidence as s2


def test_s2_review_is_explicit_and_formal_rag_has_no_review_hook():
    passage = {'id': 'p1', 'ticker': 'SBUX', 'accession': 'a',
               'filing_date': '2025-11-14', 'text': 'Inventory affected cash flow.'}
    vectors = np.array([[1.0, 0.0]])
    query = lambda _: [1.0, 0.0]
    calls = []

    def review(question, passages, financial_context):
        calls.append(question)
        return s2.AttributionBatch(items=[s2.AttributionReview(
            outcome='Cash flow changed', factor='Inventory',
            scope='one_of_multiple_factors', evidence_ids=['p1'], reason='Test')],
            omitted_relevant=False, omission_note='')

    def claim_review(claims, rows):
        assert rows[0]['source_records'][0]['id'] == 'p1'
        return [s2.ClaimScopeReview(claim_id='claim_1', attribution_ids=['attr_1'],
                                   status='consistent', reason='Test')]

    def answer(payload):
        return s2.EvidenceAnswer(claims=[s2.EvidenceClaim(
            kind='reported', claim='Inventory was a factor.', evidence_ids=['p1'])],
            open_questions=[])

    args = ('Why?', [passage], vectors, 'SBUX', '2025-11-14', query, answer)
    result = s2.run_rag(*args, review_attributions=review, review_claim_scopes=claim_review)
    assert calls == ['Why?']
    assert result['attribution_review']['items'][0]['scope'] == 'one_of_multiple_factors'
    assert result['claim_scope_review']['items'][0]['status'] == 'consistent'
    assert result['evidence'][0]['id'] == 'p1'

    calls.clear()
    plain = formal.run_rag(*args)
    assert not calls
    assert 'attribution_review' not in plain and 'claim_scope_review' not in plain
    assert plain['answer']['claims'][0]['evidence_ids'] == ['p1']
    with pytest.raises(TypeError):
        formal.run_rag(*args, review_attributions=review)


def test_formal_graph_and_s2_graph_use_their_own_evidence_handlers():
    from financial_analysis_agent.agent import graph
    from financial_analysis_agent.agent.experiments import s2_graph

    assert graph.answer_investigation is formal.answer_investigation
    assert s2_graph.answer_investigation is s2.answer_investigation


def test_experimental_graph_handler_retains_review_results():
    state = {'investigation_plan': {'items': [{'question': 'Why?'}]},
             'ticker': 'SBUX', 'filed_on_or_before': '2025-11-14'}
    def fake_runner(question, ticker, cutoff):
        return {'evidence': [], 'answer': {'claims': [], 'open_questions': []},
                'attribution_review': {'items': [], 'omitted_relevant': False},
                'claim_scope_review': {'items': [], 'review_status': 'no_claims'}}
    result = s2.answer_investigation(state, fake_runner)['investigation_result']['items'][0]
    assert result['attribution_review']['omitted_relevant'] is False
    assert result['claim_scope_review']['review_status'] == 'no_claims'
