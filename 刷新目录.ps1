$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
python -X utf8 refresh.py
if($LASTEXITCODE){throw '目录生成失败'}
$w=New-Object -ComObject WScript.Shell
$m=Get-Content 资源映射.json -Encoding utf8 -Raw|ConvertFrom-Json
$n=0
foreach($l in $m.PSObject.Properties){
 $p=Join-Path $PSScriptRoot ($l.Name+'.lnk')
 $null=New-Item -ItemType Directory -Path (Split-Path $p) -Force
 $a=$w.CreateShortcut($p);$a.TargetPath=$l.Value;$a.Save()
 if($w.CreateShortcut($p).TargetPath -ne $l.Value){throw $p}
 $n++
}
"verified $n"
