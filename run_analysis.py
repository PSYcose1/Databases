from pathlib import Path
import sqlite3
import html
import matplotlib.pyplot as plt
import pandas as pd

DB_URI = Path("data/database.sqlite").resolve().as_uri() + "?mode=ro"
SQL_DIR = Path("sql")
OUT_DIR = Path("output")
OUT_DIR.mkdir(exist_ok=True)


def get_ro_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_URI, uri=True)
    conn.execute("PRAGMA query_only = ON;")
    return conn


def run_sql_file(conn: sqlite3.Connection, sql_path: Path) -> tuple[str, pd.DataFrame]:
    sql_text = sql_path.read_text(encoding="utf-8").strip()
    df = pd.read_sql_query(sql_text, conn)
    return sql_text, df


def save_html_table(title: str, sql_text: str, df: pd.DataFrame, out_file: Path) -> None:
    table_html = df.to_html(index=False, border=0, classes="data-table")
    page = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 24px; color: #1f2937; }}
  h1 {{ font-size: 20px; margin-bottom: 8px; }}
  pre {{ background: #f3f4f6; padding: 12px; border-radius: 6px; overflow-x: auto; font-size: 13px; }}
  table.data-table {{ border-collapse: collapse; margin-top: 16px; width: 100%; max-width: 960px; }}
  table.data-table th, table.data-table td {{ border: 1px solid #d1d5db; padding: 8px 12px; text-align: left; }}
  table.data-table th {{ background: #e5e7eb; }}
  table.data-table tr:nth-child(even) {{ background: #f9fafb; }}
</style>
</head>
<body>
  <h1>{html.escape(title)}</h1>
  <pre>{html.escape(sql_text)}</pre>
  {table_html}
</body>
</html>
"""
    out_file.write_text(page, encoding="utf-8")


def main() -> None:
    conn = get_ro_connection()
    try:
        sql_q1, df_q1 = run_sql_file(conn, SQL_DIR / "q_counts.sql")
        save_html_table("Число строк в таблицах", sql_q1, df_q1, OUT_DIR / "counts.html")

        sql_q2, df_q2 = run_sql_file(conn, SQL_DIR / "q_by_device.sql")
        save_html_table("Распределение по приборам", sql_q2, df_q2, OUT_DIR / "by_device.html")

        sql_q3, df_q3 = run_sql_file(conn, SQL_DIR / "q_yearly_signal.sql")
        save_html_table("Динамика сигнала по годам", sql_q3, df_q3, OUT_DIR / "yearly_signal.html")

        # Систематическая выборка (каждая 25-я строка) для гистограммы сигнала
        sample_sql = """
        SELECT signal_mv
        FROM measurements
        WHERE signal_mv IS NOT NULL AND quality_flag = 'valid' AND (meas_id % 25) = 0;
        """
        df_sample = pd.read_sql_query(sample_sql, conn)
        plt.figure(figsize=(8, 5))
        plt.hist(df_sample["signal_mv"], bins=30, edgecolor="black", alpha=0.75)
        plt.title("Распределение валидного сигнала (систематическая выборка)")
        plt.xlabel("Сигнал, мВ")
        plt.ylabel("Количество")
        plt.tight_layout()
        plt.savefig(OUT_DIR / "signal_hist.png", dpi=150)
        plt.close()

        # График динамики среднего сигнала по годам
        plt.figure(figsize=(8, 5))
        plt.plot(df_q3["Год"], df_q3["Средний сигнал, мВ"], marker="o")
        plt.title("Средний валидный сигнал по годам")
        plt.xlabel("Год")
        plt.ylabel("Средний сигнал, мВ")
        plt.grid(True, linestyle="--", alpha=0.4)
        plt.tight_layout()
        plt.savefig(OUT_DIR / "yearly_signal_trend.png", dpi=150)
        plt.close()
    finally:
        conn.close()

    print("Готово: таблицы и графики сохранены в output/")


if __name__ == "__main__":
    main()