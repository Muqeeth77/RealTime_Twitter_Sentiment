import streamlit as st
import pandas as pd
import tweepy
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import matplotlib.pyplot as plt
import time
import tweepy

bearer_token = "Your bearer token"
api_key = "Your api key"
api_secret = "Your api secret"
access_token = " your access token"
access_secret = "Your secretkey"

client = tweepy.Client(
    bearer_token="",
    consumer_key="",
    consumer_secret="",
    access_token="",
    access_token_secret="",
    wait_on_rate_limit=True
)

analyzer = SentimentIntensityAnalyzer()

def analyze_sentiment(text):
    score = analyzer.polarity_scores(text)
    if score['compound'] > 0.05:
        return 'Positive'
    elif score['compound'] < -0.05:
        return 'Negative'
    else:
        return 'Neutral'
def get_tweets(query, limit=15):
    tweets = client.search_recent_tweets(query=query, max_results=limit, tweet_fields=["created_at", "lang", "text"])
    data = []
    if tweets.data:
        for tweet in tweets.data:
            sentiment = analyze_sentiment(tweet.text)
            data.append({"Time": tweet.created_at, "Tweet": tweet.text, "Sentiment": sentiment})
    return pd.DataFrame(data)

st.set_page_config(page_title="Real-Time Sentiment Dashboard", layout="wide")
st.title("Real-Time Twitter Sentiment Analysis Dashboard")

query = st.text_input(" Enter a keyword or hashtag (e.g. #AI, #Cricket, #India):", "AI")

placeholder = st.empty()

if st.button("Start Analysis"):
    with st.spinner("Fetching live tweets..."):
        for _ in range(5):
            df = get_tweets(query)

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
                        ax.pie(sentiment_count, labels=sentiment_count.index, autopct="%1.1f%%", startangle=90)
                        ax.axis("equal")
                        st.pyplot(fig)

            else:
                st.warning("No tweets found. Try another keyword or hashtag.")
            
            time.sleep(10)

    st.success("Live sentiment analysis completed!")
