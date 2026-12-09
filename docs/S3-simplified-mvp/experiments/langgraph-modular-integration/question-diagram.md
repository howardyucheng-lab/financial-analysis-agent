# S3 Question Graph

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	r1(r1)
	objective_reconciliation(objective_reconciliation)
	retrieval(retrieval)
	review_setup(review_setup)
	mini(mini)
	sol(sol)
	authorization(authorization)
	r2_registry(r2_registry)
	r3(r3)
	registry_finalize(registry_finalize)
	final_answer_gate(final_answer_gate)
	final_answer(final_answer)
	question_result(question_result)
	__end__([<p>__end__</p>]):::last
	__start__ --> r1;
	authorization --> r2_registry;
	final_answer --> question_result;
	final_answer_gate -.-> final_answer;
	final_answer_gate -.-> question_result;
	mini -.-> authorization;
	mini -.-> r2_registry;
	mini -.-> sol;
	objective_reconciliation --> question_result;
	r1 -.-> objective_reconciliation;
	r1 -.-> retrieval;
	r2_registry -.-> r3;
	r2_registry -.-> registry_finalize;
	r3 --> registry_finalize;
	registry_finalize --> final_answer_gate;
	retrieval --> review_setup;
	review_setup -.-> mini;
	review_setup -.-> r2_registry;
	sol -.-> authorization;
	sol -.-> r2_registry;
	question_result --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc

```
