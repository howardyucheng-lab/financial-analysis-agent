"""Search eligible filing passages and preserve their source locators."""


def select_eligible(passages, ticker, cutoff):
    '''Return matching records that meet the cutoff.'''
    eligible = []

    for passage in passages:
        if passage["ticker"] == ticker and passage["filing_date"] <= cutoff:
            eligible.append(passage)

    return eligible


def search_passages(passages, query):
    '''Return matching passages for the query.'''
    words = query.lower().split()
    matches = []

    for passage in passages:
        passage_text = passage["text"].lower()

        for word in words:
            if word in passage_text:
                matches.append(passage)
                break

    return matches


def search_filing(passages, ticker, cutoff, query):
    """Return matching passages for the company and inclusive filing cutoff."""
    
    eligible = select_eligible(passages, ticker, cutoff)
    return search_passages(eligible, query)
