// Checks the s3deploy ignore pattern with Go's regexp package (RE2), the engine
// s3deploy itself uses: no file under the site directory may match it, and keys of
// the other projects in the bucket must match it.
//
// Usage: go run tests/re2check.go <pattern> <site-dir>
package main

import (
	"fmt"
	"io/fs"
	"os"
	"path/filepath"
	"regexp"
)

var others = []string{
	"trans-game/index.html", "homework/homework.html", "homepage.html",
	"el-pato/pato_1.html", "puro-es/index.html", "index.html.bak", "assets/other.css",
}

func main() {
	re := regexp.MustCompile(os.Args[1])
	failed := false
	filepath.WalkDir(os.Args[2], func(p string, d fs.DirEntry, err error) error {
		if err != nil || d.IsDir() {
			return err
		}
		rel, _ := filepath.Rel(os.Args[2], p)
		rel = filepath.ToSlash(rel)
		if re.MatchString(rel) {
			fmt.Printf("site file %s would be ignored\n", rel)
			failed = true
		} else {
			fmt.Printf("deployed: %s\n", rel)
		}
		return nil
	})
	for _, k := range others {
		if !re.MatchString(k) {
			fmt.Printf("other key %s would not be ignored\n", k)
			failed = true
		}
	}
	if failed {
		os.Exit(1)
	}
	fmt.Println("ignore pattern OK")
}
