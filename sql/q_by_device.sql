SELECT
    COALESCE(device, 'Нет данных') AS 'Прибор',
    COUNT(*) AS 'Число измерений',
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS 'Процент'
FROM measurements
GROUP BY device
ORDER BY COUNT(*) DESC;