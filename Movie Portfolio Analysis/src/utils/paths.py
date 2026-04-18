from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectPaths:
    project_root: Path
    data_raw: Path
    data_interim: Path
    data_processed: Path
    data_external: Path
    output_root: Path
    output_charts: Path
    output_tables: Path
    output_reports: Path
    output_slides: Path

    @classmethod
    def from_root(cls, project_root: Path, output_root: Path | None = None) -> "ProjectPaths":
        root = project_root.resolve()
        outputs = output_root.resolve() if output_root is not None else (root / "outputs")
        return cls(
            project_root=root,
            data_raw=root / "data" / "raw",
            data_interim=root / "data" / "interim",
            data_processed=root / "data" / "processed",
            data_external=root / "data" / "external",
            output_root=outputs,
            output_charts=outputs / "charts",
            output_tables=outputs / "tables",
            output_reports=outputs / "reports",
            output_slides=outputs / "slides",
        )


def ensure_project_dirs(paths: ProjectPaths) -> None:
    dirs = [
        paths.data_raw,
        paths.data_interim,
        paths.data_processed,
        paths.data_external,
        paths.output_root,
        paths.output_charts,
        paths.output_tables,
        paths.output_reports,
        paths.output_slides,
    ]
    for directory in dirs:
        directory.mkdir(parents=True, exist_ok=True)
