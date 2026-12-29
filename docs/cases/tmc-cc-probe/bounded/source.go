package main

import (
	"bufio"
	"database/sql"
	"encoding/json"
	"io"
	"net/url"
	"os"
	"path/filepath"
	"unicode/utf8"

	_ "modernc.org/sqlite"
)

type record struct {
	table int
	name  string
	key   int64
	raw   []byte
	gap   string
}

func (r *reader) scan(emit func(record) bool) error {
	if r.kind == "sqlite" {
		return r.database(emit)
	}
	f, e := os.Open(r.path)
	if e != nil {
		return e
	}
	defer f.Close()
	info, e := f.Stat()
	if e != nil || !same(info, r.file) {
		return stale
	}
	in := bufio.NewReader(f)
	line := func(limit int) ([]byte, error) {
		var data []byte
		for {
			chunk, err := in.ReadSlice('\n')
			data = append(data, chunk...)
			if len(data) > limit || err != bufio.ErrBufferFull {
				return data, err
			}
		}
	}
	header, e := line(65536)
	// Struct decoding folds key case and could let ID override the actual id.
	var meta map[string]any
	if e != nil || len(header) > 65536 || !utf8.Valid(header) || json.Unmarshal(header, &meta) != nil {
		return denied
	}
	payload, ok := meta["payload"].(map[string]any)
	if !ok || meta["type"] != "session_meta" || payload["id"] != r.sid {
		return denied
	}
	offset := int64(len(header))
	if r.pos != nil {
		offset = r.pos.key
		if _, e = f.Seek(offset, 0); e != nil {
			return e
		}
		in.Reset(f)
	}
	for {
		if e = r.permit(); e != nil {
			return e
		}
		raw, e := line(r.b.RecordBytes)
		row := record{0, "jsonl", offset, raw, ""}
		if len(raw) > r.b.RecordBytes {
			row.gap = "oversize"
			emit(row)
			return nil
		}
		if e == io.EOF {
			if len(raw) > 0 {
				row.gap = "partial"
				emit(row)
			}
			return nil
		}
		if e != nil {
			return e
		}
		if !emit(row) {
			return nil
		}
		offset += int64(len(raw))
	}
}
func (r *reader) database(emit func(record) bool) error {
	p := filepath.ToSlash(r.path)
	if filepath.VolumeName(r.path) != "" {
		p = "/" + p
	}
	u := url.URL{Scheme: "file", Path: p, RawQuery: "mode=ro"}
	db, e := sql.Open("sqlite", u.String())
	if e != nil {
		return e
	}
	defer db.Close()
	tx, e := db.Begin()
	if e != nil {
		return e
	}
	defer tx.Rollback()
	for _, q := range []string{"pragma query_only=on", "pragma trusted_schema=off"} {
		if _, e = tx.Exec(q); e != nil {
			return e
		}
	}
	var prefixes []string
	for tab, prefix := range map[string]string{"session": "", "session_v2": "session_"} {
		var n int
		if e = tx.QueryRow("select count(*) from sqlite_schema where type='table' and name=?", tab).Scan(&n); e != nil {
			return e
		}
		if n == 0 {
			continue
		}
		if e = tx.QueryRow("select count(*) from "+tab+" where id=?", r.sid).Scan(&n); e != nil {
			return e
		}
		if n > 0 {
			prefixes = append(prefixes, prefix)
		}
	}
	if len(prefixes) != 1 {
		return denied
	}
	for idx, suffix := range []string{"message", "part"} {
		if r.pos != nil && idx < r.pos.table {
			continue
		}
		name := prefixes[0] + suffix
		var n int
		if e = tx.QueryRow("select count(*) from sqlite_schema where type='table' and name=?", name).Scan(&n); e != nil || n != 1 {
			return invalid
		}
		q := "select rowid,case when length(cast(data as blob))<=? then data end from " + name + " where session_id=?"
		args := []any{r.b.RecordBytes, r.sid}
		if r.pos != nil && idx == r.pos.table {
			q += " and rowid>=?"
			args = append(args, r.pos.key)
		}
		rows, e := tx.Query(q+" order by rowid", args...)
		if e != nil {
			return e
		}
		defer rows.Close()
		for rows.Next() {
			row := record{table: idx, name: name}
			if e = rows.Scan(&row.key, &row.raw); e != nil {
				return e
			}
			if row.raw == nil {
				row.gap = "oversize_or_null"
			}
			if !emit(row) {
				return nil
			}
		}
		if e = rows.Err(); e != nil {
			return e
		}
	}
	return nil
}
