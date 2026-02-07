import datetime
import hashlib
import os
import platform
import subprocess
from dataclasses import dataclass, field


SUSPICIOUS_PROCESS_NAMES = {
    "mimikatz",
    "nc",
    "netcat",
    "powershell",
    "rundll32",
    "regsvr32",
    "wscript",
    "cscript",
}

SUSPICIOUS_EXTENSIONS = {
    ".exe",
    ".bat",
    ".cmd",
    ".scr",
    ".js",
    ".vbs",
    ".ps1",
    ".sh",
    ".apk",
    ".jar",
}


@dataclass
class Finding:
    category: str
    summary: str
    details: list[str] = field(default_factory=list)


def sha256_file(path: str) -> str:
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def list_processes() -> list[tuple[str, str]]:
    system = platform.system().lower()
    if system == "windows":
        result = subprocess.run(
            ["tasklist", "/FO", "CSV", "/NH"],
            capture_output=True,
            text=True,
            check=False,
        )
        processes = []
        for line in result.stdout.splitlines():
            if not line.strip():
                continue
            parts = [part.strip('"') for part in line.split('","')]
            if parts:
                name = parts[0]
                pid = parts[1] if len(parts) > 1 else "unknown"
                processes.append((pid, name))
        return processes
    result = subprocess.run(
        ["ps", "-eo", "pid,comm"],
        capture_output=True,
        text=True,
        check=False,
    )
    processes = []
    for line in result.stdout.splitlines()[1:]:
        if not line.strip():
            continue
        pid, name = line.strip().split(maxsplit=1)
        processes.append((pid, os.path.basename(name)))
    return processes


def find_suspicious_processes(processes: list[tuple[str, str]]) -> Finding:
    matches = []
    for pid, name in processes:
        lower_name = name.lower()
        if lower_name in SUSPICIOUS_PROCESS_NAMES:
            matches.append(f"PID {pid}: {name}")
    summary = f"{len(matches)} processo(s) suspeito(s) por nome"
    return Finding(category="Processos", summary=summary, details=matches)


def scan_startup_locations() -> Finding:
    locations = []
    home = os.path.expanduser("~")
    system = platform.system().lower()
    if system == "windows":
        locations.append(os.path.join(home, "AppData", "Roaming", "Microsoft", "Windows", "Start Menu", "Programs", "Startup"))
    else:
        locations.extend(
            [
                os.path.join(home, ".config", "autostart"),
                "/etc/cron.d",
                "/etc/cron.daily",
                "/etc/cron.hourly",
                "/etc/cron.weekly",
                "/etc/cron.monthly",
            ]
        )

    found = []
    for location in locations:
        if os.path.isdir(location):
            entries = sorted(os.listdir(location))
            if entries:
                found.append(f"{location}: {', '.join(entries)}")
    summary = f"{len(found)} local(is) de inicialização com itens"
    return Finding(category="Inicialização", summary=summary, details=found)


def scan_downloads(max_files: int = 200) -> Finding:
    home = os.path.expanduser("~")
    candidates = []
    for folder in ("Downloads", "Desktop"):
        path = os.path.join(home, folder)
        if os.path.isdir(path):
            candidates.append(path)

    suspicious = []
    scanned = 0
    cutoff = datetime.datetime.now() - datetime.timedelta(days=7)
    for base in candidates:
        for root, _, files in os.walk(base):
            for filename in files:
                if scanned >= max_files:
                    break
                scanned += 1
                _, ext = os.path.splitext(filename.lower())
                if ext not in SUSPICIOUS_EXTENSIONS:
                    continue
                path = os.path.join(root, filename)
                try:
                    stat = os.stat(path)
                except OSError:
                    continue
                modified = datetime.datetime.fromtimestamp(stat.st_mtime)
                if modified < cutoff:
                    continue
                digest = ""
                if stat.st_size <= 10 * 1024 * 1024:
                    try:
                        digest = sha256_file(path)
                    except OSError:
                        digest = "erro ao calcular hash"
                suspicious.append(
                    f"{path} (modificado: {modified:%Y-%m-%d}, sha256: {digest or 'n/a'})"
                )
            if scanned >= max_files:
                break
    summary = f"{len(suspicious)} arquivo(s) suspeitos recentes em Downloads/Desktop"
    return Finding(category="Arquivos", summary=summary, details=suspicious)


def build_report() -> list[Finding]:
    processes = list_processes()
    findings = [
        find_suspicious_processes(processes),
        scan_startup_locations(),
        scan_downloads(),
    ]
    return findings


def render_report(findings: list[Finding]) -> str:
    lines = ["Relatório de Detecção de Ameaças", "=" * 35]
    for finding in findings:
        lines.append(f"\n[{finding.category}] {finding.summary}")
        if finding.details:
            for item in finding.details:
                lines.append(f" - {item}")
        else:
            lines.append(" - Nenhum item encontrado.")
    return "\n".join(lines)


def main() -> None:
    findings = build_report()
    report = render_report(findings)
    print(report)


if __name__ == "__main__":
    main()
