import streamlit as st
from googleapiclient.discovery import build
from collections import Counter
import re
import nltk
nltk.download('stopwords')
from nltk.corpus import stopwords

# ---------------------------------------------------------
# 🔑 ENTER YOUR API KEY HERE
# ---------------------------------------------------------
API_KEY = "AIzaSyCF_hl3HZUS28kWSok9QZQaLak0k8pTaJ4"   # <--- Replace with your actual API key

# Create YouTube API object
youtube = build('youtube', 'v3', developerKey=API_KEY)

# ---------------------------------------------------------
# Extract Video ID from any YouTube URL
# ---------------------------------------------------------
def extract_video_id(url):
    if "v=" in url:
        return url.split("v=")[1].split("&")[0]
    match = re.search(r"youtu\.be/([a-zA-Z0-9_-]{11})", url)
    if match:
        return match.group(1)
    match = re.search(r"shorts/([a-zA-Z0-9_-]{11})", url)
    if match:
        return match.group(1)
    return url

# ---------------------------------------------------------
# Fetch top-level comments from YouTube
# ---------------------------------------------------------
def get_youtube_comments(video_id):
    comments = []
    try:
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=100,
            textFormat="plainText"
        )
        response = request.execute()

        while response:
            for item in response.get("items", []):
                comment = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
                comments.append(comment)

            if "nextPageToken" in response:
                request = youtube.commentThreads().list(
                    part="snippet",
                    videoId=video_id,
                    pageToken=response["nextPageToken"],
                    maxResults=100,
                    textFormat="plainText"
                )
                response = request.execute()
            else:
                break

    except Exception as e:
        st.error(f"Error fetching comments: {e}")

    return comments

# ---------------------------------------------------------
# Find top 10 most used words
# ---------------------------------------------------------
def find_top_10_words(comments):
    text = " ".join(comments).lower()
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)
    words = text.split()
    stop_words = set(stopwords.words('english'))
    filtered = [w for w in words if w not in stop_words and len(w) > 1]
    word_counts = Counter(filtered)
    return word_counts.most_common(10)

# ---------------------------------------------------------
# STREAMLIT UI
# ---------------------------------------------------------
st.title("📊 YouTube Comment Analyzer")
st.write("Enter a YouTube link to see the most used words in the comments.")

youtube_url = st.text_input("Enter YouTube Video URL:")

if st.button("Analyze Comments"):
    if youtube_url.strip() == "":
        st.warning("Please enter a valid YouTube URL.")
    else:
        video_id = extract_video_id(youtube_url)
        st.write(f"🔍 Extracted Video ID: `{video_id}`")

        comments = get_youtube_comments(video_id)
        st.write(f"📥 Fetched **{len(comments)} comments**")

        if len(comments) == 0:
            st.error("No comments found or API error.")
        else:
            st.subheader("🏆 Top 10 Most Used Words")
            top_words = find_top_10_words(comments)

            for word, count in top_words:
                st.write(f"**{word}** : {count}")

