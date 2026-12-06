#!/usr/bin/env python3
"""
TG COLLECTOR - Advanced Telegram Terminal Edition
Main application entry point.
"""

import sys
import os
import asyncio
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config import Config
from database import db
from dashboard.interface import TerminalInterface
from auth.login import AuthManager


async def main():
    """Main application entry point."""
    # Validate configuration
    valid, errors = Config.validate()
    if not valid:
        print("\n⚠ Configuration Error:")
        for error in errors:
            print(f"  • {error}")
        print("\nPlease copy .env.example to .env and configure your API credentials.")
        print("Get credentials from: https://my.telegram.org\n")
        return 1

    # Initialize interface
    interface = TerminalInterface()

    # Show banner
    interface.show_banner()

    # Check for existing session
    auth_manager = AuthManager()
    if auth_manager.has_valid_session():
        interface.show_session_status(connected=True)
        # Try to restore session
        client = await auth_manager.get_client()
        if client and await client.is_user_authorized():
            me = await client.get_me()
            interface.show_session_status(connected=True, user=me)
        else:
            interface.show_session_status(connected=False)
    else:
        interface.show_session_status(connected=False)

    # Main menu loop
    while True:
        try:
            choice = interface.show_main_menu()

            if choice == 1:  # Connect Telegram Account
                await handle_connect_account(interface, auth_manager)

            elif choice == 2:  # Account Information
                await handle_account_info(interface, auth_manager)

            elif choice == 3:  # Public Group Analyzer
                await handle_group_analyzer(interface, auth_manager)

            elif choice == 4:  # Authorized Data Export
                await handle_data_export(interface, auth_manager)

            elif choice == 5:  # Export History
                handle_export_history(interface)

            elif choice == 6:  # Account Settings
                await handle_account_settings(interface, auth_manager)

            elif choice == 7:  # Security Settings
                handle_security_settings(interface)

            elif choice == 8:  # About Project
                interface.show_about()

            elif choice == 9:  # Exit
                interface.show_exit()
                break

        except KeyboardInterrupt:
            interface.show_exit()
            break
        except Exception as e:
            interface.show_error(f"Unexpected error: {str(e)}")
            continue

    return 0


async def handle_connect_account(interface: 'TerminalInterface', auth_manager: 'AuthManager'):
    """Handle Telegram account connection."""
    interface.show_section_header("CONNECT TELEGRAM ACCOUNT")

    # Check if already connected
    if auth_manager.has_valid_session():
        client = await auth_manager.get_client()
        if client and await client.is_user_authorized():
            me = await client.get_me()
            interface.show_info(f"Already connected as @{me.username or me.first_name}")
            if not interface.confirm("Disconnect current account and connect a new one?"):
                return

    # Get API credentials
    api_id = interface.prompt_input("API ID", default=Config.API_ID)
    api_hash = interface.prompt_password("API Hash", default=Config.API_HASH)

    if not api_id or not api_hash:
        interface.show_error("API ID and API Hash are required.")
        return

    # Get phone number
    phone = interface.prompt_input("Phone Number (with country code)", placeholder="+1234567890")
    if not phone:
        interface.show_error("Phone number is required.")
        return

    # Start authentication
    interface.show_loading("Connecting to Telegram...")

    try:
        client = await auth_manager.start_authentication(api_id, api_hash, phone)

        # Request code
        interface.show_loading("Sending verification code...")
        sent_code = await auth_manager.send_code(client, phone)

        interface.show_success(f"Verification code sent via {sent_code.type}")

        # Get verification code
        code = interface.prompt_input("Enter verification code", placeholder="12345")
        if not code:
            interface.show_error("Verification code is required.")
            await client.disconnect()
            return

        # Sign in
        interface.show_loading("Verifying code...")
        user = await auth_manager.sign_in(client, phone, code)

        if user:
            # Save account info
            db.save_account_info({
                "user_id": user.id,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "phone": phone,
                "connected_at": __import__('datetime').datetime.now().isoformat()
            })
            interface.show_success(f"Successfully connected as @{user.username or user.first_name}")
            interface.show_session_status(connected=True, user=user)
        else:
            # Handle 2FA
            interface.show_warning("Two-step verification is enabled.")
            password = interface.prompt_password("Enter your 2FA password")
            if password:
                interface.show_loading("Verifying password...")
                user = await auth_manager.sign_in_with_password(client, password)
                if user:
                    db.save_account_info({
                        "user_id": user.id,
                        "username": user.username,
                        "first_name": user.first_name,
                        "last_name": user.last_name,
                        "phone": phone,
                        "connected_at": __import__('datetime').datetime.now().isoformat()
                    })
                    interface.show_success(f"Successfully connected as @{user.username or user.first_name}")
                    interface.show_session_status(connected=True, user=user)
                else:
                    interface.show_error("Invalid 2FA password.")
            else:
                interface.show_error("2FA password required.")

    except Exception as e:
        interface.show_error(f"Authentication failed: {str(e)}")
    finally:
        await auth_manager.cleanup()


async def handle_account_info(interface: 'TerminalInterface', auth_manager: 'AuthManager'):
    """Display account information."""
    interface.show_section_header("ACCOUNT INFORMATION")

    if not auth_manager.has_valid_session():
        interface.show_warning("No active session. Please connect your account first.")
        return

    client = await auth_manager.get_client()
    if not client or not await client.is_user_authorized():
        interface.show_error("Session expired. Please reconnect.")
        return

    try:
        me = await client.get_me()
        interface.show_account_details({
            "user_id": me.id,
            "username": me.username,
            "first_name": me.first_name,
            "last_name": me.last_name,
            "phone": me.phone,
            "premium": getattr(me, 'premium', False),
            "verified": getattr(me, 'verified', False),
        })
    except Exception as e:
        interface.show_error(f"Failed to get account info: {str(e)}")


async def handle_group_analyzer(interface: 'TerminalInterface', auth_manager: 'AuthManager'):
    """Analyze a public Telegram group."""
    interface.show_section_header("PUBLIC GROUP ANALYZER")

    if not auth_manager.has_valid_session():
        interface.show_warning("No active session. Please connect your account first.")
        return

    client = await auth_manager.get_client()
    if not client or not await client.is_user_authorized():
        interface.show_error("Session expired. Please reconnect.")
        return

    # Get group link
    group_link = interface.prompt_input(
        "Public Group Link",
        placeholder="https://t.me/example_group or @example_group"
    )

    if not group_link:
        interface.show_error("Group link is required.")
        return

    # Validate and analyze
    from modules.group_analyzer import GroupAnalyzer

    analyzer = GroupAnalyzer(client, interface)
    await analyzer.analyze(group_link)


async def handle_data_export(interface: 'TerminalInterface', auth_manager: 'AuthManager'):
    """Export authorized data from a group."""
    interface.show_section_header("AUTHORIZED DATA EXPORT")

    if not auth_manager.has_valid_session():
        interface.show_warning("No active session. Please connect your account first.")
        return

    client = await auth_manager.get_client()
    if not client or not await client.is_user_authorized():
        interface.show_error("Session expired. Please reconnect.")
        return

    group_link = interface.prompt_input(
        "Public Group Link",
        placeholder="https://t.me/example_group or @example_group"
    )

    if not group_link:
        interface.show_error("Group link is required.")
        return

    # Export format selection
    format_choice = interface.select_format()
    if not format_choice:
        return

    from modules.exporter import DataExporter
    from modules.group_analyzer import GroupAnalyzer

    analyzer = GroupAnalyzer(client, interface)
    exporter = DataExporter(interface)

    interface.show_loading("Analyzing group and collecting authorized data...")
    result = await analyzer.analyze(group_link, collect_usernames=True)

    if result and result.get("usernames"):
        interface.show_loading(f"Exporting {len(result['usernames'])} records...")
        export_result = await exporter.export(
            usernames=result["usernames"],
            group_info=result["group_info"],
            format_type=format_choice
        )

        if export_result:
            # Save to history
            db.add_export_record({
                "export_date": __import__('datetime').datetime.now().isoformat(),
                "group_name": result["group_info"].get("title", "Unknown"),
                "group_link": group_link,
                "record_count": len(result["usernames"]),
                "export_format": format_choice,
                "file_path": export_result["file_path"],
                "status": "completed"
            })
            interface.show_success(f"Exported {len(result['usernames'])} usernames to {export_result['file_path']}")
        else:
            interface.show_error("Export failed.")
    else:
        interface.show_warning("No accessible usernames found or collection not authorized.")


def handle_export_history(interface: 'TerminalInterface'):
    """Display export history."""
    interface.show_section_header("EXPORT HISTORY")

    history = db.get_export_history(limit=20)

    if not history:
        interface.show_info("No export history found.")
        return

    interface.show_export_history(history)


async def handle_account_settings(interface: 'TerminalInterface', auth_manager: 'AuthManager'):
    """Account settings menu."""
    interface.show_section_header("ACCOUNT SETTINGS")

    account = db.get_account_info()

    if account:
        interface.show_account_details(account)

        options = [
            "Disconnect Account",
            "Clear Local Session",
            "Back to Main Menu"
        ]
        choice = interface.select_option("Account Settings", options)

        if choice == 0:  # Disconnect
            if interface.confirm("Disconnect your Telegram account? This will remove the local session."):
                await auth_manager.disconnect()
                db.clear_account_info()
                interface.show_success("Account disconnected successfully.")
        elif choice == 1:  # Clear session
            if interface.confirm("Clear local session file? You will need to re-authenticate."):
                auth_manager.clear_session()
                interface.show_success("Local session cleared.")
    else:
        interface.show_info("No account connected.")
        if interface.confirm("Connect an account now?"):
            await handle_connect_account(interface, auth_manager)


def handle_security_settings(interface: 'TerminalInterface'):
    """Security settings menu."""
    interface.show_section_header("SECURITY SETTINGS")

    interface.show_security_info()

    options = [
        "View Session File Permissions",
        "Export Data Cleanup",
        "Back to Main Menu"
    ]
    choice = interface.select_option("Security Settings", options)

    if choice == 0:
        interface.show_session_permissions()
    elif choice == 1:
        if interface.confirm("Delete all local export files? This cannot be undone."):
            from config import Config
            import shutil
            if Config.EXPORT_DIR.exists():
                shutil.rmtree(Config.EXPORT_DIR)
                Config.EXPORT_DIR.mkdir(parents=True, exist_ok=True)
            db.clear_export_history()
            interface.show_success("Export data cleaned up.")


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
        sys.exit(0)