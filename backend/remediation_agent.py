from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI()

def generate_remediation(terraform_resource, violation):

    prompt = f"""
You are a cloud security expert.

A Terraform resource contains a security misconfiguration.

Violation:
{violation}

Terraform Resource:
{terraform_resource}

Generate a corrected Terraform configuration that fixes the issue.

Requirements:
- Preserve original structure
- Only modify insecure configuration
- Return ONLY corrected Terraform code
- Do not include explanations
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a Terraform security remediation expert."},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    return response.choices[0].message.content.strip()