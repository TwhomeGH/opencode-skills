package main

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"github.com/tmc/cc"
	"os"
)

func main() {
	if len(os.Args) != 2 {
		os.Exit(2)
	}
	if os.Getenv("PROBE_TAIL") == "1" {
		rows, offset, partial, err := cc.ReadFileFrom(context.Background(), os.Args[1], 0)
		fmt.Printf("rows=%d offset=%d partial=%t err=%v", len(rows), offset, partial != nil, err)
		return
	}
	entries, err := cc.ReadFileWithNative(context.Background(), os.Args[1])
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	var b bytes.Buffer
	err = cc.WriteNative(&b, entries)
	for i := range entries {
		entries[i].Native = nil
		entries[i].Data = nil
	}
	json.NewEncoder(os.Stdout).Encode(map[string]any{"events": entries, "native": b.String(), "writeError": fmt.Sprint(err)})
}
