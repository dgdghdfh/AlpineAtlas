param(
    [Parameter(Mandatory = $true)]
    [string] $OutputDirectory
)
$ErrorActionPreference = 'Stop'
$zoom = 11
$tileCount = [Math]::Pow(2, $zoom)
$areas = @(
    @(35.3606, 138.7274, 13700),
    @(27.9881, 86.9250, 26100),
    @(36.1040, -112.0940, 15100),
    @(37.7370, -119.5900, 15700),
    @(43.0760, 11.6180, 11800),
    @(48.3660, 7.6570, 11800),
    @(45.8326, 6.8653, 10800),
    @(-32.6532, -70.0109, 11200),
    @(-3.0674, 37.3556, 11200),
    @(19.4750, -155.6080, 11200),
    @(25.2736, 110.2900, 9600),
    @(-3.1190, -60.0210, 12000),
    @(-25.3444, 131.0369, 11200),
    @(-43.5950, 170.1400, 11200)
)
$tileIds = [System.Collections.Generic.HashSet[string]]::new()
foreach ($area in $areas) {
    $latitude = [Math]::PI * $area[0] / 180.0
    $longitude = $area[1]
    $metres = $area[2]
    $radius = $metres / 40075016.686 / [Math]::Cos($latitude) * $tileCount + 0.01
    $centerX = (($longitude + 180.0) / 360.0) * $tileCount
    $centerY = (1.0 - [Math]::Log([Math]::Tan([Math]::PI / 4.0 + $latitude / 2.0)) / [Math]::PI) / 2.0 * $tileCount
    $minimumX = [Math]::Floor($centerX - $radius)
    $maximumX = [Math]::Floor($centerX + $radius)
    $minimumY = [Math]::Floor($centerY - $radius)
    $maximumY = [Math]::Floor($centerY + $radius)
    for ($x = $minimumX; $x -le $maximumX; $x++) {
        for ($y = $minimumY; $y -le $maximumY; $y++) {
            [void] $tileIds.Add("$zoom-$x-$y")
        }
    }
}
$OutputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)
[System.IO.Directory]::CreateDirectory($OutputDirectory) | Out-Null
foreach ($tileId in ($tileIds | Sort-Object)) {
    $parts = $tileId.Split('-')
    $path = [System.IO.Path]::Combine($OutputDirectory, "$tileId.png")
    if ((Test-Path -LiteralPath $path) -and (Get-Item -LiteralPath $path).Length -gt 1000) {
        continue
    }
    $uri = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/$($parts[0])/$($parts[1])/$($parts[2]).png"
    & curl.exe --fail --silent --show-error --location --retry 3 --max-time 45 $uri --output $path
    if ($LASTEXITCODE -ne 0 -or (Get-Item -LiteralPath $path -ErrorAction SilentlyContinue).Length -le 1000) {
        throw "Could not download Terrain Tile $tileId"
    }
}
Write-Output "Downloaded or verified $($tileIds.Count) z$zoom Terrain Tiles in $OutputDirectory"
