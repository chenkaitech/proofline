def refund_cents(original_cents, units, returned):
    return (original_cents * returned + units // 2) // units


def ledger_entries(event_ids):
    return len(event_ids)


def receipt_total(items):
    return sum(items)
