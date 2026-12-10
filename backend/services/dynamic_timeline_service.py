import subprocess
import shutil
from pathlib import Path
BATCH_SIZE = 12
def get_audio_duration(audio_path):
    command = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_path)
    ]
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )
    return float(result.stdout.strip())
def build_atempo_chain(speed):
    filters = []
    while speed > 2.0:
        filters.append("atempo=2.0")
        speed /= 2.0
    while speed < 0.5:
        filters.append("atempo=0.5")
        speed /= 0.5
    if abs(speed - 1.0) > 0.001:
        filters.append(f"atempo={speed:.6f}")
    return ",".join(filters)
def run_ffmpeg(command):
    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(
            "FFmpeg failed:\n" + result.stderr[-5000:]
        )
def assemble_timeline(
    segments,
    video_duration,
    output_path,
    sample_rate=22050
):
    if video_duration <= 0:
        raise ValueError("Video duration must be greater than zero")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    valid_segments = []
    for segment in segments:
        audio_path = Path(segment["audio_path"])
        if not audio_path.is_file():
            raise FileNotFoundError(f"Audio not found: {audio_path}")
        start = max(0.0, float(segment["start"]))
        end = min(video_duration, float(segment["end"]))
        if end > start:
            valid_segments.append({
                "audio_path": audio_path,
                "start": start,
                "end": end
            })
    if not valid_segments:
        command = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"anullsrc=r={sample_rate}:cl=mono",
            "-t", str(video_duration),
            "-c:a", "pcm_s16le",
            str(output_path)
        ]
        run_ffmpeg(command)
        return output_path
    temp_dir = output_path.parent / f"{output_path.stem}_batches"
    temp_dir.mkdir(parents=True, exist_ok=True)
    batch_files = []
    try:
        total = len(valid_segments)
        for batch_number, offset in enumerate(
            range(0, total, BATCH_SIZE),
            start=1
        ):
            batch = valid_segments[offset:offset + BATCH_SIZE]
            command = ["ffmpeg", "-y", "-filter_complex_threads", "1"]
            for segment in batch:
                command.extend([
                    "-i",
                    str(segment["audio_path"])
                ])
            filters = []
            labels = []
            for index, segment in enumerate(batch):
                available_time = segment["end"] - segment["start"]
                duration = get_audio_duration(segment["audio_path"])
                speed = max(1.0, duration / available_time)
                tempo = build_atempo_chain(speed)
                processing = (
                    f"[{index}:a]"
                    f"aresample={sample_rate},"
                    "aformat=sample_fmts=fltp:channel_layouts=mono,"
                    "asetpts=PTS-STARTPTS"
                )
                if tempo:
                    processing += f",{tempo}"
                delay = round(segment["start"] * 1000)
                processing += (
                    f",atrim=duration={available_time:.6f},"
                    f"adelay={delay}:all=1"
                    f"[a{index}]"
                )
                filters.append(processing)
                labels.append(f"[a{index}]")
            filters.append(
                "".join(labels)
                + f"amix=inputs={len(batch)}:"
                  "duration=longest:normalize=0,"
                  f"apad[out]"
            )
            batch_output = (
                temp_dir / f"batch_{batch_number:04d}.wav"
            )
            command.extend([
                "-filter_complex",
                ";".join(filters),
                "-map", "[out]",
                "-t", f"{video_duration:.6f}",
                "-ar", str(sample_rate),
                "-ac", "1",
                "-c:a", "pcm_s16le",
                str(batch_output)
            ])
            run_ffmpeg(command)
            batch_files.append(batch_output)
            print(
                f"Timeline batch completed: "
                f"{batch_number}/{(total + BATCH_SIZE - 1) // BATCH_SIZE}"
            )
        if len(batch_files) == 1:
            shutil.copy2(batch_files[0], output_path)
        else:
            command = ["ffmpeg", "-y", "-filter_complex_threads", "1"]
            for batch_file in batch_files:
                command.extend(["-i", str(batch_file)])
            labels = "".join(
                f"[{index}:a]"
                for index in range(len(batch_files))
            )
            filter_graph = (
                labels
                + f"amix=inputs={len(batch_files)}:"
                  "duration=longest:normalize=0,"
                  f"apad[out]"
            )
            command.extend([
                "-filter_complex", filter_graph,
                "-map", "[out]",
                "-t", f"{video_duration:.6f}",
                "-ar", str(sample_rate),
                "-ac", "1",
                "-c:a", "pcm_s16le",
                str(output_path)
            ])
            run_ffmpeg(command)
        print("TIMELINE ASSEMBLY COMPLETED")
        return output_path
    finally:
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
