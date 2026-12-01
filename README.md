# Лабораторна робота 14 — Domain Knowledge Hub «Метал-Деталь»

Предметна область: виробничий комплекс «Метал-Деталь», механічний цех, верстати з ЧПК,
виготовлення валів зі сталі 45. Графова база — Neo4j Aura.

## Структура
- `quality/profile_baseline.md`, `quality/metrics.json` — профіль якості та baseline-шаблон.
- `quality/dedup.py`, `quality/pairs_gold.csv` — entity resolution, 100 пар (50 dev / 50 test).
- `quality/conflicts.md` — реєстр суперечностей і рішення.
- `quality/shapes.ttl`, `quality/schema.json`, `quality/tests/` — правила якості.
- `.github/workflows/quality.yml` — CI gate.
- `quality/after_report.md` — шаблон порівняння до/після.
- `claims/claims.csv`, `llm_log/interactions.jsonl` — протокол LLM-експерта.

## Важливе про достовірність
Набір `quality/data/entities.json` і 100 пар є контрольним демонстраційним набором,
а не експортом приватної Neo4j Aura. Тому результати тестів на ньому не можна
подавати як вимірювання всієї бази. Перед здачею експортуйте вузли/документи з Neo4j
і корпусу ЛР11, замініть демонстраційні дані та запустіть вимірювання.

Метрики ЛР11 (faithfulness, context recall, abstention) не були доступні у вхідних
матеріалах цього пакета. У звіті залишено явні поля для внесення фактичних значень.
Не підставляйте вигадані числа.

## Запуск
```bash
python -m pip install -r requirements.txt
python quality/dedup.py --pairs quality/pairs_gold.csv --split test
pytest -q
python quality/profile.py --input quality/data/entities.json --out quality/metrics.json
```

## Підключення реального графа
Експортуйте потрібні вузли Neo4j Aura в JSON за форматом `quality/data/entities.json`.
Формат одного запису: `id`, `name`, `type`, `description`, `source`, `updated_at`.
Доступ до Aura виконується через змінні `NEO4J_URI`, `NEO4J_USERNAME`,
`NEO4J_PASSWORD`, `NEO4J_DATABASE`; секрети не комітити.

## Межі демонстрації
CI перевіряє локальні fixtures і правила. Для перевірки всієї Aura-бази потрібен
окремий export/import-крок або захищений CI secret. Unmerge у цьому пакеті показаний
як оборотна операція над JSON-записами зі збереженням provenance.
