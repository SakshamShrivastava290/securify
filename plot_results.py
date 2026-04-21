import matplotlib.pyplot as plt

methods = [
    "Rule-Based",
    "Single-Pass AI",
    "RAG AI",
    "Agentic AI"
]

# Example values (replace with your real results later)
precision = [0.65, 0.72, 0.81, 0.90]
recall = [0.60, 0.70, 0.82, 0.88]

plt.figure()

x = range(len(methods))

plt.bar(x, precision, width=0.4, label="Precision")
plt.bar([i + 0.4 for i in x], recall, width=0.4, label="Recall")

plt.xticks([i + 0.2 for i in x], methods)

plt.ylabel("Score")
plt.title("Security Detection Performance Comparison")

plt.legend()

plt.show()