# --------------------------------------------------
# Australia Wildfire Dashboard (Part 2)
# --------------------------------------------------

import pandas as pd
import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px

# --------------------------------------------------
# Load and Prepare Dataset
# --------------------------------------------------

df = pd.read_csv("Historical_Wildfires.csv")

# Convert Date column to datetime
df['Date'] = pd.to_datetime(df['Date'])

# Extract Year and Month
df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month

# --------------------------------------------------
# Create Dash App
# --------------------------------------------------

app = dash.Dash(__name__)

# --------------------------------------------------
# App Layout
# --------------------------------------------------

app.layout = html.Div(
    children=[

        # ---------------- Title ----------------
        html.H1(
            "Australia Wildfire Analysis Dashboard",
            style={'textAlign': 'center'}
        ),

        # ---------------- Inputs ----------------
        html.Div(
            children=[

                html.Label("Select Region"),
                dcc.RadioItems(
                    id='region-radio',
                    options=[
                        {'label': region, 'value': region}
                        for region in sorted(df['Region'].unique())
                    ],
                    value=sorted(df['Region'].unique())[0],
                    inline=True
                ),

                html.Br(),
                html.Br(),

                html.Label("Select Year"),
                dcc.Dropdown(
                    id='year-dropdown',
                    options=[
                        {'label': year, 'value': year}
                        for year in sorted(df['Year'].unique())
                    ],
                    value=df['Year'].min(),
                    clearable=False
                )

            ],
            style={'padding': '20px'}
        ),

        # ---------------- Output Charts ----------------
        html.Div(
            children=[
                dcc.Graph(id='fire-area-pie'),
                dcc.Graph(id='fire-count-bar')
            ]
        )
    ]
)

# --------------------------------------------------
# Callback Function
# --------------------------------------------------

@app.callback(
    [
        Output('fire-area-pie', 'figure'),
        Output('fire-count-bar', 'figure')
    ],
    [
        Input('region-radio', 'value'),
        Input('year-dropdown', 'value')
    ]
)
def update_charts(selected_region, selected_year):

    # Filter dataset based on Region and Year
    filtered_df = df[
        (df['Region'] == selected_region) &
        (df['Year'] == selected_year)
    ]

    # Group by Month
    monthly_data = filtered_df.groupby('Month').agg({
        'Estimated_fire_area': 'mean',
        'Count': 'mean'
    }).reset_index()

    # Pie Chart: Monthly Average Estimated Fire Area
    pie_chart = px.pie(
        monthly_data,
        values='Estimated_fire_area',
        names='Month',
        title='Monthly Average Estimated Fire Area'
    )

    # Bar Chart: Monthly Average Fire Pixel Count
    bar_chart = px.bar(
        monthly_data,
        x='Month',
        y='Count',
        title='Monthly Average Count of Fire Pixels',
        labels={'Count': 'Average Pixel Count'}
    )

    return pie_chart, bar_chart

# --------------------------------------------------
# Run App
# --------------------------------------------------

if __name__ == '__main__':
    app.run(debug=True)
