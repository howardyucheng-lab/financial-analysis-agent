# S3 Company Graph

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	sec_acquisition(sec_acquisition)
	financial_validation(financial_validation)
	signal_screening(signal_screening)
	question_selection(question_selection)
	document_index_preparation(document_index_preparation)
	question_subgraph(question_subgraph)
	result_collection(result_collection)
	report_composer(report_composer)
	__end__([<p>__end__</p>]):::last
	__start__ --> sec_acquisition;
	document_index_preparation --> question_subgraph;
	financial_validation --> signal_screening;
	question_selection -.-> document_index_preparation;
	question_selection -.-> report_composer;
	question_subgraph --> result_collection;
	result_collection -.-> question_subgraph;
	result_collection -.-> report_composer;
	sec_acquisition --> financial_validation;
	signal_screening --> question_selection;
	report_composer --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc

```
