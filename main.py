import argparse
import json
import logging
import sys
from pathlib import Path

from src.package.analyzers.analyzer import (
    Playlist,
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
)
from src.package.decorators import tools
from src.package.logger import setup_logging

APP_VERSION = "1.0.0"


def load_data(file_path: Path, log: logging.Logger) -> list:
    if file_path.is_file() and file_path.stat().st_size == 0:
        log.warning(f"Файл {file_path} пустой. Работаем с пустым списком.")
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


def build_filters(args, log: logging.Logger, use_decorators: bool = False) -> list:
    filters = []
    genre_fn = tools.create_genre_filter if use_decorators else create_genre_filter
    duration_fn = tools.create_duration_filter if use_decorators else create_duration_filter
    bpm_fn = tools.create_bpm_filter if use_decorators else create_bpm_filter

    if args.genre is not None:
        filters.append(genre_fn(args.genre))
        log.debug(f"Добавлен фильтр по жанру: {args.genre}")
    if args.max_seconds is not None:
        filters.append(duration_fn(args.max_seconds))
        log.debug(f"Добавлен фильтр по длительности: <= {args.max_seconds} сек.")
    if args.min_bpm is not None or args.max_bpm is not None:
        min_b = args.min_bpm if args.min_bpm is not None else 0
        max_b = args.max_bpm if args.max_bpm is not None else 1000
        filters.append(bpm_fn(min_b, max_b))
        log.debug(f"Добавлен фильтр по BPM: {min_b}..{max_b}")

    return filters


def mode_process(data: list, args, log: logging.Logger) -> list:
    filters = build_filters(args, log, use_decorators=args.verbose)
    if not filters:
        log.debug("Фильтры не заданы — возвращаю исходные данные")
        return data

    playlist = Playlist(data)
    pipeline = create_pipeline(filters)
    playlist(pipeline)

    result = playlist._tracks
    log.info(f"Применено фильтров: {len(filters)}. Осталось записей: {len(result)}")

    if args.verbose:
        log.info(f"История фильтров: {playlist.history()}")
        for f in filters:
            if hasattr(f, "count_calls"):
                log.debug(f"Фильтр {f.__name__} вызван {f.count_calls} раз(а)")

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


def mode_analyze(data: list, args, log: logging.Logger) -> dict:
    args_verbose_backup = args.verbose
    args.verbose = True
    filtered = mode_process(data, args, log)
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
    log = setup_logging(log_path, verbose=args.verbose)

    input_path = Path(args.input)
    output_path = Path(args.output)

    log.debug(f"Запуск программы (версия {APP_VERSION})")
    log.debug(f"Аргументы запуска: {vars(args)}")

    try:
        data = load_data(input_path, log)
        log.info(f"Загружено записей: {len(data)} из {input_path}")
    except (FileNotFoundError, IsADirectoryError, PermissionError) as e:
        log.error(f"Ошибка чтения файла '{input_path}': {e}")
        return 1
    except (json.JSONDecodeError, ValueError) as e:
        log.error(f"Ошибка формата данных в '{input_path}': {e}")
        return 3

    if args.mode == "process":
        result = mode_process(data, args, log)
    elif args.mode == "analyze":
        result = mode_analyze(data, args, log)
        print(json.dumps(result["stats"], ensure_ascii=False, indent=2))
    else:
        result = mode_stats(data)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    if args.mode in ("process", "analyze"):
        try:
            save_data(output_path, result)
            log.info(f"Результат успешно сохранен в {output_path}")
        except (PermissionError, OSError) as e:
            log.error(f"Ошибка сохранения в '{output_path}': {e}")
            return 2

    log.debug("Программа успешно завершена (код 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
