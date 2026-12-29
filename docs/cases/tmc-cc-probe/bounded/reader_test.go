package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestMask(t *testing.T) {
	for _, value := range []string{"Bearer\u00a0PRIVATE", "password\u3000=PRIVATE", "cookie: PRIVATE", "basic PRIVATE", "password=PRIVATE", "sk-PRIVATE", "ghp_PRIVATE", "data:image/png;base64,PRIVATE", "Bearer\tPRIVATE", "token:PRIVATE"} {
		if strings.Contains(mask(value), "PRIVATE") {
			t.Fatal("unmasked marker")
		}
	}
}
func TestDelivery(t *testing.T) {
	path := filepath.Join(t.TempDir(), "a.jsonl")
	data := "{\"type\":\"session_meta\",\"payload\":{\"id\":\"s\"}}\n{\"text\":\"hit\"}\n"
	if e := os.WriteFile(path, []byte(data), 0600); e != nil {
		t.Fatal(e)
	}
	path, err := filepath.EvalSymlinks(path)
	if err != nil {
		t.Fatal(err)
	}
	calls := 0
	m := &meter{4096}
	r, e := open(path, "s", "jsonl", "hit", defaults(), m, func() bool { calls++; return true })
	if e != nil {
		t.Fatal(e)
	}
	if _, e = r.page(""); e != nil {
		t.Fatal(e)
	}
	last := calls
	for _, change := range []bool{false, true} {
		calls = 0
		m.remaining = 4096
		r, e = open(path, "s", "jsonl", "hit", defaults(), m, func() bool {
			calls++
			if !change {
				return calls < last
			}
			if calls == last-1 {
				if e := os.WriteFile(path, []byte(data+data), 0600); e != nil {
					t.Fatal(e)
				}
			}
			return true
		})
		if e != nil {
			t.Fatal(e)
		}
		raw, err := r.page("")
		if len(raw) != 0 || m.remaining != 4096 || (!change && err != denied) || (change && err == nil) {
			t.Fatal(err, m.remaining)
		}
	}
}

func TestExactSessionField(t *testing.T) {
	path := filepath.Join(t.TempDir(), "case.jsonl")
	data := "{\"type\":\"session_meta\",\"payload\":{\"id\":\"other\",\"ID\":\"s\"}}\n{\"text\":\"hit\"}\n"
	if err := os.WriteFile(path, []byte(data), 0600); err != nil {
		t.Fatal(err)
	}
	path, err := filepath.EvalSymlinks(path)
	if err != nil {
		t.Fatal(err)
	}
	r, err := open(path, "s", "jsonl", "hit", defaults(), &meter{4096}, func() bool { return true })
	if err != nil {
		t.Fatal(err)
	}
	if raw, err := r.page(""); err != denied || len(raw) != 0 {
		t.Fatal("accepted conflicting session identity")
	}
}
