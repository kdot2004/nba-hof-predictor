# Import libraries
import time
import pandas as pd
import requests
from bs4 import BeautifulSoup
from tqdm.auto import tqdm

# Initialize global variables

# Headers for requests
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"
    )
}

# Terms to be excluded from MVP search
MVP_EXCLUSIONS = ("AS MVP", "IST MVP", "Finals MVP", "ECF MVP", "WCF MVP")

# Find player position
def position_finder(soup):
    """
    Extract the player's position abbreviation from the profile.

    Parameters
    ----------
    soup : BeautifulSoup
        Parsed HTML for a Basketball Reference player page.

    Returns
    -------
    str or None
        One of "PG", "SG", "SF", "PF", or "C" based on
        the text before the first comma. Returns "None" if the position
        label is missing or the text contains no recognized position.
    """
    position_codes = {
        "Point Guard": "PG",
        "Shooting Guard": "SG",
        "Small Forward": "SF",
        "Power Forward": "PF",
        "Center": "C",
    }

    label = soup.find("strong", string=lambda s: s and "Position:" in s)
    if label is None:
        return None

    profile_text = label.parent.get_text(" ", strip=True)
    position = profile_text.split("Position:", 1)[1].split(",", 1)[0].strip()

    for name, abbreviation in position_codes.items():
        if name in position:
            return abbreviation

    return None

# Find player career length
def career_len_finder(soup):
    """
    Extract the player's career length in years.

    Parameters
    ----------
    soup : BeautifulSoup
        Parsed HTML for a Basketball Reference player page.

    Returns
    -------
    int or None
        Number of years listed after the ``Experience:`` label, or after
        ``Career Length`` if the experience label is absent. Returns
        ``None`` if the selected label or its year count is missing.
    """
    label = (
        award_finder(soup, "strong", False, False, "Experience:")
        or award_finder(soup, "strong", False, False, "Career Length")
    )

    if label is None or label.next_sibling is None:
        return None

    words = str(label.next_sibling).strip().lstrip(":").split()
    if words and words[0].isdigit():
        return int(words[0])

    return None

# Get stats such as games played, ppg, rpg, apg, etc
def stat_finder(soup, word):
    """
    Extract a career stat from the player's summary.

    Parameters
    ----------
    soup : BeautifulSoup
        Parsed HTML for a Basketball Reference player page.
    word : str or callable
        Exact data-tip value or a function that checks whether
        a data-tip value matches the requested stat.

    Returns
    -------
    float
        Value from the second paragraph after the matching stat label.
        Returns "0.0" if the label is absent.
    """
    element = soup.find('span', {'data-tip': word})
    if element:
        element = element.find_next('p').find_next('p').text.strip()
        return float(element)
    else:
        return 0.0

# Get player awards: all-stars, all-nba, all-defensive, mvps, etc    
def award_finder(soup, tag, has_class, has_data_tip, keyword, exclude=()):
    """
    Find the first HTML tag that matches an award lookup.

    Parameters
    ----------
    soup : BeautifulSoup
        Parsed HTML for a Basketball Reference player page.
    tag : str
        HTML tag name to search, such as "li" or "a".
    has_class : bool
        If true, match "keyword" as a CSS class.
    has_data_tip : bool
        If true and "has_class" is false, search the "data-tip"
        attribute. If both flags are false, search the tag's text.
    keyword : str
        CSS class name or substring to match in the tooltip or text.
    exclude : sequence of str, optional
        Substrings that disqualify a "data-tip" match.

    Returns
    -------
    Tag or None
        First matching BeautifulSoup tag, or "None" if no match is found.
    """
    if has_class:
        return soup.find(tag, class_=keyword)

    if has_data_tip:
        return soup.find(
            tag,
            {"data-tip": lambda x: x and keyword in x
             and not any(term in x for term in exclude)},
        )

    return soup.find(tag, string=lambda s: s and keyword in s)

# Define function for counting awawrds
def award_count(award):
    """
    Convert an award badge or its text to an award count.

    Parameters
    ----------
    award : Tag, str, or None
        BeautifulSoup tag returned by award_finder(), plain award
        text such as "6x All-Star", or None for a missing award.

    Returns
    -------
    int
        Number before "x" when it forms a valid count, "1" for
        other nonempty award text, or "0" for a missing or empty award.
    """
    if award is None:
        return 0

    text = award if isinstance(award, str) else award.get_text(strip=True)
    text = text.strip()

    if not text:
        return 0

    if "x" in text:
        number = text.split("x")[0].strip()
        if number.isdecimal():
            return int(number)

    return 1

# Define function for returning 1 row of player data
def parse_player(soup, hof):
    """
    Build one player record from a Basketball Reference profile.

    Parameters
    ----------
    soup : BeautifulSoup
        Parsed HTML for a Basketball Reference player page.
    hof : int
        Hall of Fame label supplied by the caller. Use ``1`` for a Hall
        of Fame player and ``0`` for a non-Hall of Fame player.

    Returns
    -------
    dict
        One player record containing profile details, career stats,
        award counts and flags, and the supplied Hall of Fame label.
    """
    return {
        "name": soup.find("h1").find("span").text.strip(),
        "position": position_finder(soup),
        "games": stat_finder(soup, "Games"),
        "career_length": career_len_finder(soup),
        "ppg": stat_finder(soup, "Points"),
        "rpg": stat_finder(soup, "Total Rebounds"),
        "apg": stat_finder(soup, "Assists"),
        "per": stat_finder(soup, lambda x: x and "Player Efficiency Rating" in x),
        "fg": stat_finder(soup, "Field Goal Percentage"),
        "ft": stat_finder(soup, "Free Throw Percentage"),
        "win_shares": stat_finder(soup, lambda x: x and "Win Shares" in x),
        "all_stars": award_count(
            award_finder(soup, "li", has_class=True, has_data_tip=False, keyword="all_star")
        ),
        "all_nba": award_count(
            award_finder(soup, "li", has_class=False, has_data_tip=False, keyword="All-NBA")
        ),
        "all_defense": award_count(
            award_finder(soup, "li", has_class=False, has_data_tip=False, keyword="All-Defensive")
        ),
        "all_rookie": 1 if award_finder(
            soup, "li", has_class=False, has_data_tip=False, keyword="All-Rookie"
        ) is not None else 0,
        "mvps": award_count(
            award_finder(
                soup, "li", has_class=False, has_data_tip=True,
                keyword="MVP", exclude=MVP_EXCLUSIONS,
            )
        ),
        "chips": sum(award_count(award_finder(soup, 'a', has_class=False, has_data_tip=False, keyword=champ))
                for champ in ('NBA Champ', 'ABA Champ', 'BAA Champ')),
        "roy": 1 if award_finder(
            soup, "li", has_class=False, has_data_tip=True, keyword="ROY"
        ) is not None else 0,
        "dpoys": award_count(
            award_finder(soup, "a", has_class=False, has_data_tip=False, keyword="Def. POY")
        ),
        "scoring_champs": award_count(
            award_finder(soup, "a", has_class=False, has_data_tip=False, keyword="Scoring Champ")
        ),
        "hof": hof,
    }
    
def scrape_players(url_file, hof):
    """
    Scrape Basketball Reference player profiles from a URL text file.

    Parameters
    ----------
    url_file : str or Path
        Path to a text file containing one player URL per line.
        Blank lines and comments beginning with "#" are ignored.
    hof : int
        Hall of Fame label to assign to each player in the file.
        Use 1 for HOF players and 0 for non-HOF players.

    Returns
    -------
    pandas.DataFrame
        One row per successfully scraped player. Returns an empty
        DataFrame if no players were scraped successfully.

    Notes
    -----
    Individual request or parsing errors are printed. If the site
    returns HTTP 429, the function stops and returns the rows
    collected so far.
    """
    players = []
    player_urls = []

    with open(url_file, encoding="utf-8") as urls:
        for line in urls:
            url = line.split("#")[0].strip().strip('"')
            if url:
                player_urls.append(url)
            
    with requests.Session() as session:
        for url in tqdm(player_urls, desc='Scraping Players', unit='Player'):
            try:
                response = session.get(url, headers=HEADERS, timeout=20)

                if response.status_code == 429:
                    print(f"Rate limited at {url}. Stopping this run.")
                    break

                response.raise_for_status()
                soup = BeautifulSoup(response.content, "html.parser")
                players.append(parse_player(soup, hof=hof))

            except Exception as error:
                print(f"Error scraping {url}: {error}")
            
            time.sleep(4)
    return pd.DataFrame(players)