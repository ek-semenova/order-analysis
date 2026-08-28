"""
Настройки проекта order_analysis.

Всё, что может меняться от запуска к запуску (пути, имена файлов,
критерий фильтрации), собрано здесь. Ни analyzer.py, ни run.py
не должны содержать таких значений внутри себя — только принимать
их как параметры.
"""

from pathlib import Path

# BASE_DIR — папка, где лежит сам config.py. Считаем пути от неё,
# а не от текущей рабочей директории: тогда скрипт работает одинаково,
# запущен ли он из своей папки или откуда-то ещё.
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"

REPORT_FILENAME = "summary_report.csv"
LOG_FILENAME = "errors.log"

# Критерий фильтрации заказов
STATUS_COLUMN = "status"
STATUS_VALUE = "Delivered"

# Колонка с суммой заказа
AMOUNT_COLUMN = "total_amount"

# Колонки, обязательные для корректной обработки файла.
# Если их нет — файл считается повреждённым.
REQUIRED_COLUMNS = [STATUS_COLUMN, AMOUNT_COLUMN]
