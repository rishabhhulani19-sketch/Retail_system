import sqlite3
import matplotlib
matplotlib.use("Agg")  # Windows માં GUI ક્રેશ અટકાવવા માટે

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from database import get_connection


def plot_top_selling_products(top_n=5):
    conn: sqlite3.Connection | None = None
    try:
        conn = get_connection()
        query = """
            SELECT p.name AS Product, 
                   COALESCE(SUM(s.quantity), 0) AS Units_Sold, 
                   COALESCE(SUM(s.total_price), 0) AS Revenue
            FROM sales s
            JOIN products p ON s.product_id = p.product_id
            GROUP BY p.name
            ORDER BY Units_Sold DESC
            LIMIT ?
        """
        df = pd.read_sql_query(query, conn, params=[int(top_n)])

        if df.empty:
            print("હજુ સુધી વેચાણનો કોઈ ડેટા ઉપલબ્ધ નથી.")
            return

        df["Product"] = df["Product"].astype(str)
        units = pd.Series(pd.to_numeric(df["Units_Sold"], errors="coerce"))
        df["Units_Sold"] = units.fillna(0).astype(int)

        print("\nસૌથી વધુ વેચાતી પ્રોડક્ટ્સ:\n", df.to_string(index=False))

        # noinspection SpellCheckingInspection
        sns.set_theme(style="whitegrid")
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.barplot(
            data=df,
            x="Product",
            y="Units_Sold",
            hue="Product",
            palette="viridis",
            legend=False,
            ax=ax
        )
        ax.set_title(f"Top {top_n} Selling Products")
        ax.set_xlabel("Product")
        ax.set_ylabel("Total Units Sold")
        plt.tight_layout()
        plt.savefig("top_selling_products.png")
        plt.close(fig)

        print("\nચાર્ટ 'top_selling_products.png' તરીકે સેવ થઈ ગયો છે.")

    except PermissionError:
        print("[File Error] 'top_selling_p  roducts.png' ફાઇલ ખુલ્લી છે. પહેલાં તેને બંધ કરો અને ફરી ટ્રાય કરો.")
    except Exception as e:
        print(f"[Analytics Error] ચાર્ટ બનાવવામાં સમસ્યા આવી: {e}")
    finally:
        if conn is not None:
            conn.close()
            conn.close()