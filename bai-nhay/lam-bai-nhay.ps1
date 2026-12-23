# Dua mot bai nhay vao Van phong 3D: bat dong tac, dung len hinh nom Blender, dong goi vao app. Can Blender 4.4 tro len, Node va git.
#   Tu video:      powershell -ExecutionPolicy Bypass -File bai-nhay\lam-bai-nhay.ps1 -Tep D:\nhay.mp4 -Ten bai_moi -Tu 5 -Den 25
#   Tu FBX, BVH:   nhu tren, doi -Tep. Khung xuong kieu Mixamo.
#   Sua tay xong:  mo hinh-nom.blend sua, luu, roi chay khong kem gi.
# Video nen quay dung mot nguoi, thay ca dau lan chan, may quay dung yen. Nhay len khong bat duoc tu video, FBX va BVH thi duoc.
# Trung ten thi thay bai cu. Ten the_duc la bai tap the duc, cac ten khac la bai nhay.
param([string]$Tep, [string]$Ten, [double]$Tu = 0, [double]$Den = 9999)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
function Kiem($viec) { if ($LASTEXITCODE -ne 0) { throw "Khong xong: $viec" } }

$blender = Get-ChildItem "$env:ProgramFiles\Blender Foundation\*\blender.exe" -ErrorAction SilentlyContinue | Sort-Object { [version]$_.VersionInfo.ProductVersion.Split(' ')[0] } | Select-Object -Last 1 -ExpandProperty FullName
if (-not $blender) { throw 'Chua co Blender. Tai o https://www.blender.org/download' }
$nguon = @()
if ($Tep) {
  $Tep = (Resolve-Path -LiteralPath $Tep).ProviderPath
  if ($Ten -cnotmatch '^[a-z][a-z0-9_]*$') { throw 'Can -Ten cho bai: chu thuong khong dau, so, gach duoi. Vi du: bai_moi' }
  if ($Tep -notmatch '\.(fbx|bvh)$') {
    $cho = Join-Path $env:TEMP 'hm-bat-dong-tac'
    $py = "$cho\moi-truong\Scripts\python.exe"; $moHinh = "$cho\pose_heavy.task"
    if (-not (Test-Path "$cho\moi-truong\Lib\site-packages\mediapipe")) {
      Write-Host '  Dang tai MediaPipe cua Google, khoang 400 MB sau khi bung, vao thu muc tam...'
      python -m venv "$cho\moi-truong"; Kiem 'tao moi truong Python'
      & $py -m pip install -q --disable-pip-version-check mediapipe==1.5.0; Kiem 'tai MediaPipe'
    }
    if (-not (Test-Path $moHinh)) {
      Invoke-WebRequest -UseBasicParsing 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/1/pose_landmarker_heavy.task' -OutFile "$moHinh.tai"
      if ((Get-FileHash "$moHinh.tai").Hash -ne '64437af838a65d18e5ba7a0d39b465540069bc8aae8308de3e318aad31fcbc7b') { throw 'Tep mo hinh tai ve khong dung ma kiem tra.' }
      Move-Item "$moHinh.tai" $moHinh
    }
    Write-Host '  Dang bat dong tac tu video...'
    $so = [Globalization.CultureInfo]::InvariantCulture
    & $py -X utf8 "$PSScriptRoot\bat_video.py" $Tep $moHinh "$cho\diem.json" $Tu.ToString($so) $Den.ToString($so); Kiem 'bat dong tac'
    $Tep = "$cho\diem.json"
  }
  $nguon = @($Tep, $Ten, $Tu.ToString([Globalization.CultureInfo]::InvariantCulture), $Den.ToString([Globalization.CultureInfo]::InvariantCulture))
}
Write-Host '  Dang dung len hinh nom...'
$blend = "$PSScriptRoot\hinh-nom.blend"
& $blender -b $blend --python-exit-code 1 -P "$PSScriptRoot\hinh_nom.py" -- $blend "$(Split-Path -Parent $PSScriptRoot)\nguon-3d\bai-nhay.json" @nguon; Kiem 'dung hinh nom'
& "$(Split-Path -Parent $PSScriptRoot)\nguon-3d\dong-goi.ps1"
