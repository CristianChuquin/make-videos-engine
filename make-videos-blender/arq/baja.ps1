# baja.ps1 - materiales y cielos escaneados CC0 de Poly Haven (https://polyhaven.com/license). Para Windows PowerShell.
# powershell -File baja.ps1 -Busca "marble,roof,plaster"      -> nombres disponibles (busca en nombre, etiquetas y categorias)
# powershell -File baja.ps1 -Dest C:\...\materiales -Mat "castle_brick_07,weathered_planks" -Cielo "kloofendal_43d_clear" -Res 2k
param([string]$Dest,[string]$Mat='',[string]$Cielo='',[string]$Res='2k',[string]$Busca='')
$ProgressPreference='SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol='Tls12'; [Threading.Thread]::CurrentThread.CurrentCulture='en-US'
if($Busca){ foreach($ty in 'textures','hdris'){ $j=Invoke-RestMethod "https://api.polyhaven.com/assets?type=$ty"; foreach($q in $Busca -split ','){ $r=$j.PSObject.Properties | Where-Object { $_.Name -match $q -or ($_.Value.tags -join ' ') -match $q -or ($_.Value.categories -join ' ') -match $q } | ForEach-Object { $_.Name }; if($r){ Write-Output "$ty / $q -> $($r -join ', ')" } } }; exit }
[IO.Directory]::CreateDirectory($Dest)|Out-Null
$reg=Join-Path $Dest 'LICENCIAS.csv'; if(!(Test-Path $reg)){'id,tipo,res,licencia,origen' | Out-File $reg -Encoding utf8}
function Baja($u,$f,$md5){ if((Test-Path $f) -and ((Get-FileHash $f -Algorithm MD5).Hash -eq $md5)){return}; Invoke-WebRequest $u -OutFile $f -UseBasicParsing; if((Get-FileHash $f -Algorithm MD5).Hash -ne $md5){Write-Output "MAL $f"} }
foreach($id in ($Mat -split ',' | Where-Object {$_})){ try{ $j=Invoke-RestMethod "https://api.polyhaven.com/files/$id"; $n=0
  foreach($p in @(@('Diffuse','col'),@('nor_gl','nor'),@('Rough','rug'),@('Displacement','alt'),@('AO','ao'))){ $m=$j.($p[0]); if($m -and $m.$Res){ $e= if($m.$Res.jpg){'jpg'}else{'png'}; $x=$m.$Res.$e; Baja $x.url (Join-Path $Dest "$($id)_$($p[1]).$e") $x.md5; $n++ } }
  $i=Invoke-RestMethod "https://api.polyhaven.com/info/$id"; $d=($i.dimensions | ForEach-Object {[math]::Round($_/1000,3)}) -join 'x'; Set-Content (Join-Path $Dest "$id.txt") $d; "$id,material,$Res,CC0,https://polyhaven.com/a/$id" | Out-File $reg -Append -Encoding utf8; Write-Output "$id $n mapas $d m" }catch{ Write-Output "FALLA $id $($_.Exception.Message)" } }
foreach($id in ($Cielo -split ',' | Where-Object {$_})){ try{ $j=Invoke-RestMethod "https://api.polyhaven.com/files/$id"; $x=$j.hdri.$Res.exr; Baja $x.url (Join-Path $Dest "$id.exr") $x.md5; "$id,cielo,$Res,CC0,https://polyhaven.com/a/$id" | Out-File $reg -Append -Encoding utf8; Write-Output "$id cielo" }catch{ Write-Output "FALLA $id $($_.Exception.Message)" } }
