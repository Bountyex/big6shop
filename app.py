import pandas as pd
import numpy as np
import itertools
import streamlit as st

st.set_page_config(page_title="Buyer-Based Lottery Finder", layout="wide")
st.title("🎯 Buyer-Based Lottery Combination Finder")

# ==========================================
# 📂 Upload Excel
# ==========================================
uploaded_file = st.file_uploader("Upload Excel file (.xlsx)", type=["xlsx"])
if uploaded_file is None:
    st.stop()

df = pd.read_excel(uploaded_file, header=None)

# ==========================================
# 🧹 Clean Data
# ==========================================
tickets, buyers = [], []

for _, row in df.iterrows():
    try:
        raw_ticket = str(row[0]).strip()
        raw_buyer = str(row[2]).strip()
        parts = [int(x.strip()) for x in raw_ticket.split(',') if x.strip().isdigit()]
        if len(parts) == 6:
            tickets.append(sorted(parts))
            buyers.append(raw_buyer)
    except:
        continue

tickets = np.array(tickets, dtype=int)
unique_buyers = sorted(set(buyers))

st.success(f"✅ Loaded {len(tickets)} valid tickets")
st.info(f"👤 Buyers found: {len(unique_buyers)}")

# ==========================================
# 🎛 Buyer Picker
# ==========================================
selected_buyers = st.multiselect("Select Buyer(s):", unique_buyers)

if not selected_buyers:
    st.stop()

# ==========================================
# ⚡ Fast Math
# ==========================================
PAYOUT = np.array([0, 0, 0, 15, 400, 1850, 50000])
numbers = np.arange(1, 26)

def match_counts(combo):
    return np.sum(np.isin(tickets, combo), axis=1)

buyer_indices = [i for i, b in enumerate(buyers) if b in selected_buyers]

st.write("⏳ Searching best result... This may take time depending on ticket count.")

best_combo, best_payout = None, float('inf')
best_summary, best_target_ticket, best_target_buyer = None, None, None

for combo in itertools.combinations(numbers, 6):
    combo = np.array(combo)
    matches = match_counts(combo)

    buyer_matches = matches[buyer_indices]
    five_match_idx = np.where(buyer_matches == 5)[0]

    if len(five_match_idx) != 1:
        continue
    if np.any(buyer_matches == 6):
        continue

    payout_counts = np.bincount(matches, minlength=7)
    total_payout = np.dot(payout_counts, PAYOUT)

    if total_payout < best_payout:
        best_payout = total_payout
        best_combo = combo
        best_summary = {
            3: int(payout_counts[3]),
            4: int(payout_counts[4]),
            5: int(payout_counts[5]),
            6: int(payout_counts[6])
        }
        idx_target = buyer_indices[five_match_idx[0]]
        best_target_ticket = tickets[idx_target].tolist()
        best_target_buyer = buyers[idx_target]

# ==========================================
# ✅ Display Result
# ==========================================
if best_combo is None:
    st.error("❌ No valid combination was found.")
else:
    st.subheader("✅ Best Result Found")
    st.write(f"**Best Combination:** {tuple(best_combo)}")
    st.write(f"**Total Payout:** ₹{best_payout:,}")
    st.write(f"**5 Match Buyer:** {best_target_buyer}")
    st.write(f"**Their Ticket:** {best_target_ticket}")
    st.write("**Match Summary:**", best_summary)
