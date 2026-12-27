$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $src = "C:\Users\hp\Downloads\MELOMIND_MERGED_REPORT_CENTERED.docx"
    $pdf = "C:\Users\hp\Downloads\MELOMIND_MERGED_REPORT_CENTERED.pdf"
    $doc = $word.Documents.Open($src, $false, $true) # ReadOnly=$true
    # wdExportFormatPDF = 17, wdExportOptimizeForPrint = 0, wdExportAllDocument = 0
    $doc.ExportAsFixedFormat($pdf, 17, $false, 0, 0, 0, $false, $false, 0, $false, $false, $true)
    $doc.Close($false)
    Write-Output "SAVED:$pdf"
} finally {
    $word.Quit()
}
