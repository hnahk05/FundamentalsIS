from pathlib import Path

import pandas as pd

from ..config import load_config, resolve_path


def _find_largest_monotonic_range(df: pd.DataFrame, kp_col: str) -> tuple[int, int]:
    # Return a half-open interval suitable for iloc, retaining the turning
    # point as a possible start for the next monotonic run.
    values = df[kp_col].to_numpy()
    if not len(values):
        return 0, 0
    start = 0
    best = (0, 1)
    previous = 0
    for i in range(1, len(values)):
        direction = int(values[i] > values[i - 1]) - int(values[i] < values[i - 1])
        if direction == 0:
            start = i
        elif direction != previous:
            start = i - 1
        if i + 1 - start > best[1] - best[0]:
            best = start, i + 1
        previous = direction
    return best


def clean_cable(file_path: Path, kp_col: str, prefix_to_strip: str) -> pd.DataFrame:
    df = pd.read_csv(file_path)
    start, end = _find_largest_monotonic_range(df, kp_col)
    df_filtered = df.iloc[start:end]
    df_filtered.columns = df_filtered.columns.str.replace(prefix_to_strip, "")
    return df_filtered


def clean_all_cables(config_path: str | Path | None = None) -> None:
    cfg = load_config(config_path)
    base = Path(config_path).resolve().parent if config_path else Path.cwd()
    data_dir = resolve_path(base, cfg["paths"]["data"])
    cleaned_dir = resolve_path(base, cfg["paths"]["data_cleaned"])
    cleaned_dir.mkdir(parents=True, exist_ok=True)

    kp_col = cfg["cleaner"]["kp_column_raw"]
    prefix = cfg["cleaner"]["prefix_to_strip"]

    files = [f for f in data_dir.iterdir() if "EXPORT" in f.name]
    for file_path in sorted(files):
        df = clean_cable(file_path, kp_col, prefix)
        df.to_csv(cleaned_dir / file_path.name, index=False)
        print(f"Cleaned: {file_path.name} -> {df.shape}")
