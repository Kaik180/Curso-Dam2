param(
    [string]$Docx = "$PSScriptRoot\..\Memoria_LeadCraft_Hito2_Kevin.docx"
)
$docx = (Resolve-Path $Docx).Path
$pdf = [System.IO.Path]::ChangeExtension($docx, ".pdf")
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $d = $word.Documents.Open($docx)
    $d.Repaginate()
    foreach ($f in $d.Fields) { [void]$f.Update() }
    foreach ($t in $d.TablesOfContents) { $t.Update() }
    foreach ($t in $d.TablesOfFigures) { $t.Update() }
    $d.Repaginate()
    foreach ($t in $d.TablesOfContents) { $t.Update() }
    foreach ($t in $d.TablesOfFigures) { $t.Update() }
    $d.Save()
    $d.ExportAsFixedFormat($pdf, 17)   # 17 = wdExportFormatPDF
    Write-Output ("Paginas: " + $d.ComputeStatistics(2))
    $d.Close($false)
} finally {
    $word.Quit()
}
Write-Output $pdf
