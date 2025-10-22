import boto3

import time

# ----------------------------
# Configurations
# ----------------------------
REGION = "us-east-1"  # your desired region
AMI_ID = "ami-0341d95f75f311023"  # replace with a Linux AMI ID for your region
INSTANCE_TYPE = "t2.micro"
KEY_NAME = "my key pair"  # existing key pair
SECURITY_GROUP_ID = "sg-030954143c78af959"  # your security group allowing SSH+HTTP
WAIT_BEFORE_TERMINATE = 600  # 10 minutes (in seconds)

# ----------------------------
# User data script (runs on first boot)
# ----------------------------
USER_DATA = """#!/bin/bash
dnf update -y
dnf install nginx -y
systemctl enable nginx
systemctl start nginx

cat > /usr/share/nginx/html/index.html <<EOF
<!DOCTYPE html>
<html>
<head>
  <title>My EC2 Web Page</title>
</head>
<body>
  <h1>Hello from automated EC2! My name is Pulkit!</h1>
  <p>This instance will self-terminate after 10 minutes.</p>
</body>
</html>
EOF
"""

# ----------------------------
# Create EC2 client
# ----------------------------
ec2 = boto3.resource("ec2", region_name=REGION)

# ----------------------------
# Launch EC2 instance
# ----------------------------
instance = ec2.create_instances(
    ImageId=AMI_ID,
    InstanceType=INSTANCE_TYPE,
    KeyName=KEY_NAME,
    SecurityGroupIds=[SECURITY_GROUP_ID],
    MinCount=1,
    MaxCount=1,
    UserData=USER_DATA,
)

print("Launching EC2 instance...")
instance_id = instance[0].id
print(f"Instance ID: {instance_id}")

# ----------------------------
# Wait until instance is running
# ----------------------------
instance[0].wait_until_running()
instance[0].reload()
public_ip = instance[0].public_ip_address
print(f"Instance is running. Public IP: {public_ip}")
print(f"Visit http://{public_ip} to see your static page!")

# ----------------------------
# Wait before termination
# ----------------------------
print(f"⏳ Waiting {WAIT_BEFORE_TERMINATE/60} minutes before termination...")
time.sleep(WAIT_BEFORE_TERMINATE)

# ----------------------------
# Terminate the instance
# ----------------------------
print("Terminating instance...")
instance.terminate()
instance.wait_until_terminated()
print(f"✅ Instance {instance_id} has been terminated successfully.")