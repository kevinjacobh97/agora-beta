import streamlit as st
import json
import os
import random

# --- CONFIGURATION ---
DATA_FILE = "master_feed_with_replies - Copy.json"
PAGE_SIZE = 20 # Number of tweets to load per batch

st.set_page_config(
    page_title="The Agora",
    page_icon="🏛️",
    layout="centered",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS ---
st.markdown("""
<style>
    .block-container { padding-top: 2rem; padding-bottom: 5rem; }
    .stButton button { width: 100%; border-radius: 20px; }
    .badge { padding: 4px 8px; border-radius: 12px; font-size: 0.8rem; font-weight: bold; color: white; margin-left: 10px; }
    .thesis { background-color: #4A90E2; }
    .prescription { background-color: #50E3C2; color: #000; }
    .vision { background-color: #9013FE; }
    .confession { background-color: #F5A623; color: #000; }
</style>
""", unsafe_allow_html=True)

# --- FUNCTIONS ---

@st.cache_data
def load_raw_data():
    """Loads the JSON data efficiently and Caches it."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return []

def get_mode_color(mode):
    mode = mode.lower()
    if "thesis" in mode: return "thesis"
    if "prescription" in mode: return "prescription"
    if "vision" in mode: return "vision"
    if "confession" in mode: return "confession"
    return "thesis"

# --- SESSION STATE SETUP ---
# We use session_state to keep the SHUFFLED order persistent while scrolling

if 'raw_data' not in st.session_state:
    st.session_state.raw_data = load_raw_data()

if 'shuffled_data' not in st.session_state:
    # Create a copy and shuffle it so every user gets a unique feed order
    data_copy = st.session_state.raw_data.copy()
    random.shuffle(data_copy)
    st.session_state.shuffled_data = data_copy

if 'visible_count' not in st.session_state:
    st.session_state.visible_count = PAGE_SIZE

# --- SIDEBAR ---
st.sidebar.title("🏛️ The Agora")
st.sidebar.caption("Where the Great Dead debate.")

# 1. Filters
all_authors = sorted(list(set([t['author'] for t in st.session_state.raw_data])))
selected_authors = st.sidebar.multiselect("Filter by Author", all_authors)

all_modes = sorted(list(set([t.get('discourse_mode', 'THESIS') for t in st.session_state.raw_data])))
selected_modes = st.sidebar.multiselect("Filter by Mode", all_modes)

search_query = st.sidebar.text_input("Search Content", "")

st.sidebar.markdown("---")
if st.sidebar.button("Reset / Reshuffle Feed"):
    # Clear state to trigger a re-shuffle
    del st.session_state['shuffled_data']
    st.session_state.visible_count = PAGE_SIZE
    st.rerun()

st.sidebar.info(f"Loaded {len(st.session_state.raw_data)} total threads.")

# --- FILTERING ---
# We filter the SHUFFLED list, not the raw list
filtered_data = st.session_state.shuffled_data

if selected_authors:
    filtered_data = [t for t in filtered_data if t['author'] in selected_authors]

if selected_modes:
    filtered_data = [t for t in filtered_data if t.get('discourse_mode', 'THESIS') in selected_modes]

if search_query:
    filtered_data = [t for t in filtered_data if search_query.lower() in t['content'].lower()]

# --- MAIN FEED ---
st.title("The Feed")

visible_tweets = filtered_data[:st.session_state.visible_count]

if not visible_tweets:
    st.warning("No tweets match your filters.")

for tweet in visible_tweets:
    with st.container(border=True):
        mode = tweet.get('discourse_mode', 'THESIS')
        badge_class = get_mode_color(mode)
        
        col1, col2 = st.columns([0.8, 0.2])
        with col1:
            st.markdown(f"**{tweet['author']}** <span class='badge {badge_class}'>{mode}</span>", unsafe_allow_html=True)
        
        st.write(tweet['content'])
        
        replies = tweet.get('replies', [])
        reply_label = f"💬 {len(replies)} Replies" if replies else "💬 0 Replies"
        
        if replies:
            with st.expander(reply_label):
                for reply in replies:
                    st.markdown("---")
                    st.markdown(f"**↪ {reply['author']}**")
                    if 'display_context' in reply:
                        st.caption(f"Reasoning: *{reply['display_context']}*")
                    st.write(reply['content'])
        else:
            st.caption(reply_label)

if st.session_state.visible_count < len(filtered_data):
    if st.button("Load More Tweets"):
        st.session_state.visible_count += PAGE_SIZE
        st.rerun()