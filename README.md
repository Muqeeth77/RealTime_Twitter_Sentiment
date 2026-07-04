# RealTime_Twitter_Sentiment
A real-time Twitter Sentiment Analysis Dashboard built using Streamlit, Tweepy, and VADER Sentiment Analyzer. Visualizes live tweet sentiments as positive, negative, or neutral in an interactive interface.
The dashboard helps understand social media trends and audience sentiment, offering insights for brands, campaigns, or trending topics.

# Features
- Fetches live tweets using Twitter API (via Tweepy)
- Optionally fetches search results from Xquik with `XQUIK_API_KEY`
- Reads API keys from environment variables instead of hardcoded placeholders
- Lets users choose the number of tweets fetched per refresh
- Performs sentiment analysis using VADER
- Displays real-time visualizations (pie charts & bar graphs)
- Shows categorized tweets in a clean, interactive UI
- Built using Streamlit for fast deployment and usability

# Tech Stack
- Python
- Streamlit – for the web dashboard
- Tweepy – for accessing the Twitter API
- VADER SentimentIntensityAnalyzer – for sentiment classification
- Matplotlib / Plotly – for visualization
- Pandas – for data handling

# Optional Xquik Source
Set `XQUIK_API_KEY` before starting Streamlit, then select **Xquik API** in the
dashboard. The app calls `/api/v1/x/tweets/search`, normalizes returned tweet
text, and runs the same VADER sentiment charts used by the existing Tweepy flow.
Set `XQUIK_API_BASE_URL` only if you need a custom Xquik API host.

For the existing Tweepy source, set `TWITTER_BEARER_TOKEN` before launching the
app. Both sources use the same tweet-count slider and sentiment display.

![WhatsApp Image 2025-11-02 at 20 36 53_07b44565](https://github.com/user-attachments/assets/42d729f0-4e75-4bce-a564-f00809a3d7de)

![WhatsApp Image 2025-11-02 at 20 36 54_56d99aff](https://github.com/user-attachments/assets/4d717f20-d49b-487c-b667-cca8f24fd68f)
