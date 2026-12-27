import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / ".deps"))
import imageio_ffmpeg


def main():
    parser = argparse.ArgumentParser(description="Giảm ù và chỉnh EQ cho video hoặc WAV.")
    parser.add_argument("source", type=Path)
    parser.add_argument("--web", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--noise", type=int, choices=range(101), default=0, metavar="0..100")
    parser.add_argument("output", type=Path, help="Tệp mới .mp4 hoặc .wav")
    parser.add_argument("--notch", type=int, nargs="+", default=[], help="Các tần số cần giảm (Hz)")
    for band in ("bass", "mid", "treble"):
        parser.add_argument("--" + band, type=float, default=0, help="Từ -12 đến 12 dB")
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error("Không tìm thấy tệp đầu vào.")
    if args.output.exists() or not args.output.parent.is_dir():
        parser.error("Chọn tên tệp mới trong thư mục có sẵn.")
    suffix = args.output.suffix.lower()
    if suffix not in (".wav", ".mp4"):
        parser.error("Đầu ra cần có đuôi .wav hoặc .mp4.")
    if any(not 20 <= freq <= 20000 for freq in args.notch):
        parser.error("Tần số notch phải từ 20 đến 20000 Hz.")
    if any(not -12 <= gain <= 12 for gain in (args.bass, args.mid, args.treble)):
        parser.error("Mức EQ phải từ -12 đến 12 dB.")

    filters = ["aresample=48000", "aformat=sample_fmts=fltp"]
    if args.noise:
        strength = args.noise / 100
        filters.extend([
            # Flush and compensate afftdn's 25 ms delay at 48 kHz.
            "apad=pad_len=1200",
            f"afftdn=nr={max(0.01, 16 * strength)}:nf=-55:tn=1:gs=8:ad=0.6",
            "atrim=start_sample=1200,asetpts=PTS-1200",
            f"treble=f=4500:g={-6 * strength}:t=s:w=1",
        ])
    for freq in dict.fromkeys(args.notch):
        filters.append(f"bandreject=f={freq}:t=q:w=30")
    filters.extend([
        f"bass=f=120:g={args.bass}:t=s:w=1",
        f"equalizer=f=1000:t=q:w=1:g={args.mid}",
        f"treble=f=6000:g={args.treble}:t=s:w=1",
        "alimiter=limit=0.95:level=false:latency=true",
    ])
    command = [imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-v", "error", "-xerror"]
    if args.web:
        command.extend(["-protocol_whitelist", "file", "-format_whitelist", "wav,mp3,mov,mp4,m4a,3gp,3g2,mj2"])
    command.extend(["-i", str(args.source.resolve()), "-map", "0:a:0", "-af", ",".join(filters)])
    if suffix == ".mp4":
        command.extend(["-map", "0:V:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k"])
    else:
        command.extend(["-c:a", "pcm_s16le"])

    # Publish only a complete file. Windows rename fails if another run got there first.
    with tempfile.TemporaryDirectory(dir=args.output.parent.resolve()) as folder:
        result = Path(folder) / ("result" + suffix)
        subprocess.run([*command, str(result)], check=True)
        result.rename(args.output)
    print(args.output)


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Không thể xuất tệp. {error}")
