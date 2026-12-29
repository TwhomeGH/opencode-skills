from pathlib import Path
import json

src = Path("upstream/ccfs/fs.go").resolve()
s = (
    src.read_text()
    .split("// LockFile takes")[0]
    .replace('"syscall"', '"golang.org/x/sys/windows"')
)
s += """
func lock(f *os.File, flags uint32) error {
 return windows.LockFileEx(windows.Handle(f.Fd()), flags,0,1,0,&windows.Overlapped{})
}
func LockFile(f *os.File) error {return lock(f,windows.LOCKFILE_EXCLUSIVE_LOCK)}
func LockFileShared(f *os.File) error {return lock(f,0)}
func UnlockFile(f *os.File) {if err:=windows.UnlockFileEx(windows.Handle(f.Fd()),0,1,0,&windows.Overlapped{});err!=nil {panic(err)}}
"""
dst = Path("fs_windows.txt").resolve()
dst.write_text(s)
Path("overlay.json").write_text(json.dumps({"Replace": {str(src): str(dst)}}))

db = Path("upstream/internal/opencoderead/database.go").resolve()
fix = Path("database_win.txt").resolve()
fix.write_text(
    db.read_text().replace("Path: abs,", 'Path: "/" + filepath.ToSlash(abs),')
)
Path("overlay.json").write_text(
    json.dumps({"Replace": {str(src): str(dst), str(db): str(fix)}})
)
