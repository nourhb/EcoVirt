terraform {
  required_version = ">= 1.0"
  
  required_providers {
    openstack = {
      source  = "terraform-provider-openstack/openstack"
      version = "~> 1.48"
    }
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# OpenStack Provider
provider "openstack" {
  auth_url    = var.openstack_auth_url
  user_name   = var.openstack_username
  password    = var.openstack_password
  tenant_name = var.openstack_project_name
  region      = var.openstack_region
}

# AWS Provider
provider "aws" {
  region     = var.aws_region
  access_key = var.aws_access_key_id
  secret_key = var.aws_secret_access_key
}

# OpenStack Compute Instances (Workers)
resource "openstack_compute_instance_v2" "worker" {
  count     = var.worker_count
  name      = "ecovirt-worker-${count.index}"
  image_id  = var.openstack_image_id
  flavor_id = var.openstack_flavor_id
  key_pair  = var.openstack_key_pair
  
  network {
    name = var.openstack_network_name
  }
  
  metadata = {
    role        = "worker"
    environment = "ecovirt"
  }
}

# AWS Burst Nodes (scaled dynamically by AI)
resource "aws_instance" "burst_node" {
  count         = var.aws_burst_count
  ami           = var.aws_ami_id
  instance_type = var.aws_instance_type
  
  tags = {
    Name        = "ecovirt-burst-${count.index}"
    Environment = "ecovirt"
    ManagedBy   = "terraform"
  }
  
  user_data = <<-EOF
    #!/bin/bash
    # Install monitoring agent
    apt-get update
    apt-get install -y prometheus-node-exporter
  EOF
}

