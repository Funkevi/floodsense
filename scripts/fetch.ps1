. .\scripts\bootstrap.ps1
if((Get-PSDrive D).Free -lt 500MB){throw 'low disk'}
$base='https://spacenet-dataset.s3.amazonaws.com/spacenet/SN8_floods/Germany_Training_Public/'
foreach($key in 'Germany_Training_Public_reference.csv','Germany_Training_Public_label_image_mapping.csv','annotations/0_41_59.geojson','PRE-event/10500500C4DD7000_0_41_59.tif','POST-event/10500500E6DD3C00_0_41_59.tif'){
 $dest=Safe ('data/raw/'+[IO.Path]::GetFileName($key))
 $tmp=Safe ('data/raw/'+[IO.Path]::GetFileName($key)+'.part')
 $h=Invoke-WebRequest -Method Head -Uri ($base+$key) -MaximumRedirection 0
 $md5=([string]$h.Headers.ETag).Trim('"')
 $size=[long]([string]$h.Headers.'Content-Length')
 if($size -gt 16MB -or $size -lt 10 -or $md5 -notmatch '^[0-9a-f]{32}$'){throw 'metadata'}
 if(!(Test-Path $dest)){
 & C:\Windows\System32\curl.exe -q -fsS --retry 2 --max-time 90 -C - --max-filesize $size ($base+$key) -o $tmp
 if($LASTEXITCODE -or (Get-FileHash $tmp -Algorithm MD5).Hash -ne $md5 -or (Get-Item $tmp).Length -ne $size){throw 'integrity'}
 $stream=[IO.File]::OpenRead($tmp)
 $magic=$stream.ReadByte()
 $stream.Dispose()
 if($magic -eq 60 -or ($key.EndsWith('.tif') -and $magic -notin 73,77)){throw 'content'}
 [IO.File]::Move($tmp,$dest)}
 if((Get-FileHash $dest -Algorithm MD5).Hash -ne $md5){throw 'revision mismatch'}
 "$key $size $md5"
}
