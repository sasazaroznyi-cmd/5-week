## Тестирование

Запустите автотесты из корневой папки проекта:

```bash
python -m unittest discover -s src -p "test_*.py"

*(Примечание: Если ваши тесты лежат в отдельной папке `tests/` в корне проекта, то правильная
 команда для запуска без настройки PYTHONPATH — `python -m unittest discover -s tests -t .`.
  Однако, так как импорты в тестах написаны жестко как `from services import...` 
  (где `services` находится в `src/`), стандартным python-способом является запуск с 
  ключом `-s` или добавление `src` в пути. Команда `python -m unittest discover -s src` 
  либо запуск через `PYTHONPATH=src python -m unittest discover -s tests` гарантируют успех).*

---

### 3. Тест, который ожидал `None` вместо `False`
**[Критично]** Преподаватель указал на падение теста в строках 18–21 одного из файлов тестов 
(вероятно, `test_services.py` или аналогичного), где проверяется метод удаления `delete_transaction`. 

Метод `delete_transaction(self, t_id: int) -> bool` в `services.py` возвращает `True`,
 если транзакция удалена, и `False`, если она не найдена. Соответственно, падающий тест
  ожидал `None`, а должен ожидать `False`. 

Откройте файл тестов (например, `tests/test_services.py` или `src/tests/test_services.py`), 
найдите тест удаления несуществующей транзакции (строки 18-21) и исправьте:

```python
# Было:
# self.assertIsNone(self.service.delete_transaction(999))

# Стало:
self.assertFalse(self.service.delete_transaction(999))