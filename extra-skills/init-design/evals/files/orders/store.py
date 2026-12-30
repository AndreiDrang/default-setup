from datetime import datetime


def find_orders(status):
    """Return orders, optionally limited to one status."""
    return []


def load_order(number):
    return {'number': number, 'status': 'open', 'total': 0, 'placed': datetime(2026, 3, 5, 14, 30)}


def load_report(name):
    return []


def validate_refund(form):
    """Return messages by field name."""
    return {} if form.get('amount') else {'amount': 'enter an amount in EUR.'}
