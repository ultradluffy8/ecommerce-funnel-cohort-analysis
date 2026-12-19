"""Generate a realistic synthetic e-commerce dataset (users + event stream) into SQLite.

Why synthetic? Real product data is private. The generator bakes in realistic patterns
(mobile converts worse, referral users retain better, retention decays) so the analysis has
signal to find. Seeded for reproducibility.
"""
import sqlite3, random, pathlib
from datetime import datetime, timedelta
import numpy as np

SEED = 42
N_USERS = 20000
DATA_END = datetime(2026, 6, 30)
rng = np.random.default_rng(SEED); random.seed(SEED)

CHANNELS = {  # share, conversion multiplier, retention multiplier
    "organic":     (0.30, 1.00, 1.00),
    "paid_search": (0.25, 0.95, 0.80),
    "social":      (0.20, 0.75, 0.65),
    "referral":    (0.10, 1.25, 1.35),
    "email":       (0.15, 1.15, 1.20),
}
DEVICES = {"mobile": (0.60, 0.80), "desktop": (0.35, 1.15), "tablet": (0.05, 1.00)}
CATEGORIES = ["electronics", "fashion", "home", "beauty", "sports"]
STEPS = [("product_view", 0.70), ("add_to_cart", 0.17), ("checkout_start", 0.45), ("purchase", 0.55)]

def pick(d):
    keys = list(d); p = np.array([d[k][0] for k in keys]); return keys[rng.choice(len(keys), p=p/p.sum())]

users, events = [], []
eid = sid = 0
for uid in range(1, N_USERS + 1):
    signup = datetime(2025, 1, 1) + timedelta(days=int(rng.integers(0, 365)))
    ch, dev = pick(CHANNELS), pick(DEVICES)
    users.append((uid, signup.date().isoformat(), ch, dev, random.choice(["IN", "US", "UK", "DE", "AE"])))
    conv_mult = (CHANNELS[ch][1] * DEVICES[dev][1]) ** 0.7
    ret_mult = CHANNELS[ch][2]

    # session dates: first session at signup, then monthly activity decaying over time
    dates = [signup + timedelta(hours=int(rng.integers(0, 24)))]
    for m in range(1, 18):
        p_active = min(0.9, 0.38 * (0.82 ** (m - 1)) * ret_mult)
        if rng.random() < p_active:
            for _ in range(int(rng.integers(1, 4))):
                d = signup + timedelta(days=30 * m + int(rng.integers(0, 30)), hours=int(rng.integers(0, 24)))
                if d <= DATA_END: dates.append(d)

    for k, ts in enumerate(sorted(dates)):
        sid += 1
        eid += 1; events.append((eid, uid, sid, "session_start", ts.isoformat(sep=" "), None, 0.0))
        cat = random.choice(CATEGORIES)
        returning_boost = 1.2 if k > 0 else 1.0
        t = ts
        for name, base in STEPS:
            if rng.random() > min(0.97, base * conv_mult * returning_boost): break
            t += timedelta(seconds=int(rng.integers(20, 400)))
            eid += 1
            rev = round(float(rng.lognormal(4.2, 0.6)), 2) if name == "purchase" else 0.0
            events.append((eid, uid, sid, name, t.isoformat(sep=" "), cat, rev))

ROOT = pathlib.Path(__file__).resolve().parents[1]
(ROOT / "data").mkdir(exist_ok=True)
con = sqlite3.connect(ROOT / "data" / "ecommerce.db")
con.executescript("""
DROP TABLE IF EXISTS users; DROP TABLE IF EXISTS events;
CREATE TABLE users(user_id INTEGER PRIMARY KEY, signup_date TEXT, channel TEXT, device TEXT, country TEXT);
CREATE TABLE events(event_id INTEGER PRIMARY KEY, user_id INT, session_id INT, event_type TEXT,
                    event_ts TEXT, product_category TEXT, revenue REAL);
CREATE INDEX idx_events_user ON events(user_id); CREATE INDEX idx_events_type ON events(event_type);
""")
con.executemany("INSERT INTO users VALUES (?,?,?,?,?)", users)
con.executemany("INSERT INTO events VALUES (?,?,?,?,?,?,?)", events)
con.commit(); con.close()
print(f"Generated {len(users):,} users, {len(events):,} events -> data/ecommerce.db")
