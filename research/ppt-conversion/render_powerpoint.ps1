param([string]$DeckDirectory = 'deliverables/frontend-d', [string]$RenderDirectory = 'release/frontend-d-qa/powerpoint-final')
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$manifestD = Get-Content -LiteralPath (Join-Path $projectRoot 'research/frontend-d-final/manifest.json') -Raw -Encoding utf8 | ConvertFrom-Json
$renderRoot = Join-Path $projectRoot $RenderDirectory
New-Item -ItemType Directory -Path $renderRoot -Force | Out-Null
$reportD = @()
$powerpointD = New-Object -ComObject PowerPoint.Application
try {
 foreach ($caseD in $manifestD.cases) {
  $deckD = $null
  try {
   $sourceD = Join-Path (Join-Path $projectRoot $DeckDirectory) ($caseD.id + '.pptx')
   $caseRenderD = Join-Path $renderRoot $caseD.id
   New-Item -ItemType Directory -Path $caseRenderD -Force | Out-Null
   $deckD = $powerpointD.Presentations.Open($sourceD, -1, 0, 0)
   $deckD.Export($caseRenderD, 'PNG', 1600, 900)
   $boundsD = @()
   foreach ($slideD in $deckD.Slides) {
    foreach ($shapeD in $slideD.Shapes) {
     if ($shapeD.Name -match '^HTML element .* line ' -and $shapeD.HasTextFrame -eq -1) {
      $rangeD = $shapeD.TextFrame2.TextRange
      $boundsD += @{page=$slideD.SlideIndex;name=$shapeD.Name;text=$rangeD.Text;x=$rangeD.BoundLeft/0.6;y=$rangeD.BoundTop/0.6;w=$rangeD.BoundWidth/0.6;h=$rangeD.BoundHeight/0.6}
     }
    }
   }
   $caseResultD = @{id=$caseD.id;pages=$deckD.Slides.Count;sha256=(Get-FileHash -LiteralPath $sourceD -Algorithm SHA256).Hash.ToLower();renderer='Microsoft PowerPoint';version=$powerpointD.Version;text_bounds=$boundsD}
   $caseResultD | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $renderRoot ($caseD.id+'.json')) -Encoding utf8
   $reportD += @{id=$caseD.id;pages=$deckD.Slides.Count;sha256=$caseResultD.sha256}
   Write-Output ($caseD.id + ': ' + $deckD.Slides.Count + ' slides rendered')
  } finally {
   if ($null -ne $deckD) { $deckD.Close(); [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($deckD) }
  }
 }
 $reportD | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $renderRoot 'render-report.json') -Encoding utf8
} finally {
 [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($powerpointD)
}
# Exit this helper only; do not quit a user's PowerPoint process or other decks.
[Environment]::Exit(0)
