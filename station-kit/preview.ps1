Set-Location -LiteralPath $PSScriptRoot
$env:TEMP=$PWD.Path
$env:TMP=$PWD.Path
$env:BLENDER_USER_RESOURCES=$PWD.Path
$env:PYTHONDONTWRITEBYTECODE=1
python -B scene.py
if ($LASTEXITCODE -ne 0) {exit 1}
& 'C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe' -b -t 4 --factory-startup --disable-autoexec --python-exit-code 1 -P render.py *> render.log
exit $LASTEXITCODE
