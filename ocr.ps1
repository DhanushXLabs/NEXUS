$ErrorActionPreference = 'Stop'
[Windows.Media.Ocr.OcrEngine,Windows.Media.Ocr,ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime] | Out-Null
[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime] | Out-Null
[Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime] | Out-Null

$lang = New-Object Windows.Globalization.Language 'en-US'
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($lang)

function Invoke-WinRt($asyncOp) {
    $asyncOp.AsTask().GetAwaiter().GetResult()
}

$folder = 'E:\Projectmark43\project nexus\rendered'
$files = Get-ChildItem -Path $folder -Filter '*.png' | Sort-Object Name
foreach ($f in $files) {
    $sf = Invoke-WinRt ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName))
    $stream = Invoke-WinRt ($sf.OpenAsync([Windows.Storage.FileAccessMode]::Read))
    $decoder = Invoke-WinRt ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream))
    $bitmap = Invoke-WinRt ($decoder.GetSoftwareBitmapAsync())
    $result = Invoke-WinRt ($engine.RecognizeAsync($bitmap))
    $text = $result.Text
    $out = Join-Path 'E:\Projectmark43\project nexus\ocr' ($f.BaseName + '.txt')
    [System.IO.Directory]::CreateDirectory('E:\Projectmark43\project nexus\ocr') | Out-Null
    [System.IO.File]::WriteAllText($out, $text, [System.Text.Encoding]::UTF8)
    Write-Output ("{0}`t{1} chars" -f $f.Name, $text.Length)
    $stream.Dispose()
}
