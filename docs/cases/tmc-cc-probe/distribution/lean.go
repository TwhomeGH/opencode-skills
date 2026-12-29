//go:build !ccprobe

package main

import (
	"bufio"
	"database/sql"
	"encoding/json"
	_ "modernc.org/sqlite"
	"net/url"
	"os"
	"path/filepath"
	"strings"
)

func contains(raw []byte) bool {
	var v any
	return json.Unmarshal(raw, &v) == nil && strings.Contains(string(raw), "FIX_LATER")
}
func match(path string) bool {
	if strings.HasSuffix(path, ".db") {
		u := url.URL{Scheme: "file", Path: "/" + filepath.ToSlash(path), RawQuery: "mode=ro"}
		db, err := sql.Open("sqlite", u.String())
		if err != nil {
			panic(err)
		}
		defer db.Close()
		rows, err := db.Query("select data from session_message where session_id=?", "ses_test2")
		if err != nil {
			panic(err)
		}
		defer rows.Close()
		for rows.Next() {
			var raw []byte
			if err := rows.Scan(&raw); err != nil {
				panic(err)
			}
			if contains(raw) {
				return true
			}
		}
		if rows.Err() != nil {
			panic(rows.Err())
		}
		return false
	}
	f, err := os.Open(path)
	if err != nil {
		panic(err)
	}
	defer f.Close()
	s := bufio.NewScanner(f)
	s.Buffer(nil, 8<<20)
	for s.Scan() {
		if contains(s.Bytes()) {
			return true
		}
	}
	if s.Err() != nil {
		panic(s.Err())
	}
	return false
}
