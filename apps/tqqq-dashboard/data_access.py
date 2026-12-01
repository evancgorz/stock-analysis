"""UI caching adapter; shared market-data code stays independent of Streamlit."""
import streamlit as st
from stock_analysis.data.market import download_market_data as _download

download_market_data = st.cache_data(show_spinner=False, ttl=3600)(_download)
