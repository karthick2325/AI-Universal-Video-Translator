from pathlib import Path
def format_timestamp(seconds):
    milliseconds = round(float(seconds) * 1000)
    hours = milliseconds // 3600000
    milliseconds %= 3600000
    minutes = milliseconds // 60000
    milliseconds %= 60000
    secs = milliseconds // 1000
    milliseconds %= 1000
    return (
        f"{hours:02d}:{minutes:02d}:{secs:02d},"
        f"{milliseconds:03d}"
    )
def generate_srt(translated_segments, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    subtitle_entries = []
    for index, segment in enumerate(translated_segments, start=1):
        text = segment.get("translated_text", "").strip()
        if not text:
            continue
        start = float(segment["start"])
        end = float(segment["end"])
        if start < 0 or end <= start:
            continue
        subtitle_entries.append(
            f"{len(subtitle_entries) + 1}\n"
            f"{format_timestamp(start)} --> "
            f"{format_timestamp(end)}\n"
            f"{text}\n"
        )
    output_path.write_text(
        "\n".join(subtitle_entries),
        encoding="utf-8-sig"
    )
    return output_path
