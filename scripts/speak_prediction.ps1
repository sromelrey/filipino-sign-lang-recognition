param(
    [Parameter(Mandatory = $true)][string]$Filipino,
    [Parameter(Mandatory = $true)][string]$English
)

Add-Type -AssemblyName System.Speech
$synthesizer = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synthesizer.Speak("$Filipino. $English")

