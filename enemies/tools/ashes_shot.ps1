# ashes_shot.ps1 - start Ashes 2063 flat in a window, wait for the map, take screen pictures, close the game.
# Made 2026-11-29 (Workshop) after doing these steps by hand three times.
#   powershell -File ashes_shot.ps1 -Launcher "<game>\Play ....bat" -Map MAP01 -Out <folder> `
#       -Extra '-file ".\3DWeapons\enemies\wall_test.pk3"' -Steps "WAIT:6","SHOT:thrown","WAIT:4","SHOT:sat"
# A step is "SHOT:<name>" (picture of the window) or "WAIT:<seconds>". What happens in the game is driven by a small
# ZScript test pack loaded with -Extra (tools\thug_preview, tools\wall_test), never by typed console commands.
# IT TAKES THE FOCUS: before each picture the game window is brought to the front (a screen copy only sees what is on
# top), so do not type into another window while it runs.
# Why a screen copy: the game draws with OpenGL, so PrintWindow gives a black picture; +wait/+screenshot on the command
# line did not run either. CopyFromScreen of the window, brought to the front, works.
# Closing: only by the window's own close (CloseMainWindow). If the game does not close (a script error box holds it
# open), the script says so and leaves it for a person to close.
# Note: this shell sets NoDefaultCurrentDirectoryInExePath=1, so launchers must call other .bat files by full path.
param([string]$Launcher, [string]$Map = "MAP01", [string]$Out, [string[]]$Steps = @(), [string]$Extra = "", [switch]$Leave)
$ErrorActionPreference = "Stop"
$Steps = @($Steps | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })   # powershell -File joins an array into one "a,b,c"
$game = Split-Path $Launcher -Parent
$log = Join-Path $Out "game.log"
New-Item -ItemType Directory -Force $Out | Out-Null
Remove-Item $log -ErrorAction SilentlyContinue
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class AshWin { [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
public struct RECT { public int L,T,R,B; } }
"@
function Close-Game {
    foreach ($g in @(Get-Process gzdoomvr -ErrorAction SilentlyContinue)) {
        $g.CloseMainWindow() | Out-Null
        if (-not $g.WaitForExit(8000)) { "GAME STILL OPEN (pid $($g.Id)): close it by hand (an error box may be holding it)" } } }
Start-Process -FilePath cmd.exe -WorkingDirectory $game -WindowStyle Minimized -ArgumentList `
    "/c `"`"$Launcher`" $Extra +vr_mode 0 +vid_fullscreen 0 +logfile `"$log`" +map $Map`""
$t = 0
while ($t -lt 120) { Start-Sleep 2; $t += 2
    if ((Test-Path $log) -and (Select-String -Path $log -Pattern "^$Map - |Script error|Execution could not" -Quiet)) { break } }
if (-not (Test-Path $log) -or -not (Select-String -Path $log -Pattern "^$Map - " -Quiet)) {
    "MAP NOT LOADED after $t s"
    if (Test-Path $log) { Select-String -Path $log -Pattern "Script error" -Context 0,1 | Select-Object -First 6 | ForEach-Object { $_.ToString() } }
    Close-Game
    exit 1 }
Start-Sleep 3
$p = Get-Process gzdoomvr | Select-Object -First 1
function Shot($name) {
    [AshWin]::SetForegroundWindow($p.MainWindowHandle) | Out-Null; Start-Sleep -Milliseconds 400
    $r = New-Object AshWin+RECT; [AshWin]::GetWindowRect($p.MainWindowHandle, [ref]$r) | Out-Null
    $b = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
    [System.Drawing.Graphics]::FromImage($b).CopyFromScreen($r.L, $r.T, 0, 0, $b.Size)
    $f = Join-Path $Out "$name.png"; $b.Save($f); "shot $f" }
foreach ($s in $Steps) {
    if ($s -like "SHOT:*") { Shot $s.Substring(5) }
    elseif ($s -like "WAIT:*") { Start-Sleep -Seconds ([double]$s.Substring(5)) }
    else { "UNKNOWN STEP '$s' (only SHOT:<name> and WAIT:<seconds>; drive the game with a ZScript test pack)" } }
if (-not $Leave) { Close-Game }
Select-String -Path $log -Pattern "error|warning|could not|unknown|walltest" | Where-Object { $_.Line -notmatch 'GL_EXT' } |
    Select-Object -First 30 | ForEach-Object { "log: " + $_.Line }
