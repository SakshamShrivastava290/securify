RULE_METADATA = {
    "SG_OPEN_001": {
        "description": "Security group allows ingress from 0.0.0.0/0",
        "severity": "HIGH",
        "policy_reference": "AWS Security Best Practices - Restrict Security Group Access"
    },
    "IAM_WILDCARD_001": {
        "description": "IAM policy contains wildcard (*) permissions",
        "severity": "CRITICAL",
        "policy_reference": "AWS IAM Best Practices - Apply Least Privilege"
    },
    "S3_PUBLIC_001": {
        "description": "S3 public access block not fully enabled",
        "severity": "HIGH",
        "policy_reference": "AWS S3 Security Best Practices - Block Public Access"
    },
    "EBS_ENCRYPT_001": {
        "description": "EBS volume not encrypted",
        "severity": "HIGH",
        "policy_reference": "AWS EBS Security Best Practices - Enable Encryption"
    },
    "S3_ENCRYPT_001": {
        "description": "S3 bucket missing server-side encryption",
        "severity": "HIGH",
        "policy_reference": "AWS S3 Security Best Practices - Enable Encryption"
    }
}


def contains_wildcard(field):
    if field == "*":
        return True
    if isinstance(field, list) and "*" in field:
        return True
    return False


# -------------------------------
# Rule 1: Open Security Group
# -------------------------------
def check_security_group(resource):
    violations = []

    if resource["resource_type"] == "aws_security_group":
        config = resource["config"]

        for rule in config.get("ingress", []):
            for rule in config["ingress"]:
                if "cidr_blocks" in rule and "0.0.0.0/0" in rule["cidr_blocks"]:
                    violations.append({
                        "rule_id": "SG_OPEN_001",
                        "resource": {
                            "type": resource["resource_type"],
                            "name": resource["resource_name"]
                        },
                        "issue": RULE_METADATA["SG_OPEN_001"]["description"],
                        "severity": RULE_METADATA["SG_OPEN_001"]["severity"],
                        "policy_reference": RULE_METADATA["SG_OPEN_001"]["policy_reference"],
                        "recommendation": "Restrict CIDR blocks to trusted IP ranges instead of 0.0.0.0/0."
                    })

    return violations


# -------------------------------
# Rule 2: IAM Wildcard
# -------------------------------
def check_iam_wildcard(resource):
    violations = []

    if resource["resource_type"] == "aws_iam_policy":
        config = resource["config"]

        if "policy" in config and isinstance(config["policy"], dict):
            statements = config["policy"].get("Statement", [])

            for statement in statements:
                action = statement.get("Action", "")
                resource_field = statement.get("Resource", "")

                if contains_wildcard(action) or contains_wildcard(resource_field):
                    violations.append({
                        "rule_id": "IAM_WILDCARD_001",
                        "resource": {
                            "type": resource["resource_type"],
                            "name": resource["resource_name"]
                        },
                        "issue": RULE_METADATA["IAM_WILDCARD_001"]["description"],
                        "severity": RULE_METADATA["IAM_WILDCARD_001"]["severity"],
                        "policy_reference": RULE_METADATA["IAM_WILDCARD_001"]["policy_reference"],
                        "recommendation": "Apply the Principle of Least Privilege by specifying exact actions and resources instead of wildcard (*) permissions."
                    })
    return violations


# -------------------------------
# Rule 3: Public S3 Access
# -------------------------------
def check_s3_public(resource):
    violations = []

    if resource["resource_type"] == "aws_s3_bucket_public_access_block":
        config = resource["config"]

        block_public_acls = config.get("block_public_acls", True)
        block_public_policy = config.get("block_public_policy", True)
        restrict_public_buckets = config.get("restrict_public_buckets", True)

        if (block_public_acls is False or
            block_public_policy is False or
            restrict_public_buckets is False):

            violations.append({
                "rule_id": "S3_PUBLIC_001",
                "resource": {
                    "type": resource["resource_type"],
                    "name": resource["resource_name"]
                },
                "issue": RULE_METADATA["S3_PUBLIC_001"]["description"],
                "severity": RULE_METADATA["S3_PUBLIC_001"]["severity"],
                "policy_reference": RULE_METADATA["S3_PUBLIC_001"]["policy_reference"],
                "recommendation": "Enable block_public_acls, block_public_policy, and restrict_public_buckets to prevent public access."
            })

    return violations


# -------------------------------
# Rule 4: Unencrypted EBS
# -------------------------------
def check_ebs_encryption(resource):
    violations = []

    if resource["resource_type"] == "aws_ebs_volume":
        config = resource["config"]

        encrypted = config.get("encrypted", False)

        if encrypted is False:
            violations.append({
                "rule_id": "EBS_ENCRYPT_001",
                "resource": {
                    "type": resource["resource_type"],
                    "name": resource["resource_name"]
                },
                "issue": RULE_METADATA["EBS_ENCRYPT_001"]["description"],
                "severity": RULE_METADATA["EBS_ENCRYPT_001"]["severity"],
                "policy_reference": RULE_METADATA["EBS_ENCRYPT_001"]["policy_reference"],
                "recommendation": "Enable encryption by setting 'encrypted = true' to protect data at rest."
            })

    return violations


# -------------------------------
# Rule 5: Missing S3 Encryption
# -------------------------------
def check_s3_encryption(resource):
    violations = []

    if resource["resource_type"] == "aws_s3_bucket":
        config = resource["config"]

        if "server_side_encryption_configuration" not in config:
            violations.append({
                "rule_id": "S3_ENCRYPT_001",
                "resource": {
                    "type": resource["resource_type"],
                    "name": resource["resource_name"]
                },
                "issue": RULE_METADATA["S3_ENCRYPT_001"]["description"],
                "severity": RULE_METADATA["S3_ENCRYPT_001"]["severity"],
                "policy_reference": RULE_METADATA["S3_ENCRYPT_001"]["policy_reference"],
                "recommendation": "Enable server-side encryption using AES256 or KMS to protect stored data."
            })

    return violations


# -------------------------------
# Main Analyzer Function
# -------------------------------
def analyze_resources(resources):
    violations = []

    for resource in resources:
        violations.extend(check_security_group(resource))
        violations.extend(check_iam_wildcard(resource))
        violations.extend(check_s3_public(resource))
        violations.extend(check_ebs_encryption(resource))
        violations.extend(check_s3_encryption(resource))

    return violations