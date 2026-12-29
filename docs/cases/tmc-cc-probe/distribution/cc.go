//go:build ccprobe

package main

import (
	"bytes"
	"context"
	"encoding/json"
	"github.com/tmc/cc"
	"strings"
)

func match(path string) bool {
	if strings.HasSuffix(path, ".db") {
		path += "#ses_test2"
	}
	entries, err := cc.ReadFileWithNative(context.Background(), path)
	if err != nil {
		panic(err)
	}
	raw, err := json.Marshal(entries)
	if err != nil {
		panic(err)
	}
	return bytes.Contains(raw, []byte("FIX_LATER"))
}
