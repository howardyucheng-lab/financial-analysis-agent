"""Build the financial investigation workflow."""
from langgraph.graph import START, END, StateGraph


from financial_analysis_agent.agent.experiments.s2_evidence import answer_investigation
from financial_analysis_agent.agent.nodes import (
    check_scope, 
    import_financial_data, 
    check_data, 
    screen_financial_data)

from financial_analysis_agent.agent.state import AnalysisState
from financial_analysis_agent.agent.planner import PlanGenerator, plan_investigation, review_investigation_plan
from financial_analysis_agent.agent.experiments.s2_evidence import answer_investigation


def route_after_scope(state : AnalysisState):
    '''Route to the next node after the scope check. Return the status of the scope check.'''
    return state['scope_check']['status'] 


def route_after_data_check(state : AnalysisState):
    '''Route to the next node after the data check. Return the status of the data check.'''
    return state['data_check']['status']


#-------------------------------------------------------
def build_graph(client, generate_plan: PlanGenerator | None = None, *, rag_runner=None, question_bank=None, enable_supplement=True):
    if rag_runner is not None and generate_plan is None:
        raise ValueError("rag_runner requires an investigation plan generator.")

    def run_import(state: AnalysisState):
        '''Run the import node with the provided client. Return a State update with the import result.'''
        return import_financial_data(state, client)
    def run_answer(state: AnalysisState):
        '''Run the answer node with the provided RAG runner. Return a State update with the investigation result.'''
        return answer_investigation(state, rag_runner)
    #-------------------------------------------------------
    build = StateGraph(AnalysisState)
    
    #------------------------"add nodes"-------------------------------

    build.add_node('check_scope', check_scope)
    build.add_node('check_data', check_data)
    build.add_node('import_financial_data', run_import)   
    build.add_node('screen_financial_data', screen_financial_data)

    # ------------------------"add edges"-------------------------------
    build.add_edge(START, 'check_scope')
    
    build.add_conditional_edges(
        'check_scope',
        route_after_scope,
        {
            'ready': 'import_financial_data',
            'blocked': END,
        },
    )
    build.add_edge('import_financial_data', 'check_data')
    build.add_conditional_edges(
        'check_data',
        route_after_data_check,
        {
            'ready': 'screen_financial_data',
            'partial': 'screen_financial_data',
            'blocked': END,
        },
    )
    
    if generate_plan is None:
        build.add_edge('screen_financial_data', END)
        
    else:
        def run_planner(state: AnalysisState):
            '''Run the planner node with the provided plan generator. Return a State update with the investigation plan.'''
            return plan_investigation(state, generate_plan, question_bank=question_bank, enable_supplement=enable_supplement)
        
            #------------------------"add nodes"-------------------------------
        build.add_node('plan_investigation', run_planner)
            #------------------------"add edges"-------------------------------
        build.add_edge('screen_financial_data', 'plan_investigation')
        if rag_runner is None:
            build.add_edge("plan_investigation", END)
        else:
            def run_answer(state: AnalysisState):
                return answer_investigation(state, rag_runner)

            build.add_node("answer_investigation", run_answer)
            build.add_edge("plan_investigation", "answer_investigation")
            build.add_edge("answer_investigation", END)


    return build.compile()
