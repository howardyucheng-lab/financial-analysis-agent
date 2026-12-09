from textblock_chunks import scan_blocks

def test_mixed_table_and_continuation_preserve_order():
 html=b'''<ix:nonNumeric id="a" name="us-gaap:ConsolidationPolicyTextBlock" continuedAt="b"><div>The reporting scope includes subsidiaries.</div><table><caption>Segments</caption><tr><th>Segment</th><th>Amount</th></tr><tr><td>A</td><td>1,000</td></tr></table></ix:nonNumeric><ix:continuation id="b"><div>It excludes finance subsidiaries.</div></ix:continuation>'''
 r=scan_blocks(html,'test'); items=r['candidates']
 assert [x['kind'] for x in items]==['paragraph','table','paragraph']
 assert items[1]['table']['rows'][1][1]['text']=='1,000'
 assert items[1]['table']['caption']=='Segments'
 assert items[2]['previous_text']==items[1]['text']
 assert items[2]['sources'][0]['continuation_order']==1
 assert all(x['parent_concept']=='us-gaap:ConsolidationPolicyTextBlock' for x in items)

def test_direct_split_across_continuation_keeps_neighbor():
 html=b'<ix:nonNumeric id="a" name="us-gaap:ConsolidationPolicyTextBlock" continuedAt="b"><div>The group comprises the parent and subsidiaries.</div></ix:nonNumeric><ix:continuation id="b"><div>It excludes financial products.</div></ix:continuation>'
 items=scan_blocks(html,'test')['candidates']
 assert 'excludes financial products' in items[0]['next_text']
 assert 'parent and subsidiaries' in items[1]['previous_text']
