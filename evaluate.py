# Run after the app works: python evaluate.py
# Fill the list below with your own labeled examples (1 = phishing, 0 = legitimate)
from app import analyze
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

samples = [
    ("URGENT: Your bank account is locked. Verify now at http://secure-bank-login.xyz", 1),
    ("Hi team, the meeting is moved to 3 PM tomorrow. Agenda attached.", 0),
    # add 30-50 more examples here
]

y_true, y_pred = [], []
for text, label in samples:
    cat = analyze(text)["category"]
    y_true.append(label)
    y_pred.append(0 if cat == "likely legitimate" else 1)  # "needs caution" counts as flagged

print("Accuracy :", accuracy_score(y_true, y_pred))
print("Precision:", precision_score(y_true, y_pred, zero_division=0))
print("Recall   :", recall_score(y_true, y_pred, zero_division=0))
print("F1-score :", f1_score(y_true, y_pred, zero_division=0))
