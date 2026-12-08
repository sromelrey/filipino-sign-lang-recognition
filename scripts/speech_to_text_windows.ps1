Add-Type -AssemblyName System.Speech
$recognizer = New-Object System.Speech.Recognition.SpeechRecognitionEngine
$recognizer.SetInputToDefaultAudioDevice()
$recognizer.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))
Write-Host "Speak now. Listening for up to 8 seconds..."
$result = $recognizer.Recognize([TimeSpan]::FromSeconds(8))
if ($null -eq $result) {
    Write-Host "NO_SPEECH_DETECTED"
} else {
    Write-Host ("TEXT: " + $result.Text)
    Write-Host ("CONFIDENCE: " + $result.Confidence.ToString("P2"))
}
$recognizer.Dispose()
