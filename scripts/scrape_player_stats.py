# Import libraries
import pandas as pd
from player_parser import scrape_players

def main():
    
    # Scrape HOF players
    hof_players = scrape_players("data/hof_urls.txt", hof=1)
    non_hof_players = scrape_players("data/non_hof_urls.txt", hof=0)

    # Convert into one dataframe
    all_players = pd.concat([hof_players, non_hof_players], ignore_index=True)

    # Save to dataframe
    hof_players.to_csv("data/hof_players.csv", index=False)
    non_hof_players.to_csv("data/non_hof_players.csv", index=False)
    all_players.to_csv("data/all_player_data.csv",index=False)
    
    # Print result
    print(f"Saved {len(hof_players)} HOF players")
    print(f"Saved {len(non_hof_players)} non-HOF players")
    print(f"Saved {len(all_players)} total rows")

if __name__ == "__main__":
    main()