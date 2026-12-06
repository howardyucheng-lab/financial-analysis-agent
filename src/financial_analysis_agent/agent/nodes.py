
from datetime import datetime
from financial_analysis_agent.agent.state import AnalysisState
from financial_analysis_agent.tools.signal_details import screen_with_details


def check_scope(state: AnalysisState):
    '''Check that the request inputs are valid and sufficient to proceed with the workflow. 
    Return a State update with a scope_check result.'''
    
    ticker = state['ticker'].strip().upper()
    reasons=[]
    missing_data =[]
    
    
    if not ticker:
        reasons.append("Ticker is required.")
        missing_data.append("ticker")
    
    if state['previous_year'] >= state['current_year']:
        reasons.append("Previous year must be before current year.")
        
    if state['analysis_goal'] != 'earnings_quality':
        reasons.append('Only "earnings quality" analysis goal is supported.')
        
    cutoff = state['filed_on_or_before']
    
    if not cutoff.strip():
        reasons.append('A filing cutoff date is required.')
        missing_data.append('filed_on_or_before')
    else:
        try:
            parsed_cutoff = datetime.strptime(cutoff, "%Y-%m-%d")
        
            if parsed_cutoff.date().isoformat()!= cutoff:
                reasons.append('Filing cutoff date must be in YYYY-MM-DD format.')
        except ValueError:
            reasons.append('The filing cutoff date must be a valid date')

    return{
        'ticker': ticker,
        'scope_check': {
            'status': 'blocked' if reasons else 'ready',
            'checked_stage': 'scope',
            'reasons': reasons,
            'missing_data': missing_data,
            'limitations': [],
        },
    }

def import_financial_data(state, client):
    '''Import financial data from the SEC Company Facts API. Return a State update with the import result.'''
    # TODO: Read inputs, call the client and return a State update.
    ticker =state["ticker"]
    years =(state["previous_year"], state["current_year"])
    cutoff = state["filed_on_or_before"]
    
    result = client.annual_facts_partial(
        ticker, 
        years,
        filed_on_or_before=cutoff)
    
    return {'import_result': result}


def check_data(state: AnalysisState):
    '''Check the availability of the imported financial data. Return a State update with the check result.'''
    # TODO: Read the import result, classify availability and return a State update.
    imported = state["import_result"]
    missing_data = []
    reasons = []
    limitations = []
    
    for gap in imported.missing:
        missing_data.append(f"{gap.fiscal_year}:{gap.name}")
    
    if not imported.facts:
        status = "blocked"
        reasons.append("No financial facts are available for screening.")
        
    elif missing_data:
        status = "partial"
        reasons.append("Some requested financial facts are missing.")
        limitations.append(
            "Comparisons that require missing facts may be unavailable."
        )
    else: 
        status = "ready"
        
    return {
        "data_check": {
            "status": status,
            "checked_stage":"financial_data",
            "missing_data": missing_data,
            "reasons": reasons,
            "limitations": limitations,
        }
    }
    
def screen_financial_data(state: AnalysisState):
    '''Screen the imported financial data for signals. Return a State update with the screening report.'''
    imported = state["import_result"]
    
    report = screen_with_details(
        facts = imported.facts,
        ticker = state["ticker"],
        previous_year = state["previous_year"],
        current_year = state["current_year"],
    )
    return {"screening_report": report}
