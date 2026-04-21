from openai import OpenAI
from dotenv import load_dotenv
import os
import json
from backend.rag import initialize_rag, search_similar_chunks


load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

index, stored_chunks = initialize_rag()

def extract_resource_blocks(terraform_text):
    resources = []
    lines = terraform_text.split("\n")

    current_block = []
    inside_resource = False

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("resource"):
            inside_resource = True
            current_block = [line]
        elif inside_resource:
            current_block.append(line)
            if stripped == "}":
                resources.append("\n".join(current_block))
                inside_resource = False

    return resources


def extract_resource_types(terraform_text):
    resource_types = []

    lines = terraform_text.split("\n")

    for line in lines:
        line = line.strip()

        if line.startswith("resource"):
            parts = line.split('"')
            if len(parts) > 1:
                resource_types.append(parts[1])

    return list(set(resource_types))


def analyze_with_ai(terraform_text):

    resource_blocks = extract_resource_blocks(terraform_text)
    final_results = []

    for block in resource_blocks:

        # Extract resource type
        first_line = block.split("\n")[0]
        parts = first_line.split('"')

        if len(parts) > 1:
            resource_type = parts[1]
        else:
            resource_type = "UNKNOWN"

        # Retrieve relevant policy for this resource
        query = f"AWS {resource_type} security best practices"

        retrieved_chunks = search_similar_chunks(
            query,
            index,
            stored_chunks,
            top_k=2
        )

        policy_context = "\n\n".join(set(retrieved_chunks))

        prompt = f"""
You are a cloud security expert.

Use the following security policy context to analyze the Terraform resource.

Security Policy Context:
{policy_context}

Terraform Resource:
{block}

Identify security misconfigurations.

Return ONLY valid JSON list with:
- rule_id
- resource_type
- resource_name
- issue
- severity
- policy_reference
- recommendation
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a strict security auditor that only outputs JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )

        ai_text = response.choices[0].message.content.strip()
        ai_text = ai_text.replace("```json", "").replace("```", "").strip()

        try:
            parsed_json = json.loads(ai_text)

            if isinstance(parsed_json, list):
                for item in parsed_json:
                    final_results.append({
                        "rule_id": item.get("rule_id", "AI_UNKNOWN"),
                        "resource": {
                            "type": item.get("resource_type", resource_type),
                            "name": item.get("resource_name", "UNKNOWN")
                        },
                        "issue": item.get("issue", ""),
                        "severity": item.get("severity", "MEDIUM"),
                        "policy_reference": item.get("policy_reference", "AI Generated Analysis"),
                        "recommendation": item.get("recommendation", "")
                    })

        except json.JSONDecodeError:
            continue

    return final_results
    
