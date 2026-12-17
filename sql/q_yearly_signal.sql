WITH yearly AS (
    SELECT
        exp_year,
        ROUND(AVG(signal_mv), 3) AS avg_signal,
        COUNT(*) AS cnt
    FROM measurements
    WHERE signal_mv IS NOT NULL AND quality_flag = 'valid'
    GROUP BY exp_year
),
ranked AS (
    SELECT
        exp_year,
        device,
        ROUND(AVG(signal_mv), 3) AS dev_signal,
        ROW_NUMBER() OVER (PARTITION BY exp_year ORDER BY AVG(signal_mv) DESC) AS rn
    FROM measurements
    WHERE signal_mv IS NOT NULL AND device IS NOT NULL AND quality_flag = 'valid'
    GROUP BY exp_year, device
)
SELECT
    y.exp_year AS 'Год',
    y.cnt AS 'Валидных измерений',
    y.avg_signal AS 'Средний сигнал, мВ',
    ROUND(y.avg_signal - LAG(y.avg_signal) OVER (ORDER BY y.exp_year), 3) AS 'Изменение к пред. году',
    r.device AS 'Лидер по сигналу',
    r.dev_signal AS 'Сигнал лидера, мВ'
FROM yearly y
LEFT JOIN ranked r ON y.exp_year = r.exp_year AND r.rn = 1
ORDER BY y.exp_year;