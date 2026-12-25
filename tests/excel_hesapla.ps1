# Verilen satirlari gecici calisma kitabina yazar, Excel'de hesaplar, sonucu JSON olarak yazar.
param([string]$Istek, [string]$Yanit)
$ErrorActionPreference = 'Stop'
$i = [IO.File]::ReadAllText($Istek, [Text.Encoding]::UTF8) | ConvertFrom-Json
function Invoke-Tekrar([scriptblock]$Is) {
  for ($n = 1; ; $n++) {
    try { return & $Is } catch {
      if ($n -ge 5 -or $_.Exception.ToString() -notmatch '0x80010001|0x8001010A|rejected') { throw }
      Start-Sleep -Milliseconds (400 * $n)
    }
  }
}
# Tek tur (metin) atanir; Excel sayiyi kendisi tanir. Karisik tur atamasi PowerShell 5'te hata verir.
function Get-Metin($d) { [Convert]::ToString($d, [Globalization.CultureInfo]::InvariantCulture) }
$x = New-Object -ComObject Excel.Application
try {
  Invoke-Tekrar { $x.Visible = $false; $x.DisplayAlerts = $false }
  $wb = Invoke-Tekrar { $x.Workbooks.Open($i.dosya, 0, $false) }
  Invoke-Tekrar { $x.Calculation = -4135 }      # her hucrede degil, asagida bir kez hesaplanir
  foreach ($h in $i.hucreler) {
    Invoke-Tekrar { $wb.Worksheets.Item($h.sayfa).Range($h.adres).Formula = (Get-Metin $h.deger) } | Out-Null
  }
  $ws = Invoke-Tekrar { $wb.Worksheets.Item($i.sayfa) }
  $son = Invoke-Tekrar { $ws.Cells.Item(4, $ws.Columns.Count).End(-4159).Column }
  $sutun = @{}
  for ($c = 1; $c -le $son; $c++) { $sutun[[string](Invoke-Tekrar { $ws.Cells.Item(4, $c).Value2 })] = $c }
  $r = 5
  foreach ($s in $i.satirlar) {
    foreach ($p in $s.PSObject.Properties) {
      if (-not $sutun.ContainsKey($p.Name)) { throw "Sutun yok: $($p.Name)" }
      Invoke-Tekrar { $ws.Cells.Item($r, $sutun[$p.Name]).Formula = (Get-Metin $p.Value) } | Out-Null
    }
    $r++
  }
  Invoke-Tekrar { $x.CalculateFull() }
  $sonuc = @()
  for ($k = 5; $k -lt $r; $k++) {
    $o = [ordered]@{}
    $satir = Invoke-Tekrar { , $ws.Range($ws.Cells.Item($k, 1), $ws.Cells.Item($k, $son + 1)).Value2 }
    foreach ($ad in $sutun.Keys) { $o[$ad] = [string]$satir[1, $sutun[$ad]] }
    $sonuc += [pscustomobject]$o
  }
  [IO.File]::WriteAllText($Yanit, (ConvertTo-Json -InputObject @($sonuc) -Depth 4), (New-Object Text.UTF8Encoding $false))
  Invoke-Tekrar { $wb.Close($false) }
} finally {
  Invoke-Tekrar { $x.Quit() }
  [void][Runtime.InteropServices.Marshal]::ReleaseComObject($x)
}
