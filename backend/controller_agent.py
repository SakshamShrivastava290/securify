from remediation_agent import generate_remediation
from validator_agent import validate_remediation


def remediation_loop(resource_block, violation, max_attempts=3):

    attempts = []

    current_code = resource_block

    for attempt in range(max_attempts):

        fixed_code = generate_remediation(
            current_code,
            violation["issue"]
        )

        # Remove markdown formatting
        fixed_code = fixed_code.replace("```hcl", "").replace("```", "").strip()

        validation = validate_remediation(fixed_code)

        attempts.append({
            "attempt": attempt + 1,
            "fixed_code": fixed_code,
            "validation": validation
        })

        if validation["status"] == "PASSED":
            return {
                "final_status": "RESOLVED",
                "attempts": attempts
            }

        current_code = fixed_code

    return {
        "final_status": "FAILED",
        "attempts": attempts
    }