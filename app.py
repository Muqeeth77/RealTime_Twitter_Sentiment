import os
import time

import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st
import tweepy
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()
TWEET_COLUMNS = ["Time", "Tweet", "Sentiment"]


def empty_tweet_frame():
    return pd.DataFrame(columns=TWEET_COLUMNS)


def get_twitter_client():
    bearer_token = os.getenv("TWITTER_BEARER_TOKEN")
    if not bearer_token:
        st.warning("Set TWITTER_BEARER_TOKEN to use the Twitter API source.")
        return None
    return tweepy.Client(bearer_token=bearer_token, wait_on_rate_limit=True)


def analyze_sentiment(text):
    score = analyzer.polarity_scores(text)
    if score["compound"] > 0.05:
        return "Positive"
    elif score["compound"] < -0.05:
        return "Negative"
    else:
        return "Neutral"


def get_tweets(query, limit=15):
    query = query.strip()
    if not query:
        st.warning("Enter a keyword or hashtag before fetching tweets.")
        return empty_tweet_frame()

    client = get_twitter_client()
    if client is None:
        return empty_tweet_frame()

    bounded_limit = max(10, min(int(limit), 100))
    tweets = client.search_recent_tweets(
        query=query,
        max_results=bounded_limit,
        tweet_fields=["created_at", "lang", "text"],
    )
    data = []
    if tweets.data:
        for tweet in tweets.data:
            sentiment = analyze_sentiment(tweet.text)
            data.append(
                {"Time": tweet.created_at, "Tweet": tweet.text, "Sentiment": sentiment}
            )
    return pd.DataFrame(data, columns=TWEET_COLUMNS)


def get_xquik_tweets(query, limit=15):
    query = query.strip()
    if not query:
        st.warning("Enter a keyword or hashtag before fetching tweets.")
        return empty_tweet_frame()

    api_key = os.getenv("XQUIK_API_KEY")
    if not api_key:
        st.warning("Set XQUIK_API_KEY to use the Xquik source.")
        return empty_tweet_frame()

    response = requests.get(
        "https://xquik.com/api/v1/x/tweets/search",
        params={"q": query, "limit": max(1, min(int(limit), 100))},
        headers={
            "Accept": "application/json",
            "X-API-Key": api_key,
            "User-Agent": "realtime-twitter-sentiment-xquik/1.0",
        },
        timeout=30,
    )
    response.raise_for_status()
    rows = []
    for item in extract_xquik_tweets(response.json()):
        text = first_value(item, ("text", "full_text", "content", "body"))
        if not text:
            continue
        rows.append(
            {
                "Time": first_value(
                    item, ("created_at", "createdAt", "timestamp", "time")
                ),
                "Tweet": text,
                "Sentiment": analyze_sentiment(text),
            }
        )
    return pd.DataFrame(rows, columns=TWEET_COLUMNS)


def extract_xquik_tweets(payload):
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if not isinstance(payload, dict):
        return []
    for key in ("tweets", "results", "items"):
        value = payload.get(key)
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
    data = payload.get("data")
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict):
        return extract_xquik_tweets(data)
    return []


def first_value(source, keys):
    for key in keys:
        value = source.get(key)
        if value not in (None, ""):
            return value
    return None


st.set_page_config(page_title="Real-Time Sentiment Dashboard", layout="wide")
st.title("Real-Time Twitter Sentiment Analysis Dashboard")

query = st.text_input(" Enter a keyword or hashtag (e.g. #AI, #Cricket, #India):", "AI")
source = st.radio("Tweet source", ["Twitter API", "Xquik API"], horizontal=True)
tweet_limit = st.slider("Tweets per refresh", 10, 100, 15, 5)

placeholder = st.empty()

if st.button("Start Analysis"):
    with st.spinner("Fetching live tweets..."):
        for _ in range(5):
            if source == "Xquik API":
                df = get_xquik_tweets(query, tweet_limit)
            else:
                df = get_tweets(query, tweet_limit)

            if not df.empty:
                sentiment_count = df["Sentiment"].value_counts()

                with placeholder.container():
                    st.subheader(f"Latest Tweets about '{query}'")
                    st.dataframe(df[["Time", "Tweet", "Sentiment"]])

                    col1, col2 = st.columns(2)

                    with col1:
                        st.bar_chart(sentiment_count)

                    with col2:
                        fig, ax = plt.subplots()
                        ax.pie(
                            sentiment_count,
                            labels=sentiment_count.index,
                            autopct="%1.1f%%",
                            startangle=90,
                        )
                        ax.axis("equal")
                        st.pyplot(fig)

            else:
                st.warning("No tweets found. Try another keyword or hashtag.")

            time.sleep(10)

    st.success("Live sentiment analysis completed!")
