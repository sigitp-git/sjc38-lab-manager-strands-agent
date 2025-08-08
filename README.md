# SJC38 Lab Manager Strands Agent

A Strands agent for managing AWS Control Tower and Organizations in the SJC38 lab environment.

## Features

- **AWS Organizations Management**: Create, list, and manage organizational units
- **AWS Control Tower Integration**: Manage landing zones and controls
- **AWS Resource Access Manager**: Handle resource sharing across accounts
- **Interactive Agent Interface**: Natural language interaction for AWS operations

## Installation

```bash
# Install with uv
uv sync --extra dev

# Or with pip
pip install -e .
```

## Usage

### Running the Agent Locally

```bash
# Start the agent
uv run sjc38-lab-manager-strands-agent

# Or directly with Python
python -m sjc38_lab_manager_strands_agent.agent
```

### Example Interactions

```
> List all organizational units in the lab
> Create a new OU called "Development-Environment"
> Show me the current Control Tower landing zone status
> Create a resource share for VPC subnets
```

## Configuration

Set your AWS credentials and region:

```bash
export AWS_PROFILE=your-profile
export AWS_REGION=us-east-1
```

## Development

```bash
# Install development dependencies
uv sync --extra dev

# Run tests
uv run pytest

# Format code
uv run black .
uv run isort .

# Type checking
uv run mypy .
```

## AWS Permissions Required

The agent requires the following AWS permissions:

### AWS Organizations
- `organizations:ListRoots`
- `organizations:ListOrganizationalUnitsForParent`
- `organizations:CreateOrganizationalUnit`
- `organizations:DescribeOrganizationalUnit`
- `organizations:ListTagsForResource`
- `organizations:TagResource`

### AWS Control Tower
- `controltower:CreateLandingZone`
- `controltower:GetLandingZone`
- `controltower:ListEnabledControls`
- `controltower:EnableControl`
- `controltower:DisableControl`

### AWS Resource Access Manager
- `ram:CreateResourceShare`
- `ram:GetResourceShares`
- `ram:AssociateResourceShare`
- `ram:GetResourceShareInvitations`
- `ram:AcceptResourceShareInvitation`

## License

MIT License