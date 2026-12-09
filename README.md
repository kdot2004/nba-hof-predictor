# 🏀🏅 NBA Hall-Of-Fame Predictor ⛹️‍♂️🏆
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red?logo=streamlit&logoColor=white)
![Model](https://img.shields.io/badge/Model-Random%20Forest-green)

> Automatically webscrape data from Basketball Reference and get instant HOF predictions.
---

## 📚 Table of contents

- [Overview](#-overview)
- [Demo](#-demo)
- [Installation](#-installation)
- [Usage](#-usage)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [How It Works](#-how-it-works)
- [Project Structure](#-project-structure)
- [Data Sources](#-data-sources)
- [Evaluation](#-evaluation)
- [Full Reproduction](#-full-reproduction)
- [Future Improvements](#-future-improvements)

--- 

## 📋 Overview

Which NBA career profiles look like those of historical Hall of Fame inductees?

This project builds a labeled dataset from Basketball Reference, compares classification models, and serves predictions through a Streamlit app. The final app uses a random forest trained on career statistics and awards.


---

## 📸 Demo

![Streamlit demo showing a player URL, prediction, and career stats](assets/app_demo.gif)

👉 [Watch the walkthrough on YouTube](https://youtu.be/toMgvhT_Wgg)

---

## 📦 Installation

Clone the repository and run the following commands from its root directory.

```bash
python -m pip install streamlit pandas requests beautifulsoup4 joblib scikit-learn
python -m streamlit run app/app.py
```

The app loads the saved model and scaler from `models/`. An internet connection is required to fetch player pages.

---

## 🛠️ Usage
1. Open a player's page on Basketball Reference.
2. Copy the player page URL and paste it into the app.
3. Run the prediction to view the classification and the player's career statistics and awards.

---

## ✨ Features

- Fetches player statistics and awards from a Basketball Reference URL.
- Displays the model prediction alongside readable stat labels and values.
- Uses saved artifacts so the app can run without retraining.

---

## 🧰 Tech Stack

| Area | Tools |
| --- | --- |
| Web scraping | Requests, Beautiful Soup, tqdm |
| Data preparation | pandas |
| Model training and evaluation | scikit-learn, VS Code |
| Model persistence | joblib |
| User interface | Streamlit |

---

## 🧠 How It Works

1. **Collect and label player data.** The batch scraper reads separate URL lists for Hall of Fame and non-Hall of Fame players, extracts career stats and awards, and saves the labeled records to CSV.
2. **Compare models.** The experimentation notebook evaluates classifiers using stratified cross-validation and a held-out test set. Features include points per game, win shares, All-NBA selections, MVP awards, and championships.
3. **Serve predictions.** The app fetches the requested player's page, assembles the model inputs, and uses the saved MinMax scaler and random forest to generate a prediction.

---

## 📁 Project Structure

```text
nba-hof-predictor/
├── app/
│   ├── app.py
│   └── player_parser.py
├── assets/
│   ├── app_demo.gif
│   ├── baseline_logreg_cm.png
│   ├── baseline_rf.png
│   ├── baseline_rf_cm.png
│   └── web_scraping_results.png
├── data/
│   ├── hof_players.csv
│   ├── hof_urls.txt
│   ├── non_hof_players.csv
│   └── non_hof_urls.txt
├── models/
│   ├── minmax_scaler.joblib
│   └── random_forest_hof.joblib
├── notebooks/
│   ├── EDA.ipynb
│   └── experimentation.ipynb
├── scripts/
│   ├── player_parser.py
│   └── scrape_player_stats.py
└── README.md
```

---


## 📊 Data Sources

Career statistics and awards come from [Basketball Reference](https://www.basketball-reference.com/). The dataset labels follow the two source URL lists.

- [Hall of Fame player URLs](data/hof_urls.txt)
- [Non-Hall of Fame player URLs](data/non_hof_urls.txt)
- [Combined player dataset](data/all_player_data.csv)

---

## 📈 Evaluation

I prioritized **precision for the Hall of Fame class** to limit false positives. Precision measures how many players the model predicted as inductees actually carried the Hall of Fame label in the test set. Recall measures how many labeled inductees the model identified, and ROC-AUC measures how well it ranked inductees above non-inductees across thresholds.

| Metric | Random Forest |
| --- | ---: |
| **Test precision** | TBD |
| Test recall | TBD |
| Test F1-score | TBD |
| Test ROC-AUC | TBD |
| Test accuracy | TBD |
| Mean cross-validation accuracy | TBD |

See the [experimentation notebook](notebooks/experimentation.ipynb) for model comparisons and feature experiments.

**Limitations.** The results reflect the players sampled for this dataset. A player's career statistics and awards can change, and players labeled as non-inductees may enter the Hall of Fame later.

---

## 🧪 Full Reproduction

1. **Start with the data.** Use the included `data/all_player_data.csv`, or regenerate it by running [the batch scraper](scripts/scrape_player_stats.py) with the two URL lists in `data/`.
2. **Run the modeling notebook.** Open [experimentation.ipynb](notebooks/experimentation.ipynb) to reproduce the model comparisons and feature experiments.
3. **Launch the app.** Follow the installation steps to run Streamlit with the artifacts in `models/`.

---

## 🚀 Future Improvements

- Evaluate the model on historical career snapshots to see how early it can identify eventual inductees.
- Compare precision and recall across different decision thresholds.
- Analyze false positives and false negatives by era and career profile.