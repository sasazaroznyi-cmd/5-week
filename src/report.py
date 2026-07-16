from services import FinanceService


def top_categories(service: FinanceService, n: int = 3) -> list:
    # Получаем все транзакции напрямую
    transactions = service.get_all()

    # Считаем сумму расходов для каждой категории
    expense_totals = {}
    for t in transactions:
        if t.type == "expense":
            expense_totals[t.category] = expense_totals.get(t.category, 0.0) + t.amount

    # Сортируем по убыванию суммы расходов
    sorted_expenses = sorted(expense_totals.items(), key=lambda x: x[1], reverse=True)
    return sorted_expenses[:n]