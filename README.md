# Stock portfolio tracker

This GitHub project is a small side project I created for fun: a stock portfolio tracker. The main purpose of the application is to provide insights into portfolio performance compared to major ETFs and market indices, as well as provide additional information through various visualisations.

The project is intended for educational and personal use only and is mainly hosted on GitHub as a backup of the source code. An example of what the main page of the application looks like can be seen in the image below.

![screenshot](example_image.png)

## Features
- **Performance overview**
- **Performance comparison** Visualization of performance compared to certain indexes.
- **Position overview**
- **Portfolio visualisations:** Visualise portfolio composition using pie charts and treemaps.
- **Profit and loss tracking:** Monitor unrealised and realised profit/loss, as well as associated costs.
- **Transaction management:** Add transactions manually or import transactions.

## Future improvements and small bugs

- Stock split handling
- Better cache
- Equilize the performance of the start to 0, using the stock price instead of the transactional buy price
- Adding a requirements.txt

## Used technology
This project was developed using the following technologies and libraries:

- **Python:** Main and only programming language used for application development.
- **Pandas:** Used for data manipulation and portfolio analysis.
- **Matplotlib & plotly:** Used for creating charts and visualising portfolio performance.
- **yfinance:** Used for retrieving historical stock market data.
- **sqlite3:** Used for working with a database.
- **PySide6:** Used for building a application in Python.
