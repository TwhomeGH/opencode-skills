// Synthetic test driver. The trusted parent owns authorization, not a public RPC.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
)

type request struct {
	Op, Path, Sid, Kind, Term, Token string
	Budget                           budget
	Limit, Stop                      int
}

func main() {
	dec := json.NewDecoder(os.Stdin)
	var r *reader
	var m *meter
	for {
		q := request{Budget: defaults()}
		if dec.Decode(&q) != nil {
			return
		}
		var e error
		switch q.Op {
		case "open":
			if r != nil {
				r.revoke()
			}
			if m == nil {
				m = &meter{65536}
				if q.Limit > 0 {
					m.remaining = q.Limit
				}
			}
			if !filepath.IsLocal(q.Path) || filepath.Base(q.Path) != q.Path {
				e = denied
				break
			}
			path, err := filepath.Abs(q.Path)
			if err != nil {
				return
			}
			calls := 0
			r, e = open(path, q.Sid, q.Kind, q.Term, q.Budget, m, func() bool { calls++; return q.Stop == 0 || calls < q.Stop })
		case "revoke":
			if r != nil {
				r.revoke()
			}
		case "page":
			if r == nil {
				e = denied
				break
			}
			var data []byte
			data, e = r.page(q.Token)
			if e == nil {
				fmt.Println(string(data))
				continue
			}
		default:
			e = invalid
		}
		if e == nil {
			fmt.Println("ok")
		} else if e == denied || e == stale || e == exhausted {
			fmt.Println(e)
		} else {
			fmt.Println("invalid")
		}
	}
}
