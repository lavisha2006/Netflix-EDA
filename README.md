# 🎬 Netflix Titles — Data Cleaning & Exploratory Data Analysis (Pandas)

An end-to-end data-cleaning and EDA project on **8,807 Netflix Movies & TV Shows**.
The raw data is audited, cleaned with a reproducible pipeline, enriched with new features and then explored to answer questions about the catalogue's growth, geography, genres, ratings and formats.

**Tech stack:** Python · Pandas · NumPy · Matplotlib · Seaborn · Jupyter

---

## 📌 Project highlights

- Audited the dataset and documented **7 data-quality issues** (missing values, shifted columns, whitespace, mixed-unit fields, multi-valued text columns...).
- Built a reusable cleaning pipeline (`src/clean_data.py`) producing **19 new analysis-ready features** (31 columns total) — and verified that the notebook output matches the script exactly (`assert_frame_equal`).
- Produced **13 visualisations** covering time-series, distributions, heatmaps and simple text analysis.
- Turned the analysis into concrete, number-backed findings (see below).

## 🧹 Data cleaning summary

| Problem | Fix |
|---|---|
| `director` (30%), `country` (9%), `cast` (9%) missing | Labelled `"Unknown"` instead of dropping rows (would lose up to 30% of data) |
| 3 rows with runtime (`"74 min"`) stored in `rating`, `duration` empty | Moved value to `duration`; rating set to unknown |
| `date_added` stored as text with stray whitespace (88 rows) | Stripped + parsed to `datetime`; derived `year_added`, `month_name`, `weekday_added`. 10 missing dates left as `NaT` |
| `duration` mixes `"90 min"` and `"2 Seasons"` | Split into numeric `movie_minutes` and `tv_seasons` |
| Comma-separated `country`, `listed_in`, `cast`, `director` | Converted to lists + `primary_country`, `primary_genre`, `cast_size`... |
| 14 maturity-rating codes across TV/film systems | Grouped into `rating_group` (Kids / Older Kids / Teens / Adults / Unrated) |
| Duplicates | Checked on `show_id` and (title, type, year) — none found |

New features: `year_added`, `month_added`, `month_name`, `weekday_added`, `movie_minutes`, `tv_seasons`, `rating_group`, `country_list`, `primary_country`, `n_countries`, `genre_list`, `primary_genre`, `n_genres`, `cast_list`, `cast_size`, `director_list`, `years_to_netflix`, `title_length`, `description_words`.

## 🔎 Key findings

1. **Movie-heavy catalogue:** 70% Movies (6,131) vs 30% TV Shows (2,676).
2. **Hyper-growth then plateau:** yearly additions grew from 82 (2015) to 2,016 (2019). Movie additions then declined while TV additions stayed flat.
3. **Fresh content:** ~71% of titles were released in 2015 or later; ~63% reached Netflix within 2 years of release.
4. **Going global:** the share of new titles with a US credit fell from ~72% (2015) to ~39% (2018). India is the #2 content source (~12% of titles), and 92% of its titles are movies.
5. **Adult-skewed:** TV-MA and TV-14 make up ~61% of titles; ~45% of titles target adults.
6. **Short formats:** median movie length is 98 min (and shrinking: ~109 min for late-1990s releases vs ~95 min for 2015–19); 67% of TV shows have just one season.
7. **Country fingerprints:** 63% of India's titles are Dramas, Japan is Action/anime-led, South Korea is 74% TV shows, the UK leads on Documentaries.
8. **Data gaps matter:** 30% of titles lack a director, so director rankings should be read with caution.

### Selected visuals

| | |
|---|---|
| ![Titles added per year](images/02_titles_added_per_year.png) | ![Top countries](images/05_top_countries.png) |
| ![US share over time](images/06_us_share_over_time.png) | ![Country-genre heatmap](images/11_country_genre_heatmap.png) |

## 📁 Repository structure

```
netflix-eda-project/
├── data/
│   ├── raw/netflix_titles.csv           # original dataset
│   └── processed/netflix_cleaned.csv    # cleaned output (31 columns)
├── notebooks/
│   └── netflix_cleaning_and_eda.ipynb   # full audit → cleaning → EDA walkthrough
├── src/
│   └── clean_data.py                    # reusable cleaning pipeline (CLI)
├── images/                              # charts exported by the notebook
├── requirements.txt
└── README.md
```

## 🚀 How to run

```bash
# 1. Clone and enter the project
git clone <your-repo-url>
cd netflix-eda-project

# 2. (Optional) create a virtual environment
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4a. Run the cleaning pipeline only
python src/clean_data.py

# 4b. ...or open the full analysis (run Jupyter from the notebooks folder so relative paths work)
cd notebooks
jupyter notebook netflix_cleaning_and_eda.ipynb
```

## ⚠️ Limitations & next steps

- The dataset is a snapshot up to **September 2021**; it has no viewership, budget or review-score data, so popularity can't be analysed.
- Ideas to extend: TF-IDF / topic modelling on descriptions, a content-based recommender, an interactive Streamlit or Power BI dashboard.

## 📊 Data source

[Netflix Movies and TV Shows — Kaggle (Shivam Bansal)](https://www.kaggle.com/datasets/shivamb/netflix-shows)
