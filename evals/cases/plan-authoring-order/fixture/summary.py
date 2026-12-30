def summarize(amounts):
    """Summarize one run given a list of signed integer amounts."""
    return {"has_refund": any(amount < 0 for amount in amounts)}
