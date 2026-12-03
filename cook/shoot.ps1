# usage: cook/shoot.ps1 r01   -> cook/stills/r01/{light,dark,full,mobile}.png + cook/compare/r01/R01.jpg
param([string]$round = 'r01')
$repo = Split-Path $PSScriptRoot -Parent
$chrome = "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
$out = "$repo\cook\stills\$round"; $cmp = "$repo\cook\compare\$round"
New-Item -ItemType Directory -Force $out, $cmp | Out-Null
$url = "file:///" + ($repo -replace '\\','/') + "/index.html"
function Shot($name, $size, $scheme) {
  # preferredColorScheme: 0 = dark, 1 = light
  & $chrome --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=4000 "--blink-settings=preferredColorScheme=$scheme" "--window-size=$size" "--screenshot=$out\$name.png" $url 2>$null | Out-Null
}
Shot light '1440,834' 1
Shot dark '1440,834' 0
Shot full '1440,5200' 1
Shot mobile '390,1600' 1
# reference left, render right, same size (ref is 1065 wide = 1440 viewport scaled)
ffmpeg -loglevel error -y -i "$repo\cook\refs\R01.png" -i "$out\light.png" -filter_complex "[0]scale=1065:-2[a];[1]scale=1065:-2[b];[a][b]vstack=inputs=2" -q:v 3 "$cmp\R01.jpg"
Get-ChildItem $out, $cmp | ForEach-Object { "{0} {1}" -f $_.FullName, $_.Length }
