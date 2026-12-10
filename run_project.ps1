[CmdletBinding()]
param(
    [ValidateSet("all", "gateway", "web", "sim", "stop")]
    [string]$Mode = "all",
    [switch]$IncludeSim
)

$ErrorActionPreference = "Stop"

$projectRoot = $PSScriptRoot
$edgeGatewayPath = Join-Path $projectRoot "edge_gateway"
$pythonExecutable = Join-Path $projectRoot "venv_nckh\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $pythonExecutable -PathType Leaf)) {
    $pythonExecutable = "python"
}

function Ensure-DockerReady {
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
        throw "Khong tim thay lenh 'docker'. Hay cai Docker Desktop va them vao PATH."
    }

    & docker info *> $null
    if ($LASTEXITCODE -eq 0) {
        return
    }

    $dockerDesktopExe = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (Test-Path -LiteralPath $dockerDesktopExe -PathType Leaf) {
        Write-Host "Docker daemon chua chay, dang khoi dong Docker Desktop..."
        Start-Process -FilePath $dockerDesktopExe | Out-Null

        for ($i = 0; $i -lt 30; $i++) {
            Start-Sleep -Seconds 2
            & docker info *> $null
            if ($LASTEXITCODE -eq 0) {
                return
            }
        }
    }

    throw "Docker Desktop chua san sang. Hay mo Docker Desktop roi thu lai."
}

function Start-MosquittoContainer {
    Ensure-DockerReady

    $existing = & docker ps -a -q -f "name=^/edge-mosquitto$"
    if ($existing) {
        $running = & docker ps -q -f "name=^/edge-mosquitto$"
        if (-not $running) {
            & docker start edge-mosquitto | Out-Null
            if ($LASTEXITCODE -ne 0) {
                & docker rm -f edge-mosquitto | Out-Null
                Invoke-DockerCompose -ComposeArguments @("up", "-d", "mosquitto")
            }
        }
        Write-Host "Mosquitto container ready (edge-mosquitto)."
        return
    }

    Invoke-DockerCompose -ComposeArguments @("up", "-d", "mosquitto")
}

function Invoke-DockerCompose {
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$ComposeArguments
    )

    Ensure-DockerReady

    Push-Location $edgeGatewayPath
    try {
        & docker compose @ComposeArguments
        if ($LASTEXITCODE -ne 0) {
            throw "Docker Compose failed with exit code $LASTEXITCODE."
        }
    }
    finally {
        Pop-Location
    }
}

function Start-ProjectPythonProcess {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Name,
        [Parameter(Mandatory = $true)]
        [string]$Arguments,
        [Parameter(Mandatory = $true)]
        [string]$WorkingDirectory,
        [Parameter(Mandatory = $true)]
        [string]$StandardOutputPath,
        [Parameter(Mandatory = $true)]
        [string]$StandardErrorPath
    )

    $process = Start-Process `
        -FilePath $pythonExecutable `
        -ArgumentList $Arguments `
        -WorkingDirectory $WorkingDirectory `
        -WindowStyle Hidden `
        -RedirectStandardOutput $StandardOutputPath `
        -RedirectStandardError $StandardErrorPath `
        -PassThru

    Write-Host "$Name started (PID $($process.Id))."
}

function Start-SensorSimulator {
    $simulator = Join-Path $projectRoot "experiments\sensor_simulator.py"
    if (Test-Path -LiteralPath $simulator -PathType Leaf) {
        Start-ProjectPythonProcess `
            -Name "Sensor simulator" `
            -Arguments ('-u "{0}"' -f $simulator) `
            -WorkingDirectory $projectRoot `
            -StandardOutputPath (Join-Path $projectRoot "sim.log") `
            -StandardErrorPath (Join-Path $projectRoot "sim_err.log")
    }
}

function Start-Gateway {
    Start-MosquittoContainer

    $edgeService = Join-Path $edgeGatewayPath "edge_service.py"
    $syncWorker = Join-Path $edgeGatewayPath "sync_worker.py"

    Start-ProjectPythonProcess `
        -Name "Edge service" `
        -Arguments ('-u "{0}"' -f $edgeService) `
        -WorkingDirectory $edgeGatewayPath `
        -StandardOutputPath (Join-Path $edgeGatewayPath "edge.log") `
        -StandardErrorPath (Join-Path $edgeGatewayPath "edge_err.log")

    Start-ProjectPythonProcess `
        -Name "Sync worker" `
        -Arguments ('-u "{0}"' -f $syncWorker) `
        -WorkingDirectory $edgeGatewayPath `
        -StandardOutputPath (Join-Path $edgeGatewayPath "sync.log") `
        -StandardErrorPath (Join-Path $edgeGatewayPath "sync_err.log")
}

function Start-WebDashboard {
    $webPath = Join-Path $projectRoot "web_dashboard"
    $arguments = '-m uvicorn --app-dir "{0}" web_dashboard.app:app --host 0.0.0.0 --port 8000' -f $projectRoot

    Start-ProjectPythonProcess `
        -Name "Web Dashboard" `
        -Arguments $arguments `
        -WorkingDirectory $projectRoot `
        -StandardOutputPath (Join-Path $webPath "web.log") `
        -StandardErrorPath (Join-Path $webPath "web_err.log")
}

function Stop-ProjectProcesses {
    $edgeServicePattern = [regex]::Escape((Join-Path $edgeGatewayPath "edge_service.py"))
    $syncWorkerPattern = [regex]::Escape((Join-Path $edgeGatewayPath "sync_worker.py"))
    $simulatorPattern = [regex]::Escape((Join-Path $projectRoot "experiments\sensor_simulator.py"))
    $projectRootPattern = [regex]::Escape($projectRoot)

    $processes = Get-CimInstance Win32_Process | Where-Object {
        $_.Name -match '^pythonw?\.exe$' -and (
            $_.CommandLine -match $edgeServicePattern -or
            $_.CommandLine -match $syncWorkerPattern -or
            $_.CommandLine -match $simulatorPattern -or
            ($_.CommandLine -match $projectRootPattern -and $_.CommandLine -match 'uvicorn.*web_dashboard\.app:app')
        )
    }

    foreach ($process in $processes) {
        $existingProc = Get-Process -Id $process.ProcessId -ErrorAction SilentlyContinue
        if ($existingProc) {
            Stop-Process -Id $process.ProcessId -Force -ErrorAction SilentlyContinue
            Write-Host "Stopped Python process (PID $($process.ProcessId))."
        }
    }
}

switch ($Mode) {
    "all" {
        Start-Gateway
        Start-WebDashboard
        if ($IncludeSim) {
            Start-SensorSimulator
        }
        Write-Host "System is up: Dashboard at http://localhost:8000"
    }
    "gateway" {
        Start-Gateway
    }
    "web" {
        Start-WebDashboard
    }
    "sim" {
        $simulator = Join-Path $projectRoot "experiments\sensor_simulator.py"
        Push-Location $projectRoot
        try {
            & $pythonExecutable $simulator
            if ($LASTEXITCODE -ne 0) {
                throw "Sensor simulator exited with code $LASTEXITCODE."
            }
        }
        finally {
            Pop-Location
        }
    }
    "stop" {
        Stop-ProjectProcesses
        Invoke-DockerCompose -ComposeArguments @("down")
        Write-Host "Project Python processes stopped and Docker Compose services are down."
    }
}