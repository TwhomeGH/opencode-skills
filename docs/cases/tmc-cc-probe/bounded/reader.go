// Sequential, host-owned grants. Only for trusted synthetic data.
package main

import (
	"bytes"
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"unicode"
	"unicode/utf8"
)

var private = regexp.MustCompile("(?i)" + `\b(?:set-cookie|cookie|authorization)[\s\p{Z}\v\x{85}\x{1c}-\x{1f}]*:[\s\p{Z}\v\x{85}\x{1c}-\x{1f}]*[^\r\n]+|\b(?:authorization|password|passwd|secret|api[_-]?key|(?:access[_-]?)?token|cookie)["']?[\s\p{Z}\v\x{85}\x{1c}-\x{1f}]*[:=][\s\p{Z}\v\x{85}\x{1c}-\x{1f}]*(?:bearer[\s\p{Z}\v\x{85}\x{1c}-\x{1f}]+|basic[\s\p{Z}\v\x{85}\x{1c}-\x{1f}]+)?(?:"[^"\r\n]*"|'[^'\r\n]*'|[^\r\n,;]+)|\b(?:bearer|basic)[\s\p{Z}\v\x{85}\x{1c}-\x{1f}]+[^\s\p{Z}\v\x{85}\x{1c}-\x{1f},;]+|\b(?:sk-|ghp_|github_pat_)[a-z0-9_-]+|data:[^,\s\p{Z}\v\x{85}\x{1c}-\x{1f}]{1,128};base64,[a-z0-9+/=]+`)
var denied = errors.New("denied")
var stale = errors.New("changed")
var exhausted = errors.New("limit")
var invalid = errors.New("invalid")

type budget struct{ Hits, Chars, Line, Wire, Records, RecordBytes int }

func defaults() budget { return budget{3, 300, 300, 4096, 64, 8 << 20} }

type meter struct{ remaining int }
type position struct {
	table     int
	key       int64
	field, at int
}
type reader struct {
	path, sid, kind, term string
	b                     budget
	m                     *meter
	allowed               func() bool
	file, wal             os.FileInfo
	pos                   *position
	ticket                string
	closed                bool
}

func open(path, sid, kind, term string, b budget, m *meter, allowed func() bool) (*reader, error) {
	if sid == "" || term == "" || kind != "jsonl" && kind != "sqlite" || min(b.Hits, b.Records, b.RecordBytes) < 1 || b.Wire < 256 || utf8.RuneCountInString(term) > min(b.Line, b.Chars) {
		return nil, invalid
	}
	r := &reader{path: path, sid: sid, kind: kind, term: term, b: b, m: m, allowed: allowed}
	if !allowed() {
		return nil, denied
	}
	var err error
	r.file, r.wal, err = r.stat()
	if err != nil {
		return nil, err
	}
	return r, r.check()
}
func (r *reader) stat() (os.FileInfo, os.FileInfo, error) {
	p, e := filepath.EvalSymlinks(r.path)
	if e != nil || p != r.path {
		return nil, nil, denied
	}
	f, e := os.Stat(p)
	if e != nil || !f.Mode().IsRegular() {
		return nil, nil, stale
	}
	var w os.FileInfo
	if r.kind == "sqlite" {
		w, e = os.Stat(p + "-wal")
		if e != nil && !os.IsNotExist(e) {
			return nil, nil, stale
		}
	}
	return f, w, nil
}
func same(a, b os.FileInfo) bool {
	if a == nil || b == nil {
		return a == b
	}
	return os.SameFile(a, b) && a.Size() == b.Size() && a.ModTime().Equal(b.ModTime())
}
func (r *reader) revoke() { r.closed = true; r.ticket = "" }
func (r *reader) permit() error {
	if r.closed || !r.allowed() {
		r.revoke()
		return denied
	}
	return nil
}
func (r *reader) check() error {
	if e := r.permit(); e != nil {
		return e
	}
	f, w, e := r.stat()
	if e != nil || !same(f, r.file) || !same(w, r.wal) {
		r.revoke()
		return stale
	}
	return nil
}
func texts(v any, emit func(string) bool) bool {
	switch x := v.(type) {
	case string:
		return emit(x)
	case []any:
		for _, item := range x {
			if !texts(item, emit) {
				return false
			}
		}
	case map[string]any:
		switch x["type"] {
		case "input_image", "image", "file", "reasoning", "thinking":
			return true
		}
		for _, k := range []string{"payload", "text", "content", "output", "message", "summary", "state"} {
			if !texts(x[k], emit) {
				return false
			}
		}
	}
	return true
}

// Each private pattern requires a delimiter. Keep this fast path conservative.
func mask(text string) string {
	if !strings.ContainsAny(text, ":=-_") && strings.IndexFunc(text, func(c rune) bool { return unicode.IsSpace(c) || (c >= 28 && c <= 31) }) < 0 {
		return text
	}
	return private.ReplaceAllString(text, "[MASK]")
}

// Offset is measured in Unicode code points, not bytes.
func skip(text string, count int) string {
	for i := range text {
		if count == 0 {
			return text[i:]
		}
		count--
	}
	return ""
}

func clip(text string, offset, before, width int) string {
	for ; before > 0; before-- {
		_, size := utf8.DecodeLastRuneInString(text[:offset])
		offset -= size
	}
	s := text[offset:]
	return s[:len(s)-len(skip(s, width))]
}

type hit = map[string]any

func (r *reader) page(token string) ([]byte, error) {
	if e := r.check(); e != nil {
		return nil, e
	}
	if token != r.ticket {
		return nil, denied
	}
	if r.m.remaining <= 0 {
		r.revoke()
		return nil, exhausted
	}
	var nonce [16]byte
	rand.Read(nonce[:])
	ticket := hex.EncodeToString(nonce[:])
	hits := []hit{}
	gaps := map[string]int{}
	pack := func(items []hit, next any) []byte {
		var buf bytes.Buffer
		enc := json.NewEncoder(&buf)
		enc.SetEscapeHTML(false)
		if err := enc.Encode(hit{"v": 2, "hits": items, "gaps": gaps, "next": next}); err != nil {
			panic(err)
		}
		return bytes.TrimSuffix(buf.Bytes(), []byte("\n"))
	}
	var next *position
	count := 0
	var failure error
	err := r.scan(func(row record) bool {
		if failure = r.permit(); failure != nil {
			return false
		}
		pos := position{table: row.table, key: row.key}
		if count >= r.b.Records {
			next = &pos
			return false
		}
		count++
		var data any
		if row.gap == "" && (!utf8.Valid(row.raw) || json.Unmarshal(row.raw, &data) != nil) {
			row.gap = "invalid"
		}
		if row.gap != "" {
			gaps[row.gap]++
			if len(pack(hits, ticket)) > r.b.Wire {
				gaps[row.gap]--
				if gaps[row.gap] == 0 {
					delete(gaps, row.gap)
				}
				next = &pos
				return false
			}
			return true
		}
		if obj, ok := data.(map[string]any); ok && row.name == "jsonl" && obj["type"] == "session_meta" {
			failure = denied
			return false
		}
		startField, startAt := 0, 0
		if p := r.pos; p != nil && p.table == row.table && p.key == row.key {
			startField, startAt = p.field, p.at
		}
		field := -1
		return texts(data, func(text string) bool {
			field++
			if field < startField {
				return true
			}
			if failure = r.permit(); failure != nil {
				return false
			}
			safe := mask(text)
			if !strings.Contains(safe, r.term) {
				return true
			}
			length := utf8.RuneCountInString(safe)
			termLen := utf8.RuneCountInString(r.term)
			start := 0
			if field == startField {
				start = startAt
			}
			if start > length {
				failure = stale
				return false
			}
			tail := skip(safe, start)
			for {
				off := strings.Index(tail, r.term)
				if off < 0 {
					return true
				}
				if failure = r.permit(); failure != nil {
					return false
				}
				at := start + utf8.RuneCountInString(tail[:off])
				pos.field, pos.at = field, at
				if len(hits) >= r.b.Hits {
					next = &pos
					return false
				}
				width := min(r.b.Chars, r.b.Line, length)
				for {
					left := max(0, min(at-(width-termLen)/2, length-width))
					item := hit{"source": row.name, "key": row.key, "field": field, "at": at, "from": left, "cut": width < length, "text": clip(safe, len(safe)-len(tail)+off, at-left, width)}
					if len(pack(append(hits, item), ticket)) <= r.b.Wire {
						hits = append(hits, item)
						break
					}
					if len(hits) > 0 {
						next = &pos
						return false
					}
					if width <= termLen {
						failure = invalid
						return false
					}
					width = max(termLen, width/2)
				}
				start = at + termLen
				tail = tail[off+len(r.term):]
			}
		})
	})
	if err != nil {
		return nil, err
	}
	if failure != nil {
		return nil, failure
	}
	var id any
	if next != nil {
		id = ticket
	}
	result := pack(hits, id)
	if len(result) > r.b.Wire {
		return nil, invalid
	}
	if e := r.check(); e != nil {
		return nil, e
	}
	if len(result) > r.m.remaining {
		r.revoke()
		return nil, exhausted
	}
	r.m.remaining -= len(result)
	if next == nil {
		r.revoke()
	} else {
		r.pos = next
		r.ticket = ticket
	}
	return result, nil
}
