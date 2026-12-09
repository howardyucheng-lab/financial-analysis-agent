from candidate_reduction import strategies

def row(text,method,concept='',path=None):
    return {'text':text,'sources':[{'method':method,'concept':concept,'section_path':path or []}]}

def test_conditional_fallback_and_special_definition():
    items=[row('basis text','ixbrl_textblock','us-gaap:ConsolidationPolicyTextBlock'),
           row('other basis','section_path',path=['Basis of Presentation']),
           row('segment text','section_path',path=['Segment Information']),
           row('special excluding X','existing_definition_format')]
    out=strategies(items);texts={r['text'] for r in out['C']}
    assert texts=={'basis text','segment text','special excluding X'}
    assert out['target_metadata_present']=={'consolidation_policy':True,'segment_disclosure':False}

def test_table_kept_in_review_and_not_mistaken_for_policy():
    items=[row('potential table definition','ixbrl_textblock','us-gaap:ScheduleOfSegmentReportingInformationBySegmentTextBlock')]
    out=strategies(items)
    assert out['table_review']==items
    assert out['target_metadata_present']['segment_disclosure'] is False
