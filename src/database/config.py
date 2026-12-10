import os
import streamlit as st
from supabase import create_client, Client


def _get_config_value(key: str) -> str:
    if key in os.environ and os.environ[key]:
        return os.environ[key]
    return st.secrets[key]


supabase: Client = create_client(
    _get_config_value("SUPABASE_URL"),
    _get_config_value("SUPABASE_KEY")
)