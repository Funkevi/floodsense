. .\scripts\bootstrap.ps1
function FetchPackage($url,$name,$algo,$hash){
 $dest=Safe ".local/cache/$name"
 if(!(Test-Path -LiteralPath $dest)){
 & C:\Windows\System32\curl.exe -q -fsS --max-time 180 --max-filesize 15000000 $url -o (Safe ".local/cache/$name.part")
 if($LASTEXITCODE -or (Get-FileHash "$dest.part" -Algorithm $algo).Hash -ne $hash){throw 'download failed'}
 [IO.File]::Move("$dest.part",$dest)}
 if((Get-FileHash $dest -Algorithm $algo).Hash -ne $hash){throw 'checksum'}
 return $dest
}
$zip=FetchPackage https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip py.zip MD5 6d9aa08531d48fcc261ba667e2df17c4
$dir=Safe '.local/envs/python'
if(!(Test-Path $dir)){
 $z=[IO.Compression.ZipFile]::OpenRead($zip)
 $seen=@{}
 foreach($e in $z.Entries){
 if($e.FullName -ne $e.Name -or $seen.ContainsKey($e.Name) -or $e.Length -gt 30MB -or (($e.ExternalAttributes -shr 16) -band 0xf000) -eq 0xa000){throw 'layout'}
 $seen[$e.Name]=Safe ".local/envs/python/$($e.Name)"}
 $z.Dispose()
 [IO.Compression.ZipFile]::ExtractToDirectory($zip,$dir)
}
$wheel=(Invoke-RestMethod https://pypi.org/pypi/pip/25.1.1/json).urls | Where-Object packagetype -eq bdist_wheel
if($wheel.url -notlike 'https://files.pythonhosted.org/*'){throw 'source'}
$wh=FetchPackage $wheel.url pip.whl SHA256 $wheel.digests.sha256
@('python311.zip','.','packages','qt','../../cache/pip.whl','../../../src','import site') | Set-Content (Safe '.local/envs/python/python311._pth') -Encoding ascii
$py=Safe '.local/envs/python/python.exe'
& $py -c "import sys,tempfile;print(sys.executable,tempfile.gettempdir())"
if($LASTEXITCODE){throw 'python'}
if(!(Test-Path (Safe '.local/envs/python/packages'))){
& $py -m pip --isolated install --no-cache-dir --disable-pip-version-check --only-binary=:all: --target (Safe '.local/envs/python/packages') --report (Safe 'reports/packages.json') numpy==2.2.6 rasterio==1.4.3 shapely==2.1.1 pillow==11.3.0 pyproj==3.7.1
if($LASTEXITCODE){throw 'packages'}
}
if(!(Test-Path (Safe '.local/envs/python/qt'))){
 & $py -m pip --isolated install --disable-pip-version-check --no-cache-dir --only-binary=:all: --target (Safe '.local/envs/python/qt') --report (Safe 'reports/qt.json') PySide6==6.10.2
 if($LASTEXITCODE){throw 'Qt'}
}

