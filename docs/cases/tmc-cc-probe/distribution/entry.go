package main

import (
	"fmt"
	"os"
)

func main() {
	if len(os.Args) != 2 || !match(os.Args[1]) {
		os.Exit(1)
	}
	fmt.Println(os.Getpid())
	fmt.Scanln()
}
