#!/usr/bin/osascript
-- SpeakText.applescript
-- Gets selected text from any app and speaks it via Edge-TTS

try
    tell application "System Events"
        keystroke "c" using command down
    end tell
    delay 0.2
    set selectedText to (the clipboard as text)
end tell

if selectedText is "" then
    return "No text selected"
end if

-- Write to temp file for Python script
set tempFile to "/tmp/tts_input.txt"
do shell script "echo " & quoted form of selectedText & " > " & tempFile

-- Run the Python TTS script
do shell script "python3 /Users/rosess/tts_speak.py < " & tempFile
