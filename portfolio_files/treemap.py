import pandas as pd
import numpy as np
import yfinance as yf
import plotly.express as px
from pathlib import Path

from .get_portfolio import create_df
from .profits_per_pos import make_dict_index_tran_per_pos, average_order_price
from .time_functions import find_today, find_tommorow
from .currency import give_ticker_eur_usd, decide_usd_eur
from .positions import find_all_positions, give_sorted_pos_dict

PROJECT_DIR = str(Path(__file__).resolve().parent.parent)

def give_insights(pos_dict_sorted: dict, total_buy_price: dict):
    """Gives a dict with all the positions and its profit in percentages"""
    df = pd.DataFrame()
    df['Positions'] = list(pos_dict_sorted.keys())
    df['Profit'] = [pos_dict_sorted[pos] - total_buy_price[pos] for pos in df['Positions']]
    df['Procentual profit'] = [df['Profit'][df['Positions'] == pos].item() / 
                total_buy_price[pos] if total_buy_price[pos] > 0 else 0 
                for pos in df['Positions']]
    df['Procentual profit'] = df['Procentual profit'] * 100
    return df

def create_data(df_file: str) -> pd.DataFrame:
        df = create_df(df_file)
        all_positions = find_all_positions(df)
        today = find_today()
        tomorrow = find_tommorow()
        ticker_uds_eur = give_ticker_eur_usd()
        usd_eur = decide_usd_eur(ticker_uds_eur)
        sorted_pos_dict = give_sorted_pos_dict(df, all_positions, start_date = today, end_date = tomorrow, usd_to_eur = usd_eur)

        transaction_per_pos = make_dict_index_tran_per_pos(df, all_positions)
        _, total_buy_price = average_order_price(df, transaction_per_pos)

        insights = give_insights(sorted_pos_dict, total_buy_price)
        insights["Current Value"] = [value for value in insights["Positions"].map(sorted_pos_dict)]
        insights = insights[insights["Current Value"] != 0]
        insights = insights[["Positions", "Current Value", "Profit", "Procentual profit"]]
        insights = insights.round(2)
        insights.sort_values(by=["Current Value"])
        return insights[["Positions", "Current Value", "Procentual profit"]]

def get_sectors(insights: pd.DataFrame):
    sector = dict()

    for pos in insights["Positions"]:
        ticker = yf.Ticker(pos)
        info = ticker.info
        sector_stock = info.get("sector")
        if sector_stock == None:
            sector_stock = "ETF"
        sector[pos] = sector_stock

    return sector

def create_treemap_png(insights: pd.DataFrame):
    """"""
    insights["Sectors"] = list(get_sectors(insights).values())

    fig = px.treemap(
                    insights, 
                    path=[px.Constant("all"), 'Sectors', "Positions"], 
                    values='Current Value',
                    color = 'Procentual profit',
                    color_continuous_scale='RdYlGn',
                    range_color=[-100, 100],
                    width=800,
                    height=800
                    )
    fig.update_layout(margin = dict(t=50, l=25, r=25, b=25))
    fig.write_image(PROJECT_DIR + '/figures/treemap/treemap.png')

def create_treemap(insights: pd.DataFrame):
    insights["Sectors"] = list(get_sectors(insights).values())

    fig = px.treemap(
        insights,
        path=[px.Constant("all"),'Sectors',"Positions"],
        values='Current Value',
        color='Procentual profit',
        color_continuous_scale='RdYlGn',
        range_color=[-100, 100]
    )

    fig.update_layout(margin=dict(t=50, l=25, r=25, b=25), autosize=True)

    fig.update_traces(
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Current Value: %{value:,.2f}<br>"
            "Profit: %{color:.2f}%"
        )
    )

    # Save as interactive HTML
    fig.write_html(
        PROJECT_DIR + '/figures/treemap/treemap.html',
        full_html=True,
        include_plotlyjs=True,
        config={'responsive': True}
    )

if __name__ == "__main__":
    print("Running heatmap.py")
    print("_____________________________________")
    insights = create_data(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
    create_treemap(insights)