Set shell = CreateObject("WScript.Shell")

shell.CurrentDirectory = "D:\AI_Chatbot"

shell.Run "cmd.exe /c D:\AI_Chatbot\start_nexus.bat", 0, False

Set shell = Nothing