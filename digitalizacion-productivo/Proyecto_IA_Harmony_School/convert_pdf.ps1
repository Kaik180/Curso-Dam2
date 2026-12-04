$baseDir = "C:\Users\kevin\OneDrive\Documentos\GitHub\Curso-Dam2\digitalizacion-productivo\Proyecto_IA_Harmony_School"
$parentDir = "C:\Users\kevin\OneDrive\Documentos\GitHub\Curso-Dam2\digitalizacion-productivo"
$docxPath = "$baseDir\Informe_IA_Harmony_School_Kevin.docx"
$pdfPath  = "$baseDir\Informe_IA_Harmony_School_Kevin.pdf"

$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($docxPath)
    foreach ($toc in $doc.TablesOfContents) {
        $toc.Update()
    }
    $doc.Fields.Update() | Out-Null
    $doc.Save()
    $doc.ExportAsFixedFormat($pdfPath, 17)
    $doc.Close(0)
    Write-Host "TOC updated and PDF exported: $pdfPath"
    Copy-Item $docxPath "$parentDir\Informe_IA_Harmony_School_Kevin.docx" -Force
    Copy-Item $pdfPath  "$parentDir\Informe_IA_Harmony_School_Kevin.pdf" -Force
} catch {
    Write-Host "Error during PDF export: $_"
    exit 1
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}
