# Backup C:\Users\Alexa\Desktop\GAMEOT

Stand: 18.12.2026, komplette Kopie des Ordners.

Dateien über 95 MB sind in 90-MB-Teile (`*.part00`, `*.part01`, …) aufgeteilt, Liste in `SPLIT_FILES.txt`.
Wiederherstellen: `restore_big_files.bat` ausführen (oder Linux: `cat datei.part* > datei`).

Hinweis: In `tfs backup/config.lua` sind mysqlUser/mysqlPass durch `HIER_EINTRAGEN` ersetzt, `tfs backup/key.pem` ist nicht enthalten.
