# Blockchain Secure Voting System (Streamlit)

This project is a simple blockchain-based voting app built with Streamlit.

## Features

- Blockchain ledger for votes with proof-of-work mining
- SHA-256 hashing for voter ID privacy
- Duplicate vote prevention
- Chain integrity validation
- Live vote tally and bar chart
- Admin controls for candidates and election reset

## Run locally

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Start the app:

   ```bash
   streamlit run app.py
   ```

3. Open the URL shown in your terminal (usually `http://localhost:8501`).

## Notes

- This is an educational prototype and not production-ready e-voting software.
- For a production system, add strong identity verification, cryptographic signatures, secure key management, persistent storage, and audit controls.
