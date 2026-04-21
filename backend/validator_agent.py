from ai_analyzer import analyze_with_ai

def validate_remediation(fixed_code):

    # Run AI analyzer again on fixed code
    validation_result = analyze_with_ai(fixed_code)

    # If no violations returned → fix successful
    if not validation_result:
        return {
            "status": "PASSED",
            "message": "Remediation successfully removed the vulnerability."
        }

    else:
        return {
            "status": "FAILED",
            "message": "Remediation did not fully resolve the issue.",
            "remaining_issues": validation_result
        }