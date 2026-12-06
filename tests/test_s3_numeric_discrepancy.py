from financial_analysis_agent.agent.experiments.s3_summary import classify_numeric_discrepancy


def metric(**updates):
    return {"metric_id":"REV_YOY", "value":"2.79", "unit":"%",
            "period":"FY2025 vs FY2024", "accounting_basis":"consolidated revenue",
            "source_fact_ids":["xbrl:1"], **updates}


def disclosure(**updates):
    return {"value":"3", "unit":"%", "period":"FY2025 vs FY2024",
            "accounting_basis":"consolidated revenue", "evidence_id":"p0407",
            "source_url":"sec", "precision":"1", **updates}


def test_rounded_approximate_revenue_is_consistent_with_python_metric():
    result=classify_numeric_discrepancy(metric(),disclosure())
    assert result["classification"]=="rounding_difference"
    assert result["unconfirmed"] is False


def test_accounting_scope_difference_stays_unconfirmed():
    result=classify_numeric_discrepancy(metric(),disclosure(accounting_basis="international segment revenue"))
    assert result["classification"]=="scope_mismatch"
    assert result["unconfirmed"] is True


def test_unexplained_difference_stays_unconfirmed():
    result=classify_numeric_discrepancy(metric(),disclosure(value="4",precision="0.1"))
    assert result["classification"]=="unexplained_difference"
    assert result["unconfirmed"] is True


def test_missing_metadata_prevents_forced_comparison():
    result=classify_numeric_discrepancy(metric(),disclosure(precision=None))
    assert result["classification"]=="insufficient_metadata"
    assert result["unconfirmed"] is True


def test_debt_cash_flow_and_carrying_amount_are_different_scopes():
    debt=metric(metric_id="DEBT_CHANGE",value="506.4",unit="USD million",
                period="FY2025 vs FY2024",accounting_basis="ending carrying amount including current portion")
    cash=disclosure(value="498.5",unit="USD million",period="FY2025",
                    accounting_basis="net issuance proceeds less repayments",precision="0.1")
    result=classify_numeric_discrepancy(debt,cash)
    assert result["classification"]=="scope_mismatch"
    assert result["unconfirmed"] is True
