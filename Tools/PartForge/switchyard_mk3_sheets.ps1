Add-Type -AssemblyName System.Drawing

$original = Join-Path $PSScriptRoot 'previews\Switchyard'
$variant = Join-Path $PSScriptRoot 'previews\SwitchyardMkIII'
$bodies = @('turnstile', 'thirdrail', 'lockgate', 'nightfreight')
$names = @('Turnstile', 'Third Rail', 'Lockgate', 'Night Freight')
$roles = @('Scout', 'Gunship', 'Assault', 'Lifter')
$font = [System.Drawing.Font]::new('Segoe UI Semibold', 24)
$white = [System.Drawing.Brushes]::White
$label = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(210, 20, 24, 27))

function Save-Jpeg([System.Drawing.Bitmap]$bitmap, [string]$path) {
    $encoder = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() |
        Where-Object MimeType -eq 'image/jpeg'
    $parameters = [System.Drawing.Imaging.EncoderParameters]::new(1)
    $parameters.Param[0] = [System.Drawing.Imaging.EncoderParameter]::new(
        [System.Drawing.Imaging.Encoder]::Quality, [long]92)
    $bitmap.Save($path, $encoder, $parameters)
    $parameters.Dispose()
}

function Add-ImageTile($graphics, [string]$path, [int]$x, [int]$y, [string]$caption) {
    $image = [System.Drawing.Image]::FromFile($path)
    $graphics.DrawImage($image, $x, $y, 720, 480)
    $image.Dispose()
    $graphics.FillRectangle($label, $x, $y + 424, 720, 56)
    $graphics.DrawString($caption, $font, $white, $x + 18, $y + 432)
}

foreach ($view in @('front', 'rotor')) {
    $bitmap = [System.Drawing.Bitmap]::new(1440, 1920)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.Clear([System.Drawing.Color]::FromArgb(24, 28, 31))
    for ($index = 0; $index -lt 4; $index++) {
        $suffix = if ($view -eq 'rotor') { '_rotor' } else { '' }
        $oldPath = Join-Path $original ($bodies[$index] + $suffix + '.jpg')
        $newPath = Join-Path $variant ($bodies[$index] + '_mk3' + $suffix + '.jpg')
        $row = $index * 480
        Add-ImageTile $graphics $oldPath 0 $row "$($names[$index]) | original"
        Add-ImageTile $graphics $newPath 720 $row "$($names[$index]) | Mk III"
    }
    $output = Join-Path $variant "comparison_$view.jpg"
    Save-Jpeg $bitmap $output
    $graphics.Dispose()
    $bitmap.Dispose()

    $lineup = [System.Drawing.Bitmap]::new(1440, 960)
    $sheet = [System.Drawing.Graphics]::FromImage($lineup)
    $sheet.Clear([System.Drawing.Color]::FromArgb(24, 28, 31))
    for ($index = 0; $index -lt 4; $index++) {
        $suffix = if ($view -eq 'rotor') { '_rotor' } else { '' }
        $path = Join-Path $variant ($bodies[$index] + '_mk3' + $suffix + '.jpg')
        Add-ImageTile $sheet $path (($index % 2) * 720) ([math]::Floor($index / 2) * 480) `
            "$($names[$index]) | $($roles[$index]) | Mk III"
    }
    $lineupOutput = Join-Path $variant $(if ($view -eq 'rotor') { 'rotors.jpg' } else { 'lineup.jpg' })
    Save-Jpeg $lineup $lineupOutput
    $sheet.Dispose()
    $lineup.Dispose()
}

$font.Dispose()
$label.Dispose()
