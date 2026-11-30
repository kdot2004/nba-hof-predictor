# Import libraries
import joblib
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import pandas as pd
import requests
import streamlit as st
from bs4 import BeautifulSoup
from player_parser import HEADERS, parse_player


# Get models path
MODELS_DIR = Path(__file__).resolve().parents[1] / "models"

# Function for loading and caching model + scaler
@st.cache_resource
def load_artifacts():
    model = joblib.load(MODELS_DIR / "random_forest_hof.joblib")
    scaler = joblib.load(MODELS_DIR / "minmax_scaler.joblib")
    return model, scaler

# Load model and scaler
model, scaler = load_artifacts()

# Interface
def main():
    
    # Title
    st.title("🏀 NBA Hall of Fame Predictor")
    
    # User input
    url = st.text_input('Paste the Basketball Reference URL of the player:')
    
    # Attempt scrape
    if st.button("Predict Hall of Fame Status"):
        if not url:
            st.warning("Please paste a valid Basketball Reference player URL.")
        else:
            with st.spinner("Fetching player stats..."):
                # Initialize session
                with requests.Session() as session:
                    try:
                        # Initialize response
                        response = session.get(url, headers=HEADERS, timeout=20)
                        if response.status_code == 429:
                            print("Currently rate limited - reload app in a couple seconds")
                        response.raise_for_status()
                        
                        # Initialize soup
                        soup = BeautifulSoup(response.content, 'html.parser')
                        
                        # Get player headshot
                        img_tag = soup.select_one('.media-item img')
                        headshot_url = img_tag['src'] if img_tag else None

                        # Get player data
                        player_data = parse_player(soup, hof=0)
                        
                        # Display player name and headshot
                        st.markdown(f"## ⛹️‍♂️🏀 {player_data['name']}")
                        if headshot_url:
                            st.image(headshot_url, width=150)
                                    
                        # Get feature names
                        feature_names = model.feature_names_in_.tolist()
                                    
                        # Subset dictionary to include only relevant features
                        features = {feature: player_data[feature] for feature in feature_names}
                        
                        # Convert to pandas dataframe
                        player = pd.DataFrame([features])
                        
                        # Make a copy and scale dataframe
                        scaled_player = player.copy()
                        scaled_player[feature_names] = scaler.transform(player[feature_names])
                        
                        # Predict
                        pred = model.predict(scaled_player)[0] # Predicting a pandas dataframe
                        proba = model.predict_proba(scaled_player)[0][1] * 100
                        
                        
                        # Display prediction with probability
                        st.subheader(f"{player_data['name']} is predicted to be: {'🏅 Hall of Famer' if pred == 1 else '❌ Not a Hall of Famer'}")
                        st.subheader(f"🧠 Probability: {proba:.2f}%")
                        
                        # Map current feature names to cleaner labels 
                        FEATURE_LABELS = {
                            "career_length": "Career Length (Years)",
                            "games": "Games Played",
                            "ppg": "Points Per Game",
                            "rpg": "Rebounds Per Game",
                            "apg": "Assists Per Game",
                            "per": "PER",
                            "fg": "Field Goal %",
                            "ft": "Free Throw %",
                            "win_shares": "Win Shares",
                            "all_stars": "All-Star Selections",
                            "all_nba": "All-NBA Selections",
                            "all_defense": "All-Defensive Teams",
                            "all_rookie": "All-Rookie Team",
                            "mvps": "MVP Awards",
                            "chips": "Championships",
                            "roy": "Rookie of the Year",
                            "dpoys": "Defensive Player of the Year",
                            "scoring_champs": "Scoring Titles",
                        }
                        
                        # Display the stats used for prediction
                        st.markdown("### 🔢 Stats Used for Prediction")
                        for feature in feature_names:
                            label = FEATURE_LABELS.get(feature)
                            st.write(f"**{label}:** {player_data[feature]}")
                    except Exception as e:
                        st.exception(e)
                        st.write(f"Error scraping data for {url}: {e}")
if __name__ == "__main__":
    main()