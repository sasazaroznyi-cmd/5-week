from datetime import datetime

def validate_type(t):
    return t in ('income', 'expense')

def validate_amount(amount):
    try:
        a = float(amount)
        return a > 0
    except ValueError:
        return False

def validate_category(cat):
    return isinstance(cat, str) and cat.strip() != ""

def validate_date(date_str):
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False

def validate_comment(comment):
    return comment is None or isinstance(comment, str)