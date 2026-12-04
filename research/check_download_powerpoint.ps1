param([string]$RenderDirectory='release/plate-native')
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$manifest=Get-Content -LiteralPath (Join-Path $root 'downloads/manifest.json') -Raw -Encoding utf8 | ConvertFrom-Json
$out=Join-Path $root $RenderDirectory
New-Item -ItemType Directory -Path $out -Force | Out-Null
$results=@()
$app=New-Object -ComObject PowerPoint.Application
try {
 foreach($case in $manifest.cases){
  $deck=$null
  try{
   $file=Join-Path $root $case.files.pptx.path
   $folder=Join-Path $out $case.id
   New-Item -ItemType Directory -Path $folder -Force | Out-Null
   $deck=$app.Presentations.Open($file,-1,0,0)
   $deck.Export($folder,'PNG',1280,720)
   $issues=@()
   foreach($slide in $deck.Slides){
    foreach($shape in $slide.Shapes){
     if($shape.HasTextFrame -eq -1 -and $shape.TextFrame2.HasText -eq -1){
      $r=$shape.TextFrame2.TextRange
      if($r.BoundWidth -gt $shape.Width+2 -or $r.BoundHeight -gt $shape.Height+2){
       $issues+=@{slide=$slide.SlideIndex;name=$shape.Name;text=$r.Text;boundWidth=$r.BoundWidth;boxWidth=$shape.Width;boundHeight=$r.BoundHeight;boxHeight=$shape.Height}
      }
     }
    }
   }
   $results+=@{id=$case.id;pages=$deck.Slides.Count;issues=$issues;sha256=(Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLower()}
   Write-Output ($case.id+': '+$deck.Slides.Count+' pages / '+$issues.Count+' issues')
  }finally{if($null -ne $deck){$deck.Close();[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($deck)}}
 }
 $results | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath (Join-Path $root 'docs/download-plate-native-qa.json') -Encoding utf8
}finally{[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($app)}
[Environment]::Exit(0)
