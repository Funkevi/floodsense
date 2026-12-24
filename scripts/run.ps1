. .\scripts\bootstrap.ps1
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:GDAL_PAM_ENABLED='NO'
& (Safe '.local/envs/python/python.exe') -m geoai @args
if($LASTEXITCODE){throw "GeoRescue exit $LASTEXITCODE"}
