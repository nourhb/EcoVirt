"""AWS EC2 burst node management."""
import boto3
from typing import Dict, Optional, List
from utils.logger import setup_logger
from config.settings import AWS_REGION, AWS_AMI_ID, AWS_INSTANCE_TYPE

logger = setup_logger("aws_burst")

class AWSBurstManager:
    """Manages AWS EC2 instances for cloud bursting."""
    
    def __init__(self):
        try:
            self.ec2 = boto3.client('ec2', region_name=AWS_REGION)
            logger.info(f"AWS EC2 client initialized for region {AWS_REGION}")
        except Exception as e:
            logger.error(f"Failed to initialize AWS client: {e}")
            self.ec2 = None
    
    def launch_burst_instance(self, tags: Optional[Dict[str, str]] = None) -> Optional[str]:
        """
        Launch a new AWS burst instance.
        
        Args:
            tags: Additional tags for the instance
        
        Returns:
            Instance ID if successful, None otherwise
        """
        if not self.ec2:
            logger.error("AWS client not initialized")
            return None
        
        default_tags = {
            'Name': 'ecovirt-burst',
            'ManagedBy': 'EcoVirt',
            'Environment': 'ecovirt'
        }
        
        if tags:
            default_tags.update(tags)
        
        tag_spec = [{
            'ResourceType': 'instance',
            'Tags': [{'Key': k, 'Value': v} for k, v in default_tags.items()]
        }]
        
        try:
            response = self.ec2.run_instances(
                ImageId=AWS_AMI_ID,
                MinCount=1,
                MaxCount=1,
                InstanceType=AWS_INSTANCE_TYPE,
                TagSpecifications=tag_spec
            )
            
            instance_id = response['Instances'][0]['InstanceId']
            logger.info(f"Launched AWS instance: {instance_id}")
            
            # Wait for running state
            waiter = self.ec2.get_waiter('instance_running')
            waiter.wait(InstanceIds=[instance_id])
            
            # Get public IP
            instance = self.ec2.describe_instances(InstanceIds=[instance_id])
            public_ip = instance['Reservations'][0]['Instances'][0].get('PublicIpAddress', 'N/A')
            
            logger.info(f"Instance {instance_id} is running with IP: {public_ip}")
            return instance_id
            
        except Exception as e:
            logger.error(f"Failed to launch AWS instance: {e}")
            return None
    
    def terminate_burst_instance(self, instance_id: str) -> bool:
        """Terminate an AWS burst instance."""
        if not self.ec2:
            return False
        
        try:
            self.ec2.terminate_instances(InstanceIds=[instance_id])
            logger.info(f"Terminated AWS instance: {instance_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to terminate instance {instance_id}: {e}")
            return False
    
    def list_burst_instances(self) -> List[Dict]:
        """List all EcoVirt burst instances."""
        if not self.ec2:
            return []
        
        try:
            response = self.ec2.describe_instances(
                Filters=[
                    {'Name': 'tag:ManagedBy', 'Values': ['EcoVirt']},
                    {'Name': 'instance-state-name', 'Values': ['running', 'pending']}
                ]
            )
            
            instances = []
            for reservation in response['Reservations']:
                for instance in reservation['Instances']:
                    instances.append({
                        'instance_id': instance['InstanceId'],
                        'state': instance['State']['Name'],
                        'public_ip': instance.get('PublicIpAddress', 'N/A'),
                        'instance_type': instance['InstanceType']
                    })
            
            return instances
        except Exception as e:
            logger.error(f"Failed to list instances: {e}")
            return []
    
    def get_instance_status(self, instance_id: str) -> Optional[Dict]:
        """Get status of a specific instance."""
        if not self.ec2:
            return None
        
        try:
            response = self.ec2.describe_instances(InstanceIds=[instance_id])
            instance = response['Reservations'][0]['Instances'][0]
            
            return {
                'instance_id': instance_id,
                'state': instance['State']['Name'],
                'public_ip': instance.get('PublicIpAddress', 'N/A'),
                'private_ip': instance.get('PrivateIpAddress', 'N/A')
            }
        except Exception as e:
            logger.error(f"Failed to get instance status: {e}")
            return None

