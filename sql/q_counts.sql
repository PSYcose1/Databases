SELECT 'measurements' AS 'Название таблицы', COUNT(*) AS 'Число строк' FROM measurements
UNION ALL
SELECT 'devices_allowed', COUNT(*) FROM devices_allowed
UNION ALL
SELECT 'modes_allowed', COUNT(*) FROM modes_allowed;