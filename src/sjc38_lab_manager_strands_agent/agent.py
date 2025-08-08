#!/usr/bin/env python3
"""
SJC38 Lab Manager Agent

A CLI agent for managing AWS Control Tower and Organizations.
"""

import logging
import sys
from typing import Any, Dict

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from .aws_client import AWSClientManager
from .organizations import OrganizationsManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize console for rich output
console = Console()

# Initialize AWS client manager
aws_manager = AWSClientManager()
orgs_manager = OrganizationsManager(aws_manager)


@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
def cli(verbose):
    """SJC38 Lab Manager - AWS Control Tower and Organizations Management Tool"""
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Verify AWS credentials on startup
    try:
        account_id = aws_manager.get_account_id()
        region = aws_manager.get_current_region()
        
        console.print(Panel(
            f"[green]✅ AWS Connection Verified[/green]\n"
            f"Account ID: [bold]{account_id}[/bold]\n"
            f"Region: [bold]{region}[/bold]",
            title="🚀 SJC38 Lab Manager",
            border_style="green"
        ))
    except Exception as e:
        console.print(Panel(
            f"[red]❌ AWS Connection Failed[/red]\n"
            f"Error: {str(e)}\n\n"
            f"Please ensure your AWS credentials are configured properly.",
            title="Connection Error",
            border_style="red"
        ))
        sys.exit(1)


@cli.command()
def list_ous():
    """List all organizational units in the AWS organization."""
    try:
        console.print("[yellow]📋 Fetching organizational units...[/yellow]")
        
        # Get roots first
        roots = orgs_manager.list_roots()
        ous = orgs_manager.get_all_organizational_units()
        
        if not ous:
            console.print("[yellow]No organizational units found.[/yellow]")
            return
        
        # Create a table
        table = Table(title="Organizational Units", show_header=True, header_style="bold magenta")
        table.add_column("Name", style="cyan", no_wrap=True)
        table.add_column("ID", style="green")
        table.add_column("ARN", style="dim")
        
        for ou in ous:
            table.add_row(ou['Name'], ou['Id'], ou['Arn'])
        
        console.print(table)
        console.print(f"\n[green]✅ Found {len(ous)} organizational units[/green]")
        
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
        logger.error(f"Failed to list organizational units: {e}")


@cli.command()
@click.argument('name')
@click.option('--parent-id', help='Parent ID (if not provided, will use root)')
def create_ou(name, parent_id):
    """Create a new organizational unit."""
    try:
        console.print(f"[yellow]🔨 Creating organizational unit '{name}'...[/yellow]")
        
        # If no parent_id provided, use the root
        if not parent_id:
            roots = orgs_manager.list_roots()
            if not roots:
                console.print("[red]❌ Error: No root organization found[/red]")
                return
            parent_id = roots[0]['Id']
            console.print(f"[dim]Using root {parent_id} as parent[/dim]")
        
        ou = orgs_manager.create_organizational_unit(parent_id, name)
        
        console.print(Panel(
            f"[green]✅ Successfully created organizational unit[/green]\n\n"
            f"Name: [bold]{ou['Name']}[/bold]\n"
            f"ID: [bold cyan]{ou['Id']}[/bold cyan]\n"
            f"ARN: [dim]{ou['Arn']}[/dim]",
            title="New Organizational Unit",
            border_style="green"
        ))
        
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
        logger.error(f"Failed to create organizational unit '{name}': {e}")


@cli.command()
@click.argument('ou_id')
def describe_ou(ou_id):
    """Get detailed information about a specific organizational unit."""
    try:
        console.print(f"[yellow]🔍 Getting details for OU {ou_id}...[/yellow]")
        
        ou = orgs_manager.describe_organizational_unit(ou_id)
        
        console.print(Panel(
            f"Name: [bold]{ou['Name']}[/bold]\n"
            f"ID: [bold cyan]{ou['Id']}[/bold cyan]\n"
            f"ARN: [dim]{ou['Arn']}[/dim]",
            title="Organizational Unit Details",
            border_style="blue"
        ))
        
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
        logger.error(f"Failed to get details for OU {ou_id}: {e}")


@cli.command()
def account_info():
    """Get current AWS account and region information."""
    try:
        account_id = aws_manager.get_account_id()
        region = aws_manager.get_current_region()
        
        console.print(Panel(
            f"Account ID: [bold]{account_id}[/bold]\n"
            f"Region: [bold]{region}[/bold]",
            title="🔍 AWS Account Information",
            border_style="blue"
        ))
        
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
        logger.error(f"Failed to get AWS account info: {e}")


@cli.command()
def interactive():
    """Start interactive mode for continuous operations."""
    console.print(Panel(
        "[green]🎯 Interactive Mode Started[/green]\n\n"
        "Available commands:\n"
        "• [bold]list[/bold] - List all organizational units\n"
        "• [bold]create <name>[/bold] - Create a new OU\n"
        "• [bold]describe <ou-id>[/bold] - Get OU details\n"
        "• [bold]info[/bold] - Show account information\n"
        "• [bold]help[/bold] - Show this help\n"
        "• [bold]exit[/bold] - Exit interactive mode",
        title="Interactive Mode",
        border_style="cyan"
    ))
    
    while True:
        try:
            command = console.input("\n[bold cyan]sjc38-lab-manager>[/bold cyan] ").strip()
            
            if not command:
                continue
            
            parts = command.split()
            cmd = parts[0].lower()
            
            if cmd == 'exit':
                console.print("[yellow]👋 Goodbye![/yellow]")
                break
            elif cmd == 'help':
                console.print(
                    "[bold]Available commands:[/bold]\n"
                    "• list - List all organizational units\n"
                    "• create <name> - Create a new OU\n"
                    "• describe <ou-id> - Get OU details\n"
                    "• info - Show account information\n"
                    "• exit - Exit interactive mode"
                )
            elif cmd == 'list':
                list_ous.callback()
            elif cmd == 'create' and len(parts) > 1:
                create_ou.callback(parts[1], None)
            elif cmd == 'describe' and len(parts) > 1:
                describe_ou.callback(parts[1])
            elif cmd == 'info':
                account_info.callback()
            else:
                console.print("[red]❌ Unknown command. Type 'help' for available commands.[/red]")
                
        except KeyboardInterrupt:
            console.print("\n[yellow]👋 Goodbye![/yellow]")
            break
        except Exception as e:
            console.print(f"[red]❌ Error: {str(e)}[/red]")


def main():
    """Main entry point for the CLI agent."""
    cli()


if __name__ == "__main__":
    main()