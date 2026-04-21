import json
import os

from backend.ai_analyzer import analyze_with_ai

DATASET_FOLDER = "dataset"

RULE_MAPPING = {
    "SG-001": "SG_OPEN_001",
    "IAM-001": "IAM_WILDCARD_001",
    "EBS-001": "EBS_ENCRYPT_001",
    "AWS_S3_001": "S3_PUBLIC_001"
}

# Load ground truth
with open("dataset/ground_truth.json") as f:
    ground_truth = json.load(f)

TP = 0
FP = 0
FN = 0

print("\nRunning Evaluation...\n")

for filename in os.listdir(DATASET_FOLDER):

    if not filename.endswith(".tf"):
        continue

    file_path = os.path.join(DATASET_FOLDER, filename)

    with open(file_path, "r") as f:
        terraform_code = f.read()

    ai_results = analyze_with_ai(terraform_code)

    detected = set()

    for v in ai_results:
        rule = v["rule_id"]
        normalized_rule = RULE_MAPPING.get(rule, rule)
        detected.add(normalized_rule)

    expected = set(ground_truth.get(filename, []))

    print(f"File: {filename}")
    print("Expected:", expected)
    print("Detected:", detected)
    print()

    # True positives
    TP += len(detected & expected)

    # False positives
    FP += len(detected - expected)

    # False negatives
    FN += len(expected - detected)


# Calculate metrics
precision = TP / (TP + FP) if (TP + FP) > 0 else 0
recall = TP / (TP + FN) if (TP + FN) > 0 else 0

print("================================")
print("Evaluation Metrics")
print("================================")
print("True Positives :", TP)
print("False Positives:", FP)
print("False Negatives:", FN)
print("Precision:", round(precision, 2))
print("Recall:", round(recall, 2))