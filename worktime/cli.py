"""CLI interface for WorkTime application."""

from datetime import datetime

import click
from rich.console import Console
from rich.table import Table

from .core import WorkTimeTracker
from .utils import format_datetime, format_duration, parse_time_input

console = Console()
tracker = WorkTimeTracker()


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """WorkTime - A simple CLI for tracking working hours."""
    pass


@cli.command()
def login():
    """Start a new work session."""
    success, message, session = tracker.login()

    if success:
        console.print(f"[green]✓[/green] {message}")
        if session:
            console.print(f"  Started at: {format_datetime(session.start_time, include_date=False)}")
    else:
        console.print(f"[yellow]⚠[/yellow] {message}")


@cli.command()
def logout():
    """End the current work session."""
    success, message, session = tracker.logout()

    if success:
        console.print(f"[green]✓[/green] {message}")
        if session and session.duration_minutes:
            console.print(f"  Started at: {format_datetime(session.start_time, include_date=False)}")
            console.print(f"  Ended at: {format_datetime(session.end_time, include_date=False)}")
            console.print(f"  Duration: {format_duration(session.duration_minutes)}")
    else:
        console.print(f"[yellow]⚠[/yellow] {message}")


@cli.command()
def status():
    """Show current session status and today's total."""
    status_info = tracker.get_status()

    console.print("[bold]Current Status[/bold]")
    console.print()

    # Active session
    active_session = status_info["active_session"]
    if active_session:
        elapsed = datetime.now() - active_session.start_time
        elapsed_minutes = int(elapsed.total_seconds() / 60)
        console.print(f"[green]●[/green] Active session")
        console.print(f"  Started at: {format_datetime(active_session.start_time, include_date=False)}")
        console.print(f"  Elapsed: {format_duration(elapsed_minutes)}")
    else:
        console.print("[dim]No active session[/dim]")

    console.print()

    # Today's total
    today_total = status_info["today_total_minutes"]
    console.print(f"[bold]Today's Total:[/bold] {format_duration(today_total)}")

    # Show today's sessions
    today_sessions = [s for s in status_info["today_sessions"] if s.status == "completed"]
    if today_sessions:
        console.print(f"  Completed sessions: {len(today_sessions)}")


@cli.command()
@click.argument("start_time")
@click.argument("end_time")
@click.option("--date", "-d", help="Date for the entry (YYYY-MM-DD, defaults to today)")
def add(start_time, end_time, date):
    """Add a manual time entry (format: HH:MM HH:MM)."""
    try:
        # Parse date
        if date:
            try:
                entry_date = datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                console.print("[red]✗[/red] Invalid date format. Use YYYY-MM-DD")
                return
        else:
            entry_date = datetime.now()

        # Parse times
        start_dt = parse_time_input(start_time, entry_date)
        end_dt = parse_time_input(end_time, entry_date)

        # Add entry
        success, message, session = tracker.add_manual_entry(entry_date, start_dt, end_dt)

        if success:
            console.print(f"[green]✓[/green] {message}")
            if session and session.duration_minutes:
                console.print(f"  Date: {format_datetime(session.start_time, include_time=False)}")
                console.print(f"  Time: {format_datetime(start_dt, include_date=False)} - {format_datetime(end_dt, include_date=False)}")
                console.print(f"  Duration: {format_duration(session.duration_minutes)}")
        else:
            console.print(f"[red]✗[/red] {message}")

    except ValueError as e:
        console.print(f"[red]✗[/red] {str(e)}")


@cli.command()
@click.option("--limit", "-n", default=10, help="Number of sessions to show")
@click.option("--show-id", is_flag=True, help="Show session IDs")
def list(limit, show_id):
    """List recent work sessions."""
    sessions = tracker.get_recent_sessions(limit)

    if not sessions:
        console.print("[dim]No sessions found[/dim]")
        return

    table = Table(title="Recent Sessions")
    if show_id:
        table.add_column("ID", style="dim", no_wrap=True)
    table.add_column("Date", style="cyan")
    table.add_column("Start", style="green")
    table.add_column("End", style="red")
    table.add_column("Duration", style="yellow")

    for session in sessions:
        if session.start_time and session.end_time:
            row = []
            if show_id:
                row.append(session.id[:8])  # Show first 8 chars of ID
            row.extend([
                format_datetime(session.start_time, include_time=False),
                format_datetime(session.start_time, include_date=False),
                format_datetime(session.end_time, include_date=False),
                format_duration(session.duration_minutes or 0),
            ])
            table.add_row(*row)

    console.print(table)
    if not show_id:
        console.print("\n[dim]Tip: Use --show-id to see session IDs for editing/deleting[/dim]")


@cli.command()
@click.argument("session_id")
def delete(session_id):
    """Delete a work session by ID."""
    # Allow partial ID matches (first 8 chars)
    sessions = tracker.storage.load_sessions()
    matching_session = None

    for session in sessions:
        if session.id.startswith(session_id):
            matching_session = session
            break

    if not matching_session:
        console.print(f"[red]✗[/red] Session not found: {session_id}")
        console.print("\n[dim]Use 'worktime list --show-id' to see session IDs[/dim]")
        return

    # Show session details before deletion
    console.print(f"\n[yellow]About to delete:[/yellow]")
    console.print(f"  Date: {format_datetime(matching_session.start_time, include_time=False)}")
    console.print(f"  Time: {format_datetime(matching_session.start_time, include_date=False)} - {format_datetime(matching_session.end_time, include_date=False)}")
    console.print(f"  Duration: {format_duration(matching_session.duration_minutes or 0)}")

    # Confirm deletion
    if click.confirm("\nAre you sure you want to delete this session?"):
        success, message, session = tracker.delete_session(matching_session.id)
        if success:
            console.print(f"[green]✓[/green] {message}")
        else:
            console.print(f"[red]✗[/red] {message}")
    else:
        console.print("[dim]Deletion cancelled[/dim]")


@cli.command()
@click.argument("session_id")
@click.argument("start_time")
@click.argument("end_time")
def edit(session_id, start_time, end_time):
    """Edit a work session's times (ID START END in HH:MM format)."""
    # Allow partial ID matches (first 8 chars)
    sessions = tracker.storage.load_sessions()
    matching_session = None

    for session in sessions:
        if session.id.startswith(session_id):
            matching_session = session
            break

    if not matching_session:
        console.print(f"[red]✗[/red] Session not found: {session_id}")
        console.print("\n[dim]Use 'worktime list --show-id' to see session IDs[/dim]")
        return

    try:
        # Parse new times using the session's date
        session_date = matching_session.start_time
        start_dt = parse_time_input(start_time, session_date)
        end_dt = parse_time_input(end_time, session_date)

        # Show before/after
        console.print(f"\n[yellow]Current:[/yellow]")
        console.print(f"  Date: {format_datetime(matching_session.start_time, include_time=False)}")
        console.print(f"  Time: {format_datetime(matching_session.start_time, include_date=False)} - {format_datetime(matching_session.end_time, include_date=False)}")
        console.print(f"  Duration: {format_duration(matching_session.duration_minutes or 0)}")

        duration_minutes = int((end_dt - start_dt).total_seconds() / 60)
        console.print(f"\n[green]New:[/green]")
        console.print(f"  Date: {format_datetime(start_dt, include_time=False)}")
        console.print(f"  Time: {format_datetime(start_dt, include_date=False)} - {format_datetime(end_dt, include_date=False)}")
        console.print(f"  Duration: {format_duration(duration_minutes)}")

        # Confirm edit
        if click.confirm("\nApply these changes?"):
            success, message, session = tracker.edit_session(matching_session.id, start_dt, end_dt)
            if success:
                console.print(f"\n[green]✓[/green] {message}")
            else:
                console.print(f"\n[red]✗[/red] {message}")
        else:
            console.print("[dim]Edit cancelled[/dim]")

    except ValueError as e:
        console.print(f"[red]✗[/red] {str(e)}")


@cli.command()
@click.option("--weekly", "-w", is_flag=True, help="Show weekly summary")
@click.option("--monthly", "-m", help="Show monthly summary (format: YYYY-MM)")
def summary(weekly, monthly):
    """Show time summary (daily by default)."""
    if monthly:
        # Parse monthly format
        try:
            year, month = map(int, monthly.split("-"))
            monthly_data = tracker.get_monthly_summary(year, month)

            console.print(f"[bold]Monthly Summary - {year}-{month:02d}[/bold]")
            console.print()

            # Create table
            table = Table()
            table.add_column("Date", style="cyan")
            table.add_column("Sessions", justify="right")
            table.add_column("Duration", style="yellow", justify="right")

            # Only show days with sessions
            for day_key in sorted(monthly_data["daily_totals"].keys()):
                day_data = monthly_data["daily_totals"][day_key]
                if day_data["minutes"] > 0:
                    table.add_row(
                        day_data["date"].strftime("%Y-%m-%d (%a)"),
                        str(day_data["sessions"]),
                        format_duration(day_data["minutes"]),
                    )

            console.print(table)
            console.print()
            console.print(f"[bold]Total:[/bold] {format_duration(monthly_data['total_minutes'])}")
            console.print(f"[bold]Working Days:[/bold] {monthly_data['working_days']}")
            console.print(f"[bold]Daily Average:[/bold] {format_duration(monthly_data['avg_minutes_per_day'])}")

        except (ValueError, KeyError):
            console.print("[red]✗[/red] Invalid monthly format. Use YYYY-MM (e.g., 2026-02)")

    elif weekly:
        # Weekly summary
        weekly_data = tracker.get_weekly_summary()

        week_start = weekly_data["week_start"]
        week_end = weekly_data["week_end"]

        console.print(f"[bold]Weekly Summary[/bold]")
        console.print(f"{format_datetime(week_start, include_time=False)} to {format_datetime(week_end, include_time=False)}")
        console.print()

        # Create table
        table = Table()
        table.add_column("Date", style="cyan")
        table.add_column("Day", style="dim")
        table.add_column("Sessions", justify="right")
        table.add_column("Duration", style="yellow", justify="right")

        for day_key in sorted(weekly_data["daily_totals"].keys()):
            day_data = weekly_data["daily_totals"][day_key]
            table.add_row(
                day_data["date"].strftime("%Y-%m-%d"),
                day_data["date"].strftime("%a"),
                str(day_data["sessions"]) if day_data["minutes"] > 0 else "-",
                format_duration(day_data["minutes"]) if day_data["minutes"] > 0 else "-",
            )

        console.print(table)
        console.print()
        console.print(f"[bold]Total:[/bold] {format_duration(weekly_data['total_minutes'])}")
        console.print(f"[bold]Working Days:[/bold] {weekly_data['working_days']}")
        console.print(f"[bold]Daily Average:[/bold] {format_duration(weekly_data['avg_minutes_per_day'])}")

    else:
        # Daily summary (default)
        daily_data = tracker.get_daily_summary()

        console.print(f"[bold]Daily Summary - {format_datetime(daily_data['date'], include_time=False)}[/bold]")
        console.print()

        if not daily_data["sessions"]:
            console.print("[dim]No completed sessions today[/dim]")
            return

        # Create table
        table = Table()
        table.add_column("Start", style="green")
        table.add_column("End", style="red")
        table.add_column("Duration", style="yellow", justify="right")

        for session in daily_data["sessions"]:
            if session.start_time and session.end_time:
                table.add_row(
                    format_datetime(session.start_time, include_date=False),
                    format_datetime(session.end_time, include_date=False),
                    format_duration(session.duration_minutes or 0),
                )

        console.print(table)
        console.print()
        console.print(f"[bold]Total:[/bold] {format_duration(daily_data['total_minutes'])}")
        console.print(f"[bold]Sessions:[/bold] {daily_data['session_count']}")


if __name__ == "__main__":
    cli()
