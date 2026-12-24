. .\scripts\bootstrap.ps1
$csc='C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if((Get-Item $csc).Attributes -band 1024){throw 'compiler'}
if((Get-PSDrive D).Free -lt 3GB){throw 'disk'}
$base=Safe 'dist/windows'
$target=Safe 'dist/windows/GeoRescueAI'
if((Test-Path $target) -and (Get-ChildItem $target -Force)){throw 'Preserve existing build'}
$code=Safe 'packaging/windows/Launch.cs'
$exe="$target\GeoRescueAI.exe"
$setup=Safe 'dist/windows/GeoRescueAI-Setup-x64.exe'
$zip=Safe 'dist/windows/FloodSense-0.1.4.zip'
$opts=@('/nologo','/win32icon:web/FloodSense.ico','/codepage:65001','/platform:x64','/target:winexe','/r:System.IO.Compression.dll','/r:System.Windows.Forms.dll')
[void][IO.Directory]::CreateDirectory($target)
& $csc @opts "/out:$exe" $code
if($LASTEXITCODE){throw 'compiler'}
function CopyBundle([string]$folder,[string]$rel){
 $path=Safe $folder
 $stack=[Collections.Generic.Stack[string]]::new()
 $stack.Push($path)
 while($stack.Count){
 foreach($f in (Get-ChildItem -Force -LiteralPath $stack.Pop())){
 if($f.Attributes -band 1024 -or $f.LinkType){throw 'link'}
 $n=[IO.Path]::GetRelativePath($path,$f.FullName)
 if($n -match '(__pycache__|\.pyc$|\.whl$|\.debug\.|^qt\\PySide6\\(doc|glue|include|lib|metatypes|qml|scripts|typesystems|QtAsyncio)\\|^qt\\PySide6\\translations\\qtwebengine_locales\\(?!en-US)|^packages\\bin\\)'){continue}
 if($f.PSIsContainer){$stack.Push($f.FullName);continue}
 $dest=[IO.Path]::Combine($target,$rel,$n)
 [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dest))
 [IO.File]::Copy($f.FullName,$dest)
 }
 }
}
CopyBundle '.local/envs/python' 'runtime'
CopyBundle 'src/geoai' 'src/geoai'
CopyBundle 'web' 'web'
[void][IO.Directory]::CreateDirectory("$target\docs")
[IO.File]::Copy((Safe 'docs/HOW_TO_USE.md'),"$target\docs\HOW_TO_USE.md")
@('python311.zip','.','packages','qt','../src','import site') | Set-Content "$target\runtime\python311._pth" -Encoding ascii
[IO.Compression.ZipFile]::CreateFromDirectory($target,$zip,[IO.Compression.CompressionLevel]::Fastest,$false)
$setupSrc=Safe '.local/temp/Setup.cs'
(Get-Content $code -Raw).Replace('ZIP_HASH',(Get-FileHash $zip).Hash) | Set-Content $setupSrc -Encoding utf8BOM
& $csc @opts /define:SETUP "/out:$setup" $setupSrc
if($LASTEXITCODE){throw 'installer'}
@($exe,$zip,$setup) | ForEach-Object {"$((Get-FileHash $_).Hash)  $([IO.Path]::GetRelativePath($base,$_))"} | Set-Content (Safe 'dist/windows/SHA256SUMS.txt')
Get-Content "$base\SHA256SUMS.txt"







