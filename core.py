"""Comandos do APEX PC Optimizer, executados via PowerShell."""
import re
import subprocess

DIAGNOSTICOS = {
    "Sistema": "Get-CimInstance Win32_OperatingSystem | Format-List Caption,Version,OSArchitecture,LastBootUpTime",
    "Hardware": "Get-CimInstance Win32_Processor | Format-List Name,NumberOfCores,LoadPercentage; "
                "Get-CimInstance Win32_OperatingSystem | Format-List "
                "@{n='RAM total (GB)';e={[math]::Round($_.TotalVisibleMemorySize/1MB,1)}},"
                "@{n='RAM livre (GB)';e={[math]::Round($_.FreePhysicalMemory/1MB,1)}}",
    "Discos": "Get-PhysicalDisk | Format-Table FriendlyName,MediaType,HealthStatus -AutoSize",
    "Inicialização": "Get-CimInstance Win32_StartupCommand | Format-List Name,Command",
}


def powershell(comando):
    r = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command",
         "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + comando],
        capture_output=True, encoding="utf-8", errors="replace", timeout=60,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or "Falha no PowerShell")
    return r.stdout.strip()


def diagnostico(nome):
    return powershell(DIAGNOSTICOS[nome] + " | Out-String -Width 200") or "Nada encontrado."


def ler_planos(texto):
    """Extrai {nome: (guid, ativo)} da saída de `powercfg /list`."""
    padrao = r"([0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12})\s+\((.+)\)[ \t]*(\*?)"
    return {nome: (guid, bool(a)) for guid, nome, a in re.findall(padrao, texto)}


def planos():
    return ler_planos(powershell("powercfg /list"))


def ativar_plano(guid):
    powershell(f"powercfg /setactive {guid}")
