# Hotel Bookings Dashboard

An interactive dashboard of bookings at one city hotel and one resort hotel in Portugal
(arrivals from July 2015 to August 2017). It shows who books, what they pay and who cancels.

**Student:** Abdul Naafay, BSES, 4th semester, Section B | **Course:** Exploratory Data Analysis | **Instructor:** Ali Hassan Sherazi

**Live dashboard:** https://abdul-naafay.streamlit.app

## Dataset
- File: `data/hotels.csv` (119,390 rows, 32 columns)
- Downloaded from: https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11
- Original source: Antonio, Almeida and Nunes (2019), "Hotel booking demand datasets", Data in Brief, https://doi.org/10.1016/j.dib.2018.11.126
- License: the article is published under CC BY 4.0. TODO: open the links and confirm the dataset's license.

## How to install
    pip install -r requirements.txt

## How to run
    streamlit run app.py

## Data cleaning
| Step | Result |
|---|---|
| Exact duplicate rows removed | 31,994 |
| Column dropped because over 50% was empty | `company` |
| Rows with no guests, a negative price or a price of 5,000+ removed | 168 |
| Three arrival columns joined into one date | `arrival_date` |
| Missing `children` filled with 0, missing `country` and `agent` marked "Unknown" | 0 missing cells left |
| Final size | 87,228 rows |

Limitation: the data has no booking ID, so some "duplicates" may be real, separate bookings.

## Main insights
1. TODO
2. TODO
3. TODO

## Files
- `app.py`: dashboard page, sidebar filters and layout
- `charts.py`: one function per chart
- `filters.py`: loading, cleaning and filtering
- `notebooks/analysis.ipynb`: exploratory data analysis
