# OpenStack Variables
variable "openstack_auth_url" {
  description = "OpenStack authentication URL"
  type        = string
  default     = "http://localhost:5000/v3"
}

variable "openstack_username" {
  description = "OpenStack username"
  type        = string
  default     = "admin"
}

variable "openstack_password" {
  description = "OpenStack password"
  type        = string
  sensitive   = true
}

variable "openstack_project_name" {
  description = "OpenStack project name"
  type        = string
  default     = "admin"
}

variable "openstack_region" {
  description = "OpenStack region"
  type        = string
  default     = "RegionOne"
}

variable "openstack_image_id" {
  description = "OpenStack image ID for VMs"
  type        = string
}

variable "openstack_flavor_id" {
  description = "OpenStack flavor ID for VMs"
  type        = string
}

variable "openstack_key_pair" {
  description = "OpenStack key pair name"
  type        = string
  default     = "ecovirt-key"
}

variable "openstack_network_name" {
  description = "OpenStack network name"
  type        = string
  default     = "private"
}

variable "worker_count" {
  description = "Number of OpenStack worker nodes"
  type        = number
  default     = 3
}

# AWS Variables
variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "aws_access_key_id" {
  description = "AWS access key ID"
  type        = string
  sensitive   = true
}

variable "aws_secret_access_key" {
  description = "AWS secret access key"
  type        = string
  sensitive   = true
}

variable "aws_ami_id" {
  description = "AWS AMI ID"
  type        = string
  default     = "ami-0c55b159cbfafe1f0"
}

variable "aws_instance_type" {
  description = "AWS instance type"
  type        = string
  default     = "t3.medium"
}

variable "aws_burst_count" {
  description = "Number of AWS burst nodes"
  type        = number
  default     = 0
}

