import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from src.package.analyzers.analyzer import (
    Playlist,
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
)
from src.package.decorators import tools

APP_VERSION = "1.0.0"


def write_log(log_path: Path, level: str, message: str) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{now}] [{level}] {message}\n"
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(line)


def load_data(file_path: Path, log_path: Path) -> list:
    if file_path.is_file() and file_path.stat().st_size == 0:
        write_log(log_path, "WARNING", f"Файл {file_path} пустой. Работаем с пустым списком.")
        return []

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError("Ожидался список записей")
    return data


def save_data(file_path: Path, data: list | dict) -> None:
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def build_filters(args, log_path: Path, use_decorators: bool = False) -> list:
    filters = []
    genre_fn = tools.create_genre_filter if use_decorators else create_genre_filter
    duration_fn = tools.create_duration_filter if use_decorators else create_duration_filter
    bpm_fn = tools.create_bpm_filter if use_decorators else create_bpm_filter

    if args.genre is not None:
        filters.append(genre_fn(args.genre))
        write_log(log_path, "INFO", f"Добавлен фильтр по жанру: {args.genre}")
    if args.max_seconds is not None:
        filters.append(duration_fn(args.max_seconds))
        write_log(log_path, "INFO", f"Добавлен фильтр по длительности: <= {args.max_seconds} сек.")
    if args.min_bpm is not None or args.max_bpm is not None:
        min_b = args.min_bpm if args.min_bpm is not None else 0
        max_b = args.max_bpm if args.max_bpm is not None else 1000
        filters.append(bpm_fn(min_b, max_b))
        write_log(log_path, "INFO", f"Добавлен фильтр по BPM: {min_b}..{max_b}")

    return filters


def mode_process(data: list, args, log_path: Path) -> list:
    filters = build_filters(args, log_path, use_decorators=args.verbose)
    if not filters:
        msg = "Фильтры не заданы — возвращаю исходные данные"
        print(msg)
        write_log(log_path, "INFO", msg)
        return data

    playlist = Playlist(data)
    pipeline = create_pipeline(filters)
    playlist(pipeline)

    result = playlist._tracks
    write_log(log_path, "INFO", f"Применено фильтров: {len(filters)}. Осталось записей: {len(result)}")

    if args.verbose:
        print(f"История фильтров: {playlist.history()}")
        for f in filters:
            if hasattr(f, "count_calls"):
                print(f"Фильтр {f.__name__} вызван {f.count_calls} раз(а)")

    return result


def mode_stats(data: list) -> dict:
    if not data:
        return {"total_tracks": 0}

    total_duration = sum(t.get("duration", 0) for t in data)
    avg_bpm = sum(t.get("bpm", 0) for t in data) / len(data)
    genres = sorted({t.get("genre", "Unknown") for t in data})

    return {
        "total_tracks": len(data),
        "total_duration_sec": total_duration,
        "average_bpm": round(avg_bpm, 2),
        "genres": genres,
    }


def mode_analyze(data: list, args, log_path: Path) -> dict:
    args_verbose_backup = args.verbose
    args.verbose = True
    filtered = mode_process(data, args, log_path)
    args.verbose = args_verbose_backup

    return {
        "initial_count": len(data),
        "filtered_count": len(filtered),
        "stats": mode_stats(filtered),
        "tracks": filtered,
    }


def parse_args():
    parser = argparse.ArgumentParser(
        description="CLI-интерфейс для обработки и анализа музыкальных треков"
    )
    parser.add_argument(
        "-i", "--input",
        type=str,
        required=True,
        help="путь к входному файлу"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default="data/output.json",
        help="путь к выходному файлу (по умолчанию: %(default)s)"
    )
    parser.add_argument(
        "-m", "--mode",
        type=str,
        choices=["process", "analyze", "stats"],
        default="process",
        help="режим работы (по умолчанию: %(default)s)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="подробный вывод"
    )
    parser.add_argument(
        "--genre",
        type=str,
        default=None,
        help="фильтр по жанру"
    )
    parser.add_argument(
        "--max-seconds",
        type=int,
        default=None,
        help="максимальная длительность в секундах"
    )
    parser.add_argument(
        "--min-bpm",
        type=int,
        default=None,
        help="минимальный BPM трека"
    )
    parser.add_argument(
        "--max-bpm",
        type=int,
        default=None,
        help="максимальный BPM трека"
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    log_path = Path("data") / "app.log"
    input_path = Path(args.input)
    output_path = Path(args.output)

    write_log(log_path, "INFO", f"Запуск программы (версия {APP_VERSION})")
    write_log(log_path, "INFO", f"Аргументы запуска: {vars(args)}")

    try:
        data = load_data(input_path, log_path)
        write_log(log_path, "INFO", f"Загружено записей: {len(data)} из {input_path}")
        if args.verbose:
            print(f"Загружено записей: {len(data)} из {input_path}")
    except (FileNotFoundError, IsADirectoryError, PermissionError) as e:
        msg = f"Ошибка чтения файла '{input_path}': {e}"
        print(msg, file=sys.stderr)
        write_log(log_path, "ERROR", msg)
        return 1
    except (json.JSONDecodeError, ValueError) as e:
        msg = f"Ошибка формата данных в '{input_path}': {e}"
        print(msg, file=sys.stderr)
        write_log(log_path, "ERROR", msg)
        return 3

    if args.mode == "process":
        result = mode_process(data, args, log_path)
    elif args.mode == "analyze":
        result = mode_analyze(data, args, log_path)
        print(json.dumps(result["stats"], ensure_ascii=False, indent=2))
    else:
        result = mode_stats(data)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    if args.mode in ("process", "analyze"):
        try:
            save_data(output_path, result)
            write_log(log_path, "INFO", f"Результат успешно сохранен в {output_path}")
            if args.verbose:
                print(f"Результат сохранен в {output_path}")
        except (PermissionError, OSError) as e:
            msg = f"Ошибка сохранения в '{output_path}': {e}"
            print(msg, file=sys.stderr)
            write_log(log_path, "ERROR", msg)
            return 2

    write_log(log_path, "INFO", "Программа успешно завершена (код 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
