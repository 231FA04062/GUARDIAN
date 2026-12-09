from pathlib import Path
import streamlit as st
from .config import THEMES

CSS_PATH = Path(__file__).parent / "assets" / "theme.css"


def apply_theme(theme_name):
    theme = THEMES[theme_name]
    css = CSS_PATH.read_text(encoding="utf-8")
    replacements = {
        "__BG__": theme["bg"], "__SURFACE__": theme["surface"],
        "__SURFACE2__": theme["surface2"], "__TEXT__": theme["text"],
        "__MUTED__": theme["muted"], "__BORDER__": theme["border"],
        "__ACCENT__": theme["accent"], "__ACCENT_SOFT__": theme["accent_soft"],
        "__SIDEBAR__": theme["sidebar"],
    }
    for token, value in replacements.items():
        css = css.replace(token, value)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
