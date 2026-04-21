import hcl2

def parse_terraform(file_path):
    with open(file_path, "r") as f:
        data = hcl2.load(f)

    resources_list = []

    if "resource" in data:
        for resource in data["resource"]:
            for resource_type, resource_body in resource.items():
                for resource_name, config in resource_body.items():
                    resources_list.append({
                        "resource_type": resource_type,
                        "resource_name": resource_name,
                        "config": config
                    })

    return resources_list
