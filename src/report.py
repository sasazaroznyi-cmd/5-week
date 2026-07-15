from services import FinanceService

def top_categories(service: FinanceService, n: int = 3) -> list:
    stats = service.get_statistics()
    expenses = [(cat, -amount) for cat, amount in stats['by_category'].items() if amount < 0]
    expenses.sort(key=lambda x: x[1], reverse=True)
    return expenses[:n]