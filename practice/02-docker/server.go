package main

import (
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"strings"
	"time"
)

func info() {
	host, _ := os.Hostname()
	fmt.Printf("pid=%d host=%s uid=%d\n", os.Getpid(), host, os.Getuid())
	for _, n := range []string{"pid", "uts", "net", "mnt"} {
		v, _ := os.Readlink("/proc/self/ns/" + n)
		fmt.Println(n, v)
	}
	for _, n := range []string{"memory.max", "cpu.max"} {
		if v, err := os.ReadFile("/sys/fs/cgroup/" + n); err == nil {
			fmt.Println(n, strings.TrimSpace(string(v)))
		}
	}
}

func main() {
	if len(os.Args) > 1 {
		switch os.Args[1] {
		case "info":
			info()
			return
		case "check":
			client := http.Client{Timeout: 2 * time.Second}
			resp, err := client.Get("http://127.0.0.1:8080/ready")
			if err != nil {
				log.Fatal(err)
			}
			defer resp.Body.Close()
			b, _ := io.ReadAll(io.LimitReader(resp.Body, 256))
			fmt.Printf("%d %s", resp.StatusCode, b)
			if resp.StatusCode != 200 {
				os.Exit(1)
			}
			return
		default:
			log.Fatal("expected info or check")
		}
	}
	delay := 2 * time.Second
	if x := os.Getenv("READY_DELAY"); x != "" {
		v, err := time.ParseDuration(x)
		if err != nil || v < 0 {
			log.Fatal("bad READY_DELAY")
		}
		delay = v
	}
	readyAt := time.Now().Add(delay)
	mux := http.NewServeMux()
	mux.HandleFunc("/live", func(w http.ResponseWriter, r *http.Request) {
		fmt.Fprintln(w, "alive")
	})
	mux.HandleFunc("/ready", func(w http.ResponseWriter, r *http.Request) {
		if time.Now().Before(readyAt) {
			http.Error(w, "warming", http.StatusServiceUnavailable)
			return
		}
		fmt.Fprintln(w, "ready")
	})
	mux.HandleFunc("/books", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		fmt.Fprintln(w, `[{"id":17,"title":"Blue Sea"}]`)
	})
	srv := http.Server{Addr: ":8080", Handler: mux, ReadHeaderTimeout: 3 * time.Second}
	log.Fatal(srv.ListenAndServe())
}
