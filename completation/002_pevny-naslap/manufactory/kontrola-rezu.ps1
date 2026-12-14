param([Parameter(Mandatory=$true)][string]$Slicer,[string]$Python='python')
$ErrorActionPreference='Stop'
$argsCommon=@('--center','180,180','--bed-shape','0x0,360x0,360x360,0x360','--filament-diameter','1.75','--filament-density','1.27','--temperature','240','--bed-temperature','80','--first-layer-temperature','240','--first-layer-bed-temperature','80','--layer-height','.2','--first-layer-height','.2','--perimeters','3','--support-material','--fill-density','30%')
foreach($side in '47-prava','47-leva'){
    $dir=Join-Path $PSScriptRoot "varianty/$side/0.1.0.1"
    $stl=Join-Path $dir "002-$side-0.1.0.1-mm.stl"
    $file=Join-Path ([System.IO.Path]::GetTempPath()) "kontrola-002-$side.gcode"
    $topology=& $Slicer --info $stl
    if ($LASTEXITCODE -ne 0){throw 'Chyba kontroly STL'}
    & $Slicer @argsCommon --export-gcode --output $file $stl
    if ($LASTEXITCODE -ne 0){throw 'Chyba řezu'}
    $lines=Get-Content -LiteralPath $file
    $values=$lines|Select-String '^; (filament used \[|estimated printing time)'
    $layers=($lines|Select-String '^;LAYER_CHANGE$').Count
    $mass=& $Python (Join-Path $PSScriptRoot 'hmotnost-fff.py') $file
    if ($LASTEXITCODE -ne 0){throw 'Chyba rozdělení podpěr'}
    @('PrusaSlicer 2.9.4 | geometrická kontrola FFF, alternativní PETG, profil virtuálního stroje.',
        "Artikl 002 / $side / 0.1.0.1","Počet značek LAYER_CHANGE v G-code včetně samostatných rovin podpěr: $layers",$topology,$values.Line,$mass)|
        ForEach-Object {$_}|Set-Content -Encoding utf8 -LiteralPath (Join-Path $dir 'kontrola-rezu.txt')
}
