$ErrorActionPreference = 'Stop'
[Windows.Media.Ocr.OcrEngine,Windows.Media.Ocr,ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime] | Out-Null
[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime] | Out-Null
[Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime] | Out-Null

$lang = New-Object Windows.Globalization.Language 'en-US'
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($lang)

function Invoke-WinRt($asyncOp) { $asyncOp.AsTask().GetAwaiter().GetResult() }

$folder = 'C:\Users\hp\AppData\Local\Temp\opencode\nexus_ref_images'
$outDir = 'E:\Projectmark43\project nexus\ocr_ref'
[System.IO.Directory]::CreateDirectory($outDir) | Out-Null
$files = Get-ChildItem -Path $folder -Filter '*.jpeg'
foreach ($f in $files) {
    $sf = Invoke-WinRt ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName))
    $stream = Invoke-WinRt ($sf.OpenAsync([Windows.Storage.FileAccessMode]::Read))
    $decoder = Invoke-WinRt ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream))
    $bitmap = Invoke-WinRt ($decoder.GetSoftwareBitmapAsync())
    $result = Invoke-WinRt ($engine.RecognizeAsync($bitmap))
    $out = Join-Path $outDir ($f.BaseName + '.txt')
    [System.IO.File]::WriteAllText($out, $result.Text, [System.Text.Encoding]::UTF8)
    Write-Output ("{0}`t{1} chars" -f $f.Name, $result.Text.Length)
    $stream.Dispose()
}
