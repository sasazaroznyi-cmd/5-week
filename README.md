# CLI-трекер расходов и доходов

Консольная утилита для учёта личных финансов. Позволяет добавлять доходы и расходы, просматривать статистику, экспортировать данные в CSV и импортировать из CSV.

## Установка

1. Клонируйте репозиторий (или скачайте архив).
2. Создайте виртуальное окружение:
   ```bash
   python -m venv venv
Активируйте его:

Windows: venv\Scripts\activate

macOS/Linux: source venv/bin/activate

Установите зависимости (если есть):

bash
pip install -r requirements.txt
Использование
Все команды выполняются из папки src/:

bash
# Добавить доход
python cli.py add income 5000 salary 2025-01-15 -c "Зарплата"

# Добавить расход
python cli.py add expense 300 food 2025-01-16 -c "Обед"

# Показать все транзакции
python cli.py list

# Показать транзакции за январь 2025
python cli.py list --start-date 2025-01-01 --end-date 2025-01-31

# Показать статистику
python cli.py stats

# Статистика за месяц
python cli.py stats --month 2025-01

# Топ-3 категорий по расходам
python cli.py top --n 3

# Удалить транзакцию по ID
python cli.py delete 1

# Экспорт в CSV
python cli.py export ../data/report.csv

# Импорт из CSV
python cli.py import ../data/import.csv
Тестирование
Запустите тесты из корневой папки:

bash
python -m unittest discover tests