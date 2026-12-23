# Dong goi canh Van phong 3D vao giao_dien\van-phong-3d. Chi can khi sua tep trong nguon-3d. Can git va Node 20.19 tro len.
# Tai ma nguon vitormenoli/agent-office-3d (MIT) dung mot commit tu GitHub va thu vien tu npm, khoang 350 MB, vao thu muc tam.
$ErrorActionPreference = 'Stop'
$commit = '922afd8f4e34ec80b1d780f22f28bc10cc809b94'
$dich = Join-Path (Split-Path -Parent $PSScriptRoot) 'giao_dien\van-phong-3d'
$goc = Join-Path $env:TEMP "hm-van-phong-3d-$($commit.Substring(0, 7))"
function Kiem($viec) { if ($LASTEXITCODE -ne 0) { throw "Khong xong: $viec" } }

if (-not (Test-Path "$goc\LICENSE")) {
  Write-Host '  Dang tai ma nguon...'
  git init -q $goc; Kiem 'git init'
  git -C $goc fetch -q --depth 1 https://github.com/vitormenoli/agent-office-3d.git $commit; Kiem 'tai ma nguon'
}
git -C $goc -c advice.detachedHead=false checkout -q --force $commit; Kiem 'lay dung commit'
Push-Location $goc
try {
  if (-not (Test-Path 'node_modules\.package-lock.json')) {
    Write-Host '  Dang tai thu vien...'
    npm.cmd ci --ignore-scripts --prefer-offline --no-audit --no-fund; Kiem 'npm ci'
  }
  if (Test-Path 'cua-minh') { Remove-Item -Recurse -Force 'cua-minh' }
  Copy-Item -Recurse $PSScriptRoot 'cua-minh'
  npx.cmd vite build -c cua-minh/vite.config.mjs --outDir $dich; Kiem 'dong goi'
} finally { Pop-Location }
Write-Host '  Xong. Canh 3D nam trong giao_dien\van-phong-3d'
