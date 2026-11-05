Option Explicit

Dim shell, filesystem, runner, powershell, command, result
Set shell = CreateObject("WScript.Shell")
Set filesystem = CreateObject("Scripting.FileSystemObject")
runner = filesystem.BuildPath(filesystem.GetParentFolderName(WScript.ScriptFullName), "actualizar_indice_contexto.ps1")
powershell = shell.ExpandEnvironmentStrings("%SystemRoot%") & "\System32\WindowsPowerShell\v1.0\powershell.exe"
command = Chr(34) & powershell & Chr(34) & " -NoProfile -NonInteractive -File " & Chr(34) & runner & Chr(34)
result = shell.Run(command, 0, True)
WScript.Quit result
