// Запустити в Neo4j Aura Query. Підлаштувати назви labels/properties під фактичну схему.
MATCH (n) RETURN count(n) AS node_count;
MATCH ()-[r]->() RETURN count(r) AS relationship_count;

// Вузли без provenance (підставити актуальні labels, якщо source не універсальний).
MATCH (n)
WHERE n.source IS NULL
RETURN labels(n) AS labels, n.name AS name, elementId(n) AS element_id
LIMIT 100;

// Дублікати за нормалізованою назвою та label.
MATCH (n)
WITH labels(n) AS entity_type, toLower(trim(n.name)) AS normalized_name, collect(n) AS nodes
WHERE normalized_name IS NOT NULL AND size(nodes) > 1
RETURN entity_type, normalized_name, [x IN nodes | elementId(x)] AS ids, size(nodes) AS count
ORDER BY count DESC;

// Потенційна суперечність: один активний верстат має більше одного активного стану.
// Перейменувати properties відповідно до фактичної моделі.
MATCH (e:Equipment)
WHERE e.status = 'available' AND e.status = 'maintenance'
RETURN e;
