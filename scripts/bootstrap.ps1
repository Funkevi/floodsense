$ErrorActionPreference='Stop'
$root='D:\Chatgpt projects\GeoRescue-AI'
if((Get-Location).Path -cne $root){throw 'Wrong workspace'}
function Safe([string]$name){
 $p=$root
 foreach($a in @('D:\','D:\Chatgpt projects',$root)){
 if((Get-Item -Force -LiteralPath $a).Attributes -band 1024){throw 'Redirect'}}
 foreach($part in ($name -split '[/\\]')){
 if($part -notmatch '^[\w.-]+$' -or $part.EndsWith('.') -or $part -match '^(con|prn|aux|nul|com\d|lpt\d)(\.|$)'){throw "Unsafe path $name"}
 if([IO.Directory]::Exists($p)){
 $item=Get-ChildItem -LiteralPath $p -Force | Where-Object Name -eq $part
 if($item -and (($item.Attributes -band 1024) -or $item.LinkType)){throw 'Link'}}
 $p=[IO.Path]::Combine($p,$part)
 }
 return $p
}
foreach($key in 'TEMP TMP TMPDIR CPL_TMPDIR TEMP_DIR PIP_CACHE_DIR CONDA_PKGS_DIRS CONDA_ENVS_PATH PYTHONPYCACHEPREFIX TORCH_HOME HF_HOME XDG_CACHE_HOME npm_config_cache MPLCONFIGDIR QTWEBENGINE_PROFILE QTWEBENGINE_CACHE_PATH PYTEST_DEBUG_TEMPROOT MLFLOW_TRACKING_URI DOTNET_CLI_HOME NUGET_PACKAGES APPDATA LOCALAPPDATA HOME USERPROFILE GDAL_PAM_PROXY_DIR PROJ_USER_WRITABLE_DIRECTORY PYTHONUSERBASE' -split ' '){
 $rel=if($key -in 'TEMP','TMP','TMPDIR','CPL_TMPDIR'){'.local/temp'}else{".local/cache/$key"}
 [Environment]::SetEnvironmentVariable($key,(Safe $rel),'Process')
}
$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
$env:HF_HUB_OFFLINE='1'
$env:PROJ_NETWORK='OFF'
$env:CUDA_VISIBLE_DEVICES='-1'
$env:PIP_DISABLE_PIP_VERSION_CHECK='1'
$env:PYTHONNOUSERSITE='1'
$env:PYTHONPATH=''
foreach($d in '.local/temp','.local/cache','.local/envs','.local/logs','.local/state','docs','reports','runtime','data/raw','src/geoai','web','configs','tests','packaging/windows','dist/windows'){
 [void][IO.Directory]::CreateDirectory((Safe $d))}
if([IO.Path]::GetTempPath().TrimEnd('\') -ne $env:TEMP){throw 'Temp mismatch'}
