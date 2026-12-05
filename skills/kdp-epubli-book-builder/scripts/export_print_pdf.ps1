# Generischer Word-COM-PDF-Export (Windows) für KDP & epubli:
# - Aktualisiert Inhaltsverzeichnisse (TOC) automatisch
# - Exportiert PDF/A-1b (UseISO19005_1 = $true), Schriften eingebettet, 0 PDF-Lesezeichen (CreateBookmarks = 0)
# - Gibt EXACT_PAGES für die exakte Buchrücken-Berechnung aus
#
# Aufruf:
#   powershell -ExecutionPolicy Bypass -File export_print_pdf.ps1 -DocxPath build\mein_buch_KDP.docx -PdfPath build\mein_buch_KDP.pdf
param(
    [Parameter(Mandatory=$true)][string]$DocxPath,
    [Parameter(Mandatory=$true)][string]$PdfPath
)
$ErrorActionPreference = "Stop"
[string]$docxAbs = (Resolve-Path $DocxPath).Path
[string]$pdfAbs  = [System.IO.Path]::GetFullPath($PdfPath)

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    $doc = $word.Documents.Open($docxAbs, $false, $true)
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2) # wdStatisticPages
    # 17 = wdFormatPDF, OptimizeFor = 0 (Print), CreateBookmarks = 0 (KDP: no bookmarks), UseISO19005_1 = $true
    $doc.ExportAsFixedFormat($pdfAbs, 17, $false, 0, 0, 1, 1, 0, $true, $true, 0, $true, $true, $true)
    $doc.Close([ref]$false)
    Write-Output "WORD_EXPORT_OK"
    Write-Output "EXACT_PAGES=$pages"
    Write-Output "PDF_PATH=$pdfAbs"
    Write-Output "PDF_SIZE=$((Get-Item $pdfAbs).Length)"
} finally {
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}
