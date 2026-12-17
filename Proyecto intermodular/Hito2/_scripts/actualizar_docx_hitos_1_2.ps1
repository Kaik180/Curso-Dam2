param(
    [string]$Docx = "$PSScriptRoot\..\Memoria_LeadCraft_Hito1_Hito2_Kevin.docx",
    [string]$PdfCheck = ""    # opcional: exporta aquí un PDF de comprobación (no sobrescribe el PDF oficial)
)
# Abre el DOCX en Word, actualiza índice/campos con las páginas reales y lo guarda.
$docx = (Resolve-Path $Docx).Path
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $d = $word.Documents.Open($docx)
    $d.Repaginate()
    foreach ($f in $d.Fields) { [void]$f.Update() }
    foreach ($s in $d.Sections) { foreach ($ft in $s.Footers) { foreach ($f in $ft.Range.Fields) { [void]$f.Update() } } }
    $d.Repaginate()
    foreach ($f in $d.Fields) { [void]$f.Update() }
    $d.Save()
    if ($PdfCheck) { $d.ExportAsFixedFormat($PdfCheck, 17) }
    Write-Output ("Paginas: " + $d.ComputeStatistics(2))
    $d.Close($false)
} finally {
    $word.Quit()
}
