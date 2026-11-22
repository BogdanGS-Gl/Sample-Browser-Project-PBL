#!/usr/bin/env python3
"""
Interactive Transcript Viewer for WhisperX JSON Outputs.
Supports dialogue reading with pager, speaker grouping, search, stats, and markdown export.
"""

import sys
import os
import json
import glob
import re
import shutil
import subprocess

# Ensure LESS understands ANSI color escape codes (-R)
if "LESS" not in os.environ or "-R" not in os.environ["LESS"]:
    os.environ["LESS"] = (os.environ.get("LESS", "") + " -R").strip()

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich.pager import Pager
    from rich import box
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


class ColorPager(Pager if RICH_AVAILABLE else object):
    """Pager that invokes `less -R` to properly render ANSI colors instead of raw ESC codes."""
    def show(self, content: str) -> None:
        less_path = shutil.which("less")
        if less_path and sys.stdout.isatty():
            env = os.environ.copy()
            env["LESS"] = "-R"
            try:
                subprocess.run([less_path, "-R"], input=content, text=True, env=env)
                return
            except Exception:
                pass
        print(content)


def format_time(seconds: float) -> str:
    """Format seconds into HH:MM:SS or MM:SS."""
    secs = int(round(seconds))
    hrs = secs // 3600
    mins = (secs % 3600) // 60
    rem_secs = secs % 60
    if hrs > 0:
        return f"{hrs:02d}:{mins:02d}:{rem_secs:02d}"
    return f"{mins:02d}:{rem_secs:02d}"


class TranscriptViewer:
    DEFAULT_PALETTE = [
        "bold cyan",
        "bold green",
        "bold yellow",
        "bold magenta",
        "bold blue",
        "bold red",
    ]

    def __init__(self, base_dir: str = None):
        self.base_dir = base_dir or os.path.dirname(os.path.abspath(__file__))
        self.console = Console() if RICH_AVAILABLE else None
        self.files = self._find_files()
        self.current_data = None
        self.current_file = None
        self.speaker_colors = {}

    def _find_files(self):
        pattern = os.path.join(self.base_dir, "*.json")
        return sorted([f for f in glob.glob(pattern) if not f.endswith("_old.json")])

    def print_msg(self, msg: str, style: str = ""):
        if self.console and style:
            self.console.print(msg, style=style)
        elif self.console:
            self.console.print(msg)
        else:
            print(msg)

    def load_file(self, filepath: str):
        with open(filepath, "r", encoding="utf-8") as f:
            self.current_data = json.load(f)
        self.current_file = filepath
        self._init_speaker_colors()

    def get_speakers(self) -> list:
        """Return unique speakers in current data preserving order of appearance."""
        if not self.current_data or "segments" not in self.current_data:
            return []
        speakers = []
        for s in self.current_data["segments"]:
            spk = s.get("speaker")
            if spk and spk not in speakers:
                speakers.append(spk)
        return speakers

    def _init_speaker_colors(self):
        self.speaker_colors = {}
        for idx, spk in enumerate(self.get_speakers()):
            self.speaker_colors[spk] = self.DEFAULT_PALETTE[idx % len(self.DEFAULT_PALETTE)]

    def get_speaker_color(self, speaker: str) -> str:
        if speaker not in self.speaker_colors:
            idx = len(self.speaker_colors)
            self.speaker_colors[speaker] = self.DEFAULT_PALETTE[idx % len(self.DEFAULT_PALETTE)]
        return self.speaker_colors.get(speaker, "bold white")

    def get_turns(self, max_gap: float = 2.0):
        """Group consecutive segments of the same speaker into dialogue turns."""
        if not self.current_data or "segments" not in self.current_data:
            return []

        turns = []
        current_turn = None

        for seg in self.current_data["segments"]:
            speaker = seg.get("speaker", "UNKNOWN")
            start = seg.get("start", 0.0)
            end = seg.get("end", 0.0)
            text = seg.get("text", "").strip()

            if not text:
                continue

            if (current_turn is not None and 
                current_turn["speaker"] == speaker and 
                (start - current_turn["end"]) <= max_gap):
                current_turn["end"] = end
                current_turn["text"] += " " + text
                current_turn["segments"].append(seg)
            else:
                if current_turn is not None:
                    turns.append(current_turn)
                current_turn = {
                    "speaker": speaker,
                    "start": start,
                    "end": end,
                    "text": text,
                    "segments": [seg]
                }

        if current_turn is not None:
            turns.append(current_turn)

        return turns

    def _render_dialogue(self, title: str, dur: float, turns: list):
        if self.console:
            self.console.print(Panel(f"[bold white]{title}[/bold white]\nDuration: {format_time(dur)} | Total Turns: {len(turns)}", style="blue"))
            self.console.print()
            for turn in turns:
                spk = turn["speaker"]
                color = self.get_speaker_color(spk)
                time_str = f"[{format_time(turn['start'])} - {format_time(turn['end'])}]"
                self.console.print(f"[dim]{time_str}[/dim] [{color}]{spk}[/{color}]:")
                self.console.print(f"  {turn['text']}\n")
        else:
            print(f"=== {title} ({format_time(dur)}) ===")
            for turn in turns:
                time_str = f"[{format_time(turn['start'])} - {format_time(turn['end'])}]"
                print(f"{time_str} {turn['speaker']}:")
                print(f"  {turn['text']}\n")

    def show_dialogue(self, paged: bool = True):
        """Display readable grouped dialogue using terminal pager or direct output."""
        turns = self.get_turns()
        if not turns:
            self.print_msg("[red]No segments found in file.[/red]")
            return

        title = os.path.basename(self.current_file)
        dur = turns[-1]["end"] if turns else 0

        if self.console:
            if paged and sys.stdout.isatty():
                with self.console.pager(pager=ColorPager(), styles=True):
                    self._render_dialogue(title, dur, turns)
            else:
                self._render_dialogue(title, dur, turns)
                input("\nPress Enter to return to menu...")
        else:
            self._render_dialogue(title, dur, turns)
            input("\nPress Enter to return to menu...")

    def choose_and_show_segments_table(self):
        """Prompt user to select speaker by number or show all, then display segments."""
        speakers = self.get_speakers()
        if not speakers:
            self.show_segments_table(None)
            return

        self.print_msg("\n[bold cyan]Filter segments by speaker:[/bold cyan]")
        self.print_msg("  [0] All speakers")
        for idx, spk in enumerate(speakers, 1):
            color = self.get_speaker_color(spk)
            count = sum(1 for s in self.current_data.get("segments", []) if s.get("speaker") == spk)
            self.print_msg(f"  [{idx}] [{color}]{spk}[/{color}] ({count} segments)")

        choice = input(f"\nSelect speaker # (1-{len(speakers)}, or 0 / Enter for all): ").strip()
        selected_spk = None
        if choice and choice != "0":
            try:
                num = int(choice)
                if 1 <= num <= len(speakers):
                    selected_spk = speakers[num - 1]
                else:
                    self.print_msg("[yellow]Invalid number. Showing all speakers.[/yellow]")
            except ValueError:
                # Support direct speaker name as fallback
                if choice in speakers:
                    selected_spk = choice
                else:
                    self.print_msg(f"[yellow]Speaker '{choice}' not found. Showing all speakers.[/yellow]")

        self.show_segments_table(selected_spk)

    def show_segments_table(self, speaker_filter: str = None):
        """Display individual segments in a table."""
        segs = self.current_data.get("segments", [])
        if speaker_filter:
            segs = [s for s in segs if s.get("speaker") == speaker_filter]

        if not segs:
            self.print_msg(f"[yellow]No segments found matching filter '{speaker_filter}'.[/yellow]")
            input("\nPress Enter to return to menu...")
            return

        if self.console:
            filter_label = speaker_filter or "All Speakers"
            table = Table(title=f"Segments ({filter_label}) - {os.path.basename(self.current_file)}", box=box.ROUNDED)
            table.add_column("#", style="dim", width=5)
            table.add_column("Start", style="cyan", width=8)
            table.add_column("End", style="cyan", width=8)
            table.add_column("Speaker", style="bold", width=14)
            table.add_column("Text", style="white")

            for idx, s in enumerate(segs):
                spk = s.get("speaker", "UNKNOWN")
                color = self.get_speaker_color(spk)
                table.add_row(
                    str(idx + 1),
                    format_time(s.get("start", 0)),
                    format_time(s.get("end", 0)),
                    f"[{color}]{spk}[/{color}]",
                    s.get("text", "").strip()
                )

            if sys.stdout.isatty():
                with self.console.pager(pager=ColorPager(), styles=True):
                    self.console.print(table)
            else:
                self.console.print(table)
                input("\nPress Enter to return to menu...")
        else:
            for idx, s in enumerate(segs):
                print(f"{idx+1:4d} | {format_time(s.get('start',0))} - {format_time(s.get('end',0))} | {s.get('speaker')}: {s.get('text', '').strip()}")
            input("\nPress Enter to return to menu...")

    def search_transcript(self):
        """Search transcript by keyword or regex."""
        segs = self.current_data.get("segments", [])
        query = input("\nEnter search query (word or phrase): ").strip()
        if not query:
            return

        regex = re.compile(re.escape(query), re.IGNORECASE)
        matches = []

        for idx, s in enumerate(segs):
            text = s.get("text", "")
            if regex.search(text):
                matches.append((idx, s))

        if not matches:
            self.print_msg(f"\n[yellow]No matches found for '{query}'.[/yellow]")
            input("Press Enter to continue...")
            return

        self.print_msg(f"\n[green]Found {len(matches)} matches for '{query}':[/green]\n")
        for num, (idx, s) in enumerate(matches, 1):
            time_str = f"[{format_time(s.get('start', 0))} - {format_time(s.get('end', 0))}]"
            spk = s.get("speaker", "UNKNOWN")
            color = self.get_speaker_color(spk)
            highlighted = regex.sub(lambda m: f"[bold red on yellow]{m.group(0)}[/bold red on yellow]", s.get("text", "").strip())
            if self.console:
                self.console.print(f" {num:2d}. [dim]Seg #{idx+1}[/dim] [dim]{time_str}[/dim] [{color}]{spk}[/{color}]:")
                self.console.print(f"     {highlighted}\n")
            else:
                print(f" {num:2d}. Seg #{idx+1} {time_str} {spk}: {s.get('text','').strip()}\n")

        input("Press Enter to continue...")

    def show_statistics(self):
        """Show speaker breakdown and timing statistics."""
        segs = self.current_data.get("segments", [])
        total_dur = segs[-1]["end"] if segs else 0
        total_words = sum(len(s.get("words", [])) for s in segs)

        stats = {}
        for s in segs:
            spk = s.get("speaker", "UNKNOWN")
            dur = s.get("end", 0) - s.get("start", 0)
            words = len(s.get("words", []))
            if spk not in stats:
                stats[spk] = {"duration": 0.0, "words": 0, "segments": 0}
            stats[spk]["duration"] += dur
            stats[spk]["words"] += words
            stats[spk]["segments"] += 1

        if self.console:
            table = Table(title=f"Statistics - {os.path.basename(self.current_file)}", box=box.ROUNDED)
            table.add_column("Speaker", style="bold")
            table.add_column("Segments", justify="right")
            table.add_column("Words", justify="right")
            table.add_column("Words %", justify="right")
            table.add_column("Speaking Time", justify="right")
            table.add_column("Time %", justify="right")

            for spk, st in sorted(stats.items()):
                w_pct = (st["words"] / total_words * 100) if total_words else 0
                t_pct = (st["duration"] / total_dur * 100) if total_dur else 0
                color = self.get_speaker_color(spk)
                table.add_row(
                    f"[{color}]{spk}[/{color}]",
                    str(st["segments"]),
                    str(st["words"]),
                    f"{w_pct:.1f}%",
                    format_time(st["duration"]),
                    f"{t_pct:.1f}%"
                )

            summary = Panel(
                f"[bold]Total Duration:[/bold] {format_time(total_dur)}  |  "
                f"[bold]Total Words:[/bold] {total_words}  |  "
                f"[bold]Total Segments:[/bold] {len(segs)}",
                style="green"
            )
            self.console.print()
            self.console.print(table)
            self.console.print(summary)
        else:
            print(f"\n--- Statistics: {os.path.basename(self.current_file)} ---")
            for spk, st in stats.items():
                print(f"{spk}: {st['segments']} segs, {st['words']} words, {format_time(st['duration'])}")

        input("\nPress Enter to continue...")

    def _apply_speaker_rename(self, old_name: str, new_name: str):
        """Rename speaker across all segments, words, and word_segments."""
        if not self.current_data:
            return

        for seg in self.current_data.get("segments", []):
            if seg.get("speaker") == old_name:
                seg["speaker"] = new_name
            for word in seg.get("words", []):
                if word.get("speaker") == old_name:
                    word["speaker"] = new_name

        for ws in self.current_data.get("word_segments", []):
            if ws.get("speaker") == old_name:
                ws["speaker"] = new_name

        if old_name in self.speaker_colors:
            self.speaker_colors[new_name] = self.speaker_colors.pop(old_name)

    def save_current_data(self):
        """Save current transcript JSON back to disk atomically."""
        if not self.current_file or not self.current_data:
            return
        temp_file = self.current_file + ".tmp"
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(self.current_data, f, ensure_ascii=False, indent=2)
        os.replace(temp_file, self.current_file)

    def rename_speakers(self):
        """Interactively rename speakers in the loaded transcript."""
        speakers = self.get_speakers()
        if not speakers:
            self.print_msg("[yellow]No speakers found in this transcript.[/yellow]")
            input("Press Enter to continue...")
            return

        modified = False
        while True:
            speakers = self.get_speakers()
            if self.console:
                self.console.print("\n[bold cyan]─── Rename Speakers ───[/bold cyan]")
            else:
                print("\n--- Rename Speakers ---")

            for idx, spk in enumerate(speakers, 1):
                color = self.get_speaker_color(spk)
                count = sum(1 for s in self.current_data.get("segments", []) if s.get("speaker") == spk)
                self.print_msg(f"  [{idx}] [{color}]{spk}[/{color}] ({count} segments)")

            choice = input(f"\nSelect speaker # to rename (1-{len(speakers)}, or 0 / Enter to finish): ").strip()
            if not choice or choice == "0":
                break

            try:
                spk_idx = int(choice) - 1
                if not (0 <= spk_idx < len(speakers)):
                    self.print_msg("[red]Invalid speaker number.[/red]")
                    continue
            except ValueError:
                self.print_msg("[red]Please enter a valid number.[/red]")
                continue

            old_name = speakers[spk_idx]
            new_name = input(f"Enter new name for '{old_name}' (or Enter to cancel): ").strip()
            if not new_name or new_name == old_name:
                self.print_msg("[dim]No change.[/dim]")
                continue

            self._apply_speaker_rename(old_name, new_name)
            modified = True
            self.print_msg(f"[green]✓ Renamed '{old_name}' → '{new_name}'[/green]")

        if modified:
            save_prompt = input("\nSave changes to JSON and update Markdown (.md)? [Y/n]: ").strip().lower()
            if save_prompt in ("", "y", "yes"):
                self.save_current_data()
                self.export_markdown(pause=False)
                self.print_msg(f"[green]✓ Successfully updated {os.path.basename(self.current_file)} and .md export![/green]")
            else:
                self.print_msg("[yellow]Changes kept in memory for this session only (not saved to disk).[/yellow]")
            input("\nPress Enter to return to menu...")

    def export_markdown(self, pause: bool = True):
        """Export current transcript as clean formatted Markdown."""
        turns = self.get_turns()
        base_name = os.path.splitext(self.current_file)[0]
        out_path = base_name + ".md"

        dur = turns[-1]["end"] if turns else 0
        lines = [
            f"# Transcript: {os.path.basename(base_name)}",
            f"- **Duration:** {format_time(dur)}",
            f"- **Turns:** {len(turns)}",
            "",
            "---",
            ""
        ]

        for turn in turns:
            time_str = f"{format_time(turn['start'])} - {format_time(turn['end'])}"
            lines.append(f"### `{time_str}` **{turn['speaker']}**")
            lines.append(f"{turn['text']}")
            lines.append("")

        with open(out_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        self.print_msg(f"\n[green]Saved Markdown transcript to: {out_path}[/green]")
        if pause:
            input("Press Enter to continue...")

    def export_all_markdown(self):
        """Export all JSON files to markdown."""
        for f in self.files:
            self.load_file(f)
            turns = self.get_turns()
            base_name = os.path.splitext(f)[0]
            out_path = base_name + ".md"
            dur = turns[-1]["end"] if turns else 0
            lines = [
                f"# Transcript: {os.path.basename(base_name)}",
                f"- **Duration:** {format_time(dur)}",
                f"- **Turns:** {len(turns)}",
                "",
                "---",
                ""
            ]
            for turn in turns:
                time_str = f"{format_time(turn['start'])} - {format_time(turn['end'])}"
                lines.append(f"### `{time_str}` **{turn['speaker']}**")
                lines.append(f"{turn['text']}")
                lines.append("")
            with open(out_path, "w", encoding="utf-8") as out_fp:
                out_fp.write("\n".join(lines))
            self.print_msg(f"Exported: {os.path.basename(out_path)}")

    def run_file_menu(self):
        while True:
            if self.console:
                self.console.clear()
            fname = os.path.basename(self.current_file)
            dur = self.current_data["segments"][-1]["end"] if self.current_data.get("segments") else 0
            
            menu_text = (
                f"[bold white]{fname}[/bold white] ([dim]{format_time(dur)}[/dim])\n\n"
                "[bold cyan]1.[/bold cyan] Read Dialogue (Paged Reader - use arrow keys, 'q' to exit)\n"
                "[bold cyan]2.[/bold cyan] Print Dialogue (Continuous text directly to terminal)\n"
                "[bold cyan]3.[/bold cyan] View Segments Table\n"
                "[bold cyan]4.[/bold cyan] Search in Transcript\n"
                "[bold cyan]5.[/bold cyan] Speaker & Time Statistics\n"
                "[bold cyan]6.[/bold cyan] Rename Speakers\n"
                "[bold cyan]7.[/bold cyan] Export to Markdown (.md)\n"
                "[bold cyan]8.[/bold cyan] Back to File Selection\n"
                "[bold cyan]0.[/bold cyan] Exit\n"
            )
            if self.console:
                self.console.print(Panel(menu_text, title="Transcript Menu", style="blue"))
            else:
                print(f"\n=== {fname} ===")
                print("1. Read Dialogue (Paged)")
                print("2. Print Dialogue (Continuous)")
                print("3. View Segments Table")
                print("4. Search in Transcript")
                print("5. Statistics")
                print("6. Rename Speakers")
                print("7. Export to Markdown")
                print("8. Back")
                print("0. Exit")

            choice = input("Select an option (1-8, 0): ").strip()
            if choice == "1":
                self.show_dialogue(paged=True)
            elif choice == "2":
                self.show_dialogue(paged=False)
            elif choice == "3":
                self.choose_and_show_segments_table()
            elif choice == "4":
                self.search_transcript()
            elif choice == "5":
                self.show_statistics()
            elif choice == "6":
                self.rename_speakers()
            elif choice == "7":
                self.export_markdown(pause=True)
            elif choice == "8":
                break
            elif choice == "0":
                sys.exit(0)

    def run(self):
        if not self.files:
            self.print_msg(f"[red]No JSON transcripts found in {self.base_dir}[/red]")
            return

        while True:
            if self.console:
                self.console.clear()
                table = Table(title="Available Normalized Transcripts", box=box.ROUNDED)
                table.add_column("#", style="cyan", width=4)
                table.add_column("Filename", style="bold white")
                table.add_column("Duration", style="yellow")
                table.add_column("Segments", justify="right")
                table.add_column("Words", justify="right")

                for idx, path in enumerate(self.files, 1):
                    with open(path, "r", encoding="utf-8") as f:
                        d = json.load(f)
                    dur = d["segments"][-1]["end"] if d.get("segments") else 0
                    words = sum(len(s.get("words", [])) for s in d.get("segments", []))
                    table.add_row(
                        str(idx),
                        os.path.basename(path),
                        format_time(dur),
                        str(len(d.get("segments", []))),
                        str(words)
                    )
                self.console.print(table)
                self.console.print("\n[bold cyan]E.[/bold cyan] Export all transcripts to Markdown (.md)")
                self.console.print("[bold cyan]0.[/bold cyan] Exit\n")
            else:
                print("\nAvailable Normalized Transcripts:")
                for idx, path in enumerate(self.files, 1):
                    print(f"[{idx}] {os.path.basename(path)}")
                print("[E] Export all to Markdown")
                print("[0] Exit")

            choice = input("Choose file # (or E/0): ").strip().upper()
            if choice == "0":
                break
            elif choice == "E":
                self.export_all_markdown()
                input("\nAll files exported! Press Enter to continue...")
                continue
            
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(self.files):
                    self.load_file(self.files[idx])
                    self.run_file_menu()
                else:
                    input("Invalid selection. Press Enter...")
            except ValueError:
                input("Invalid input. Press Enter...")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--export":
            viewer = TranscriptViewer()
            viewer.export_all_markdown()
            sys.exit(0)
        elif os.path.isfile(sys.argv[1]):
            viewer = TranscriptViewer()
            viewer.load_file(sys.argv[1])
            viewer.run_file_menu()
            sys.exit(0)

    viewer = TranscriptViewer()
    viewer.run()
