from context_builder import build,assemble

def test_groups_order_and_table_values_preserved_in_omissions():
 s={'accession':'a','concept':'x','parent_textblock':'b','location':'one','continuation_order':0,'event_order':0}
 first={'sources':[s],'kind':'paragraph','text':'subject'}
 t={'sources':[{**s,'location':'two','continuation_order':1,'event_order':1}],'kind':'table','text':'table','table':{'caption':'Segments','rows':[[{'text':'Year','rowspan':'1','colspan':'1'},{'text':'2025','rowspan':'1','colspan':'1'},{'text':'1,000','rowspan':'1','colspan':'1'}]]}}
 groups,warnings=build([t,first]); assert groups[0]['events'][0]['text']=='subject'
 cells=groups[0]['events'][1]['rows'][0];assert cells[1]['text']=='2025' and cells[2]['text']=='1,000'
 assert warnings==[]
 assert not assemble(groups,[{'text':'subject','sources':[{'method':'existing_definition_format'}]}])['additional_definition_candidates']
