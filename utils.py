"""Small helpers shared by the app."""

import os

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader

load_dotenv()

MAX_PAGES = 20


def get_key(name):
    # Find a key in .env or in Streamlit deployment secrets.
    value = os.getenv(name)
    if value:
        return value
    try:
        value = st.secrets[name]
    except Exception:
        value = None
    if not value:
        raise Exception(
            f"A required API key is missing. Open your .env file, add {name}, and restart the app."
        )
    return value


def read_resume(uploaded_file, limit=6000):
    # Read a PDF safely and return a useful amount of resume text.
    name = getattr(uploaded_file, "name", "")
    if not name.lower().endswith(".pdf"):
        raise Exception("That file is not a PDF. Please upload your resume as a .pdf file.")
    if getattr(uploaded_file, "size", 0) > 5 * 1024 * 1024:
        raise Exception("That file is larger than 5 MB. Please upload a smaller PDF.")
    try:
        reader = PdfReader(uploaded_file)
        if reader.is_encrypted:
            raise Exception("encrypted")
        # A resume is a few pages; a file with thousands must not tie up the server.
        pages = [page.extract_text() or "" for page, _ in zip(reader.pages, range(MAX_PAGES))]
        text = "\n\n".join(pages).strip()
    except Exception:
        raise Exception(
            "I couldn't open this PDF. It may be damaged or password-protected. Please try another file."
        )
    if len(text) < 100:
        raise Exception(
            "I couldn't find any text in this PDF. It may be a scanned picture. "
            "Please upload a PDF where you can select and copy the text."
        )
    return text[:limit]


def clean_one_line(text, max_length):
    # Remove line breaks and repeated spaces before untrusted text enters instructions.
    cleaned = " ".join(str(text).split())
    return cleaned[:max_length]
