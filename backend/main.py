import os
from fastapi import FastAPI, UploadFile, File
from parser import parse_terraform
from analyzer import analyze_resources
from ai_analyzer import analyze_with_ai, extract_resource_blocks
from remediation_agent import generate_remediation
from validator_agent import validate_remediation
from controller_agent import remediation_loop

app = FastAPI()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.get("/")
def home():
    return {"message": "Securify is running 🚀"}


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    content = await file.read()

    with open(file_path, "wb") as f:
        f.write(content)

    parsed_resources = parse_terraform(file_path)

    violations = analyze_resources(parsed_resources)

    terraform_text = content.decode("utf-8")

    # AI analysis
    ai_result = analyze_with_ai(terraform_text)

    # Extract resource blocks
    resource_blocks = extract_resource_blocks(terraform_text)

    # Remediation + validation
    remediations = []

    for violation in ai_result:

        resource_name = violation["resource"]["name"]

        for block in resource_blocks:

            if resource_name in block:

                loop_result = remediation_loop(
                    block,
                    violation
                )

                remediations.append({
                    "resource": resource_name,
                    "remediation_process": loop_result
                })

    return {
        "filename": file.filename,
        "rule_based_violations": violations,
        "ai_analysis": ai_result,
        "remediations": remediations
    }